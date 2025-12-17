# ds/src/hist_exog/create_loto_hist_exog_v3.py

import argparse
import sys
import time
import os
import numpy as np # np.floor のためにインポート
from typing import Dict, List, Any

# 分割したファイルからのインポート
from hist_exog_utils import logger, LotoUtils
from db_resource_manager import DBResourceManager, ResourceMonitor
from exog_feature_creator import ExogFeatureCreator 

# 外部ライブラリのインポート（プログレスバー用）
try:
    from tqdm.auto import tqdm
except ImportError:
    tqdm = lambda x, **kwargs: x # ダミー関数

# ==========================================
# 定数
# ==========================================
DEFAULT_INPUT_TABLE = "loto_base"
DEFAULT_OUTPUT_TABLE = "loto_hist_exog"
DEFAULT_RESOURCE_TABLE = "loto_resource_log"

# ==========================================
# MainProcessor クラス (全体の流れを制御)
# ==========================================
class MainProcessor:
    
    def __init__(self, args: argparse.Namespace):
        self.args = args
        self.t0 = time.time()
        self.engine = None
        self.db_manager = None
        self.monitor = None

    def run(self) -> int:
        
        logger.info(f"Start Historical Exogenous Feature Creation (Input: {self.args.schema}.{self.args.input_table})")

        # DB接続・マネージャ初期化
        try:
            self.engine = LotoUtils.get_db_engine(self.args)
            self.db_manager = DBResourceManager(self.engine, self.args.schema)
        except Exception as e:
            logger.error(f"DB接続エラー: {e}")
            return 1

        # リソースモニタリング開始
        self.monitor = ResourceMonitor(self.args.resource_table, self.db_manager)
        self.monitor.start()
        
        # 結果データフレームの初期化
        df_final = None

        try:
            # 1. データ取得と前処理 (PostgreSQLで高速な特徴量も計算)
            logger.info(f"Step 1/3: Fetching data and creating SQL-based features...")
            df_base = self.db_manager.fetch_and_preprocess_data(
                self.args.input_table,
                self.args.sql_feature_table
            )
            if df_base.empty:
                logger.error(f"Data not found in {self.args.schema}.{self.args.input_table}.")
                return 1
            
            # 2. Pythonでの複雑な特徴量計算 (並列処理)
            logger.info(f"Step 2/3: Generating complex features in Python (Parallel processing)...")
            creator = ExogFeatureCreator(self.args.n_jobs)
            key_cols=['loto', 'unique_id', 'ds', 'ts_type']
            df_final = creator.create_features_parallel(
                df_base, 
                tqdm_func=tqdm, 
                key_cols=key_cols
            )

            # 3. DBへの保存 (REPLACE)
            logger.info(f"Step 3/3: Saving final features to {self.args.output_table}...")
            # 'cannot safely cast non-equivalent float64 to int64' 対策: 小数点以下を切り捨ててから変換
            df_final['y'] = np.floor(df_final['y']).fillna(0).astype('Int64')
            self.db_manager.save_exog_features(df_final, self.args.output_table)

        except Exception as e:
            elapsed = time.time() - self.t0
            rows = len(df_final) if df_final is not None else 0
            self.monitor.log_error(f"Feature Creation Error: {e}", elapsed=elapsed)
            logger.error(f"処理中にエラーが発生しました: {e}")
            return 1
            
        finally:
            # リソースモニタリング終了とロギング
            self.monitor.stop()
            elapsed = time.time() - self.t0
            rows = len(df_final) if df_final is not None else 0
            self.monitor.log_completion(elapsed, rows)
            logger.info(f"Completed successfully in {elapsed:.1f} seconds.")
            
        return 0

# ==========================================
# メインエントリポイント
# ==========================================
if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Create Historical Exogenous Features.")
    
    # 接続設定
    ap.add_argument("--host", default=None)
    ap.add_argument("--port", default=None)
    ap.add_argument("--db", default=None)
    ap.add_argument("--user", default=None)
    ap.add_argument("--password", default=None)
    ap.add_argument("--schema", default="public")
    
    # テーブル設定
    ap.add_argument("--input-table", default=DEFAULT_INPUT_TABLE, help=f"Input table name (default: {DEFAULT_INPUT_TABLE}).")
    ap.add_argument("--output-table", default=DEFAULT_OUTPUT_TABLE, help=f"Output table for all historical exogenous features (default: {DEFAULT_OUTPUT_TABLE}).")
    ap.add_argument("--resource-table", default=DEFAULT_RESOURCE_TABLE, help=f"Table to log resource usage and errors (default: {DEFAULT_RESOURCE_TABLE}).")
    ap.add_argument("--sql-feature-table", default="loto_temp_sql_feat", help="Temporary table for SQL-based features.")
    
    # パフォーマンス設定
    ap.add_argument("--n-jobs", type=int, default=-1, help="Number of parallel jobs for feature creation. -1 uses all available CPU cores.")
    
    args = ap.parse_args()
    
    processor = MainProcessor(args)
    sys.exit(processor.run())