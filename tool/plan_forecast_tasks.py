import sys
import os

# 【重要】親ディレクトリ(tslib)をパスに追加して 'tool' パッケージを認識させる
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pandas as pd
import json
from tool.db_loader import get_data
from tool.group_topn_selector import select_topn_per_group

def generate_tasks(output_csv="forecast_tasks_new.csv", top_n=1):
    print("--- 1. Loading Experiment Results ---")
    agg_df = get_data("result", "agg_df")
    if agg_df.empty:
        raise ValueError("agg_df is empty.")

    print(f"--- 2. Selecting Top {top_n} Models per Group ---")
    selected = select_topn_per_group(
        agg_df, 
        n=top_n, 
        group_cols=("loto", "unique_id"),
        mode="composite"
    )
    
    print(f"Selected {len(selected)} best configurations.")

    print("--- 3. Fetching All Unique IDs from DB ---")
    # limit=None で全件取得 (データ量が多い場合は注意)
    df_base = get_data("loto_db", "loto_base", limit=None)
    target_structure = df_base[['loto', 'unique_id']].drop_duplicates()
    
    tasks = []
    
    for _, row in selected.iterrows():
        target_loto = row['loto']
        model_config = row.to_dict()
        
        ids_in_loto = target_structure[target_structure['loto'] == target_loto]['unique_id'].unique()
        
        for uid in ids_in_loto:
            task = model_config.copy()
            task['target_unique_id'] = uid
            task['target_loto'] = target_loto
            task['data_source'] = "db" 
            tasks.append(task)

    task_df = pd.DataFrame(tasks)
    
    cols_to_check = ['target_loto', 'target_unique_id', 'model', 'h', 'loss', 'dir_path']
    task_df = task_df.drop_duplicates(subset=[c for c in cols_to_check if c in task_df.columns])

    print(f"--- 4. Generated {len(task_df)} tasks ---")
    task_df.to_csv(output_csv, index=False)
    print(f"Saved to {output_csv}")

if __name__ == "__main__":
    generate_tasks()