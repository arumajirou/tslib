import os
import sys
import argparse
import pandas as pd
from sqlalchemy import create_engine, text

# ---------------------------------------------------------
# 1. データ取得関数 (Data Fetching Function)
# ---------------------------------------------------------
def get_data_from_table(
    host: str, 
    port: str, 
    user: str, 
    password: str, 
    db_name: str, 
    table_name: str, 
    limit: int = None
) -> pd.DataFrame:
    """
    引数で指定された接続情報を使ってDBに接続し、データを取得します。
    """
    # 接続URLの構築
    url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db_name}"
    
    try:
        engine = create_engine(url)
        
        # クエリ作成
        query_str = f"SELECT * FROM {table_name}"
        if limit:
            query_str += f" LIMIT {limit}"
            
        print(f"Connecting to [{db_name}] at {host}:{port}...")
        print(f"Fetching data from table: '{table_name}'...")

        # 接続と実行
        with engine.connect() as conn:
            df = pd.read_sql(text(query_str), conn)
            
        print(f"-> Success! Fetched {len(df)} rows.")
        return df

    except Exception as e:
        print(f"\n[Error] Failed to fetch data.")
        print(f"Details: {e}")
        return pd.DataFrame()

# ---------------------------------------------------------
# 2. メイン実行部 (Main Execution with Argument Parsing)
# ---------------------------------------------------------
if __name__ == "__main__":
    # 引数パーサーの作成 (Argument Parser Setup)
    parser = argparse.ArgumentParser(
        description="PostgreSQLの指定テーブルからデータを取得し表示するツール"
    )

    # --- 必須引数 (Positional Arguments) ---
    parser.add_argument("db_name", help="接続するデータベース名 (例: loto_db)")
    parser.add_argument("table_name", help="データを取得するテーブル名 (例: loto_hist)")

    # --- オプション引数 (Optional Arguments) ---
    # デフォルト値を設定しておくことで、指定がない場合はデフォルト値が使われます
    parser.add_argument("--host", default="127.0.0.1", help="DBホスト (default: 127.0.0.1)")
    parser.add_argument("--port", default="5432", help="DBポート (default: 5432)")
    parser.add_argument("--user", default="postgres", help="DBユーザー (default: postgres)")
    parser.add_argument("--pass", dest="password", default="z", help="DBパスワード (default: z)")
    parser.add_argument("--limit", type=int, default=None, help="取得行数の上限 (default: 全件)")

    # 引数の解析
    args = parser.parse_args()

    # 関数呼び出し
    df_result = get_data_from_table(
        host=args.host,
        port=args.port,
        user=args.user,
        password=args.password,
        db_name=args.db_name,
        table_name=args.table_name,
        limit=args.limit
    )

    # 結果表示
    if not df_result.empty:
        print("\n=== Result Head (First 5 rows) ===")
        print(df_result.head().to_markdown(index=False))
    else:
        print("\nNo data found or connection failed.")