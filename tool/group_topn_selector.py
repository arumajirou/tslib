import pandas as pd
import numpy as np

# =========================================================
# 指標定義
# =========================================================
class Metric:
    def __init__(self, col, direction='max', default_weight=1.0):
        self.col = col
        self.direction = direction  # 'max' or 'min'
        self.default_weight = default_weight

# デフォルトで想定する指標辞書
DEFAULT_METRICS = {
    'r2':    Metric('r2',    'max'),
    'mae':   Metric('mae',   'min'),
    'rmse':  Metric('rmse',  'min'),
    'smape': Metric('smape', 'min'),
    'win':   Metric('win',   'max')  # 勝率など
}

def calculate_composite_score(df, metrics_config):
    """
    複数の指標を正規化・重み付けして総合スコア(0~1)を算出する
    """
    df = df.copy()
    df['_score_sum'] = 0.0
    total_weight = 0.0

    for metric_name, config in metrics_config.items():
        col = config['col']
        direction = config['direction']
        weight = config.get('weight', 1.0)
        
        if col not in df.columns:
            continue
            
        # 欠損除去後のデータで計算
        valid_vals = df[col].dropna()
        if valid_vals.empty:
            continue
            
        min_val = valid_vals.min()
        max_val = valid_vals.max()
        range_val = max_val - min_val
        
        # 正規化 (0.0 - 1.0)
        if range_val == 0:
            norm_series = 0.5  # 差がない場合は中間値
        else:
            if direction == 'max':
                norm_series = (df[col] - min_val) / range_val
            else:
                norm_series = (max_val - df[col]) / range_val
        
        # 加算
        df['_score_sum'] += norm_series.fillna(0) * weight
        total_weight += weight

    if total_weight > 0:
        df['_composite_score'] = df['_score_sum'] / total_weight
    else:
        df['_composite_score'] = 0

    return df

def select_topn_per_group(
    df: pd.DataFrame,
    n: int = 1,
    group_cols: list = None,
    mode: str = 'composite', # 'composite' or 'single_metric'
    enabled_metrics: list = None,
    metric_overrides: dict = None,
    timestamp_col: str = 'run_at',
    keep_score: bool = False
) -> pd.DataFrame:
    """
    指定されたグループごとにTop Nの行を選択する汎用関数
    
    Args:
        df: 入力DataFrame
        n: 取得する件数
        group_cols: グループ化するカラムリスト (例: ['loto_type', 'target_id'])
        mode: 評価モード
        enabled_metrics: 計算に使う指標キーのリスト
        metric_overrides: 指標設定の上書き辞書
        timestamp_col: 同点時のタイブレークに使う日時カラム (新しい方を優先)
        keep_score: 結果にスコア列を残すかどうか
    """
    if df.empty:
        return df
    
    # グループカラムのデフォルト
    if group_cols is None:
        group_cols = ['loto_type', 'target_id']

    # 必要なカラムが全てあるか確認
    missing_cols = [c for c in group_cols if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing group columns: {missing_cols}")

    # 設定のマージ
    metrics_config = {}
    if enabled_metrics is None:
        enabled_metrics = ['mae'] # デフォルト

    for key in enabled_metrics:
        # デフォルト設定を取得
        base = DEFAULT_METRICS.get(key)
        # カラム名が直接指定されている場合のフォールバック（例: 'metrics_mae'）
        if base is None: 
            base = Metric(col=key, direction='min') # 知らない指標はminと仮定
        
        conf = {
            'col': base.col,
            'direction': base.direction,
            'weight': base.default_weight
        }
        
        # 上書き適用
        if metric_overrides and key in metric_overrides:
            conf.update(metric_overrides[key])
            
        metrics_config[key] = conf

    # スコア計算
    scored_df = calculate_composite_score(df, metrics_config)
    
    # ソート順の決定: スコア(降順) -> 日時(降順:新しいのが優先)
    sort_keys = ['_composite_score']
    ascending_orders = [False]
    
    if timestamp_col and timestamp_col in df.columns:
        sort_keys.append(timestamp_col)
        ascending_orders.append(False)
        
    # グループごとにTopNを取得
    # groupby().head(n) を使う前に、全体をソートしておくのが確実
    sorted_df = scored_df.sort_values(by=sort_keys, ascending=ascending_orders)
    
    result_df = sorted_df.groupby(group_cols, as_index=False).head(n)
    
    # クリーンアップ
    if not keep_score:
        result_df = result_df.drop(columns=['_score_sum', '_composite_score'], errors='ignore')
    else:
        # 内部計算用カラムだけ消す
        result_df = result_df.drop(columns=['_score_sum'], errors='ignore')
        # 出力用にリネーム
        result_df.rename(columns={'_composite_score': '_score'}, inplace=True)

    return result_df