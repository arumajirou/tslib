import sys
import os
import json
import time
import argparse
import datetime
import traceback
import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
from tqdm import tqdm

# 親ディレクトリをパスに追加
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from tool.db_loader import get_data

# NeuralForecast & Losses
from neuralforecast.core import NeuralForecast
from neuralforecast.auto import (
    AutoRNN, AutoLSTM, AutoGRU, AutoTCN, AutoDeepAR, 
    AutoDilatedRNN, AutoMLP, AutoNBEATS, AutoNBEATSx, 
    AutoNHITS, AutoTFT, AutoVanillaTransformer, 
    AutoInformer, AutoAutoformer, AutoFEDformer, 
    AutoPatchTST, AutoiTransformer, AutoKAN, AutoTiDE,
    AutoBiTCN
)
from neuralforecast.losses.pytorch import MAE, MSE, RMSE, HuberLoss, MQLoss

# DB接続情報
DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_USER = os.environ.get("DB_USER", "postgres")
DB_PASS = os.environ.get("DB_PASS", "z")

# マッピング定義
MODEL_MAP = {
    "AutoRNN": AutoRNN, "AutoLSTM": AutoLSTM, "AutoGRU": AutoGRU,
    "AutoTCN": AutoTCN, "AutoDeepAR": AutoDeepAR, "AutoDilatedRNN": AutoDilatedRNN,
    "AutoMLP": AutoMLP, "AutoNBEATS": AutoNBEATS, "AutoNBEATSx": AutoNBEATSx,
    "AutoNHITS": AutoNHITS, "AutoTFT": AutoTFT, "AutoVanillaTransformer": AutoVanillaTransformer,
    "AutoInformer": AutoInformer, "AutoAutoformer": AutoAutoformer,
    "AutoFEDformer": AutoFEDformer, "AutoPatchTST": AutoPatchTST,
    "AutoiTransformer": AutoiTransformer, "AutoKAN": AutoKAN,
    "AutoTiDE": AutoTiDE, "AutoBiTCN": AutoBiTCN,
    "KAN": AutoKAN, "TCN": AutoTCN, "LSTM": AutoLSTM, "GRU": AutoGRU, 
    "DeepAR": AutoDeepAR, "TFT": AutoTFT, "NHITS": AutoNHITS, "NBEATS": AutoNBEATS,
    "NBEATSx": AutoNBEATSx, "MLP": AutoMLP
}

def get_loss_instance(loss_name):
    loss_name = str(loss_name).strip()
    if "MAE" in loss_name: return MAE()
    if "MSE" in loss_name: return MSE()
    if "RMSE" in loss_name: return RMSE()
    if "Huber" in loss_name: return HuberLoss()
    return MAE()

def check_if_exists(engine, table_name, loto, uid, model, ds):
    query = text(f"SELECT 1 FROM {table_name} WHERE loto = :loto AND unique_id = :uid AND model = :model AND ds = :ds LIMIT 1")
    try:
        with engine.connect() as conn:
            return conn.execute(query, {"loto": loto, "uid": uid, "model": model, "ds": ds}).fetchone() is not None
    except: return False

def save_result_to_db(record: dict, table_name: str):
    url = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/forecast"
    engine = create_engine(url)
    config = record.get('config', {})
    config_json = json.dumps(config, default=str, ensure_ascii=False)
    
    row = {
        "exec_ts": datetime.datetime.now(),
        "loto": record.get("target_loto"),
        "unique_id": record.get("target_unique_id"),        # Target
        "model_source_uid": record.get("model_source_uid"), # Source
        "ds": record.get("ds"),
        "ts_type": "raw",
        "y_true": record.get("y_true"),
        "y_pred": record.get("y_pred"),
        "diff": record.get("diff"),
        "model": record.get("model"),
        "process_seconds": record.get("process_seconds"),
        "dir_path": record.get("dir_path"),                 # Path
        "config_json": config_json
    }
    pd.DataFrame([row]).to_sql(table_name, engine, if_exists="append", index=False)

