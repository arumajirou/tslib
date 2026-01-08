import sys
import os
import ast
import argparse
import pandas as pd

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from tool.db_loader import get_data
from tool.group_topn_selector import select_topn_per_group, DEFAULT_METRICS

def flatten_dict_columns(df, target_cols):
    base_df = df.copy()
    expanded_list = []
    def safe_parse(val):
        if isinstance(val, str):
            try: return ast.literal_eval(val)
            except: return {}
        return val if isinstance(val, dict) else {}
    for col in target_cols:
        if col in base_df.columns:
            expanded_df = base_df[col].apply(safe_parse).apply(pd.Series)
            expanded_df = expanded_df.add_prefix(f"{col}_")
            expanded_list.append(expanded_df)
            base_df = base_df.drop(columns=[col])
    if expanded_list:
        return pd.concat([base_df] + expanded_list, axis=1)
    return base_df

def generate_analysis_tasks(output_csv="forecast_tasks_analysis.csv", top_n=3, loto_type=None):
    print("--- 1. Loading model_analysis_results ---")
    cv_df = get_data("appdb", "model_analysis_results")
    if cv_df.empty: raise ValueError("Data frame is empty.")

    print("--- 2. Flattening Columns ---")
    cols_to_expand = ['metrics', 'hyperparameters', 'statistical_tests']
    flat_df = flatten_dict_columns(cv_df, cols_to_expand)
    
    if loto_type:
        print(f"--- Filtering by Loto Type: {loto_type} ---")
        flat_df = flat_df[flat_df['loto_type'] == loto_type]
        if flat_df.empty: return

    MetricDef = type(DEFAULT_METRICS['r2'])
    DEFAULT_METRICS['metrics_r2'] = MetricDef(col='metrics_r2', direction='max')
    DEFAULT_METRICS['metrics_mae'] = MetricDef(col='metrics_mae', direction='min')
    metrics_settings = {
        'metrics_r2': {'direction': 'max', 'weight': 1.0},
        'metrics_mae': {'direction': 'min', 'weight': 1.0},
    }

    print(f"--- 3. Selecting Top {top_n} Models per Loto Type ---")
    selected = select_topn_per_group(
        df=flat_df, n=top_n, group_cols=['loto_type'], 
        mode='composite', enabled_metrics=list(metrics_settings.keys()),
        metric_overrides=metrics_settings, timestamp_col='run_at', keep_score=True
    )
    print(f"Selected {len(selected)} best configurations.")

    print("--- 4. Expanding Targets (Cross Join) ---")
    unique_ids_map = flat_df.groupby('loto_type')['target_id'].unique().to_dict()
    tasks = []
    
    for _, row in selected.iterrows():
        loto = row['loto_type']
        # ★重要: ここで学習元のIDを取得
        source_uid = row['target_id'] 
        
        target_ids = unique_ids_map.get(loto, [])
        for uid in target_ids:
            task = {
                'target_loto': loto,
                'target_unique_id': uid,      # 予測するID (Target)
                'model_source_uid': source_uid, # 学習したID (Source) ★追加
                'model': row['model_name'],
                'dir_path': row['ckpt_path'], # モデルのパス
                'h': row.get('horizon', 1),
                'loss': 'MAE()',
                'original_id': row['id'],
                'score': row.get('_score', 0)
            }
            tasks.append(task)
        
    task_df = pd.DataFrame(tasks)
    task_df.fillna({'h': 1}, inplace=True)
    
    print(f"--- 5. Generated {len(task_df)} expanded tasks ---")
    task_df.to_csv(output_csv, index=False)
    print(f"Saved to {output_csv}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--top_n", type=int, default=1)
    parser.add_argument("--loto_type", type=str, default=None)
    args = parser.parse_args()
    generate_analysis_tasks(top_n=args.top_n, loto_type=args.loto_type)