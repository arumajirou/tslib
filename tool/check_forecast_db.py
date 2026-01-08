import os
import argparse
import pandas as pd
from sqlalchemy import create_engine, text

# ---------------------------------------------------------
# DB接続設定
# ---------------------------------------------------------
DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_USER = os.environ.get("DB_USER", "postgres")
DB_PASS = os.environ.get("DB_PASS", "z")
DB_NAME = "forecast"

def check_forecast_history(table_name="forecast_history"):
    print(f"Connecting to database '{DB_NAME}' (Table: {table_name}) at {DB_HOST}:{DB_PORT}...\n")
    
    url = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    
    try:
        engine = create_engine(url)
        
        # 1. テーブル存在確認
        check_query = text(f"SELECT count(*) FROM information_schema.tables WHERE table_name = '{table_name}'")
        with engine.connect() as conn:
            exists = conn.execute(check_query).scalar()
            
            if not exists:
                print(f"❌ Table '{table_name}' does NOT exist.")
                return

            # レコード数取得
            count_df = pd.read_sql(f"SELECT COUNT(*) as total FROM {table_name}", conn)
            total = count_df.iloc[0]['total']
            print(f"✅ Table '{table_name}' exists.")
            print(f"📊 Total Records: {total}\n")

            if total > 0:
                # 2. 最新レコード
                print("--- Latest 10 Executions ---")
                query = f"""
                    SELECT 
                        id, exec_ts, loto, unique_id, ds, 
                        y_true, y_pred, diff, model, process_seconds
                    FROM {table_name} 
                    ORDER BY id DESC 
                    LIMIT 10
                """
                df = pd.read_sql(query, conn)
                print(df.to_markdown(index=False))
                
                # 3. モデルごとの集計
                print("\n--- Summary by Model ---")
                summary_query = f"""
                    SELECT model, COUNT(*) as count, AVG(ABS(diff)) as mae 
                    FROM {table_name} 
                    GROUP BY model 
                    ORDER BY count DESC
                """
                df_summary = pd.read_sql(summary_query, conn)
                print(df_summary.to_markdown(index=False))
            else:
                print("⚠️ Table is empty. Processing might be starting...")

    except Exception as e:
        print(f"❌ Connection Error: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--table", default="forecast_history", help="Target table name")
    args = parser.parse_args()
    
    check_forecast_history(args.table)