def main(task_csv, progress_file=None, table_name="forecast_history", n_runs=20):
    df_tasks = pd.read_csv(task_csv)
    total_tasks = len(df_tasks)
    total_ops = total_tasks * n_runs
    
    print(f"Loaded {total_tasks} tasks. Runs per task: {n_runs} (Total Ops: {total_ops})")
    
    url_forecast = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/forecast"
    engine_forecast = create_engine(url_forecast)
    pbar = tqdm(total=total_ops, desc="Processing", unit="pred")

    for i, row in df_tasks.iterrows():
        if progress_file:
            try:
                with open(progress_file, "w") as f:
                    f.write(f"{i+1}/{total_tasks}|RUNNING")
            except: 
                pass

        target_loto = row['target_loto']
        target_uid = row['target_unique_id']
        model_source_uid = row.get('model_source_uid', None) 
        
        model_name = row['model']
        dir_path = row['dir_path']
        
        # データ取得
        url_loto = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/loto_db"
        query = f"SELECT ds, unique_id, y FROM loto_base WHERE loto = '{target_loto}' AND unique_id = '{target_uid}' AND ts_type = 'raw' ORDER BY ds ASC"
        try:
            full_data = pd.read_sql(query, create_engine(url_loto), parse_dates=['ds'])
        except: 
            pbar.update(n_runs)
            continue
            
        if len(full_data) < n_runs + 10:
            pbar.update(n_runs)
            continue

        for k in range(n_runs, 0, -1):
            cutoff = len(full_data) - k
            train_df = full_data.iloc[:cutoff]
            test_row = full_data.iloc[cutoff]
            target_ds = test_row['ds']
            y_true = float(test_row['y'])
            pbar.set_postfix({'current': f"{target_loto}-{target_uid}", 'date': str(target_ds.date())})

            # 重複チェック
            if check_if_exists(engine_forecast, table_name, target_loto, target_uid, model_name, target_ds):
                pbar.update(1)
                continue

            start_time = time.time()
            nf = None
            try:
                if os.path.exists(dir_path):
                    try:
                        nf = NeuralForecast.load(path=dir_path)
                        nf.fit(df=train_df, use_init_models=True, verbose=False)
                    except: pass
                
                if nf is None:
                    if model_name not in MODEL_MAP: 
                        pbar.update(1)
                        continue
                    h = int(row.get('h', 1))
                    loss_fn = get_loss_instance(row.get('loss', 'MAE()'))
                    ModelClass = MODEL_MAP[model_name]
                    model_instance = ModelClass(h=h, loss=loss_fn, num_samples=10, backend='optuna')
                    nf = NeuralForecast(models=[model_instance], freq='D')
                    nf.fit(df=train_df, verbose=False)

                forecast_df = nf.predict(df=train_df)
                cols = [c for c in forecast_df.columns if c not in ['ds', 'unique_id', 'y']]
                y_pred = float(forecast_df[cols[0]].iloc[0])
                y_pred_rounded = round(y_pred)
                diff = y_pred_rounded - y_true
                proc_sec = time.time() - start_time
                
                record = {
                    "target_loto": target_loto,
                    "target_unique_id": target_uid,
                    "model_source_uid": model_source_uid,
                    "dir_path": dir_path,
                    "ds": target_ds,
                    "y_true": y_true,
                    "y_pred": y_pred_rounded,
                    "diff": diff,
                    "model": model_name,
                    "process_seconds": proc_sec,
                    "config": row.to_dict()
                }
                save_result_to_db(record, table_name)
            except Exception as e: 
                pass
            pbar.update(1)

    pbar.close()
    if progress_file:
        try: 
            with open(progress_file, "w") as f: 
                f.write(f"{total_tasks}/{total_tasks}|DONE")
        except: 
            pass

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--task_csv", default=None)
    parser.add_argument("--final_path", default=None)
    parser.add_argument("--progress_file", default=None)
    parser.add_argument("--table_name", default="forecast_history")
    parser.add_argument("--n_runs", type=int, default=20)
    args = parser.parse_args()
    csv_path = args.task_csv or args.final_path
    if csv_path: 
        main(csv_path, args.progress_file, args.table_name, args.n_runs)
    else: 
        print("Error: No task CSV provided.")