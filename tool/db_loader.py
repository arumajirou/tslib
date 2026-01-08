import os
import argparse
import pandas as pd
from sqlalchemy import create_engine, text

# ---------------------------------------------------------
# 1. データ取得関数 (Core Function)
# ---------------------------------------------------------
def get_data(
    db_name: str, 
    table_name: str, 
    host: str = None, 
    port: str = None, 
    user: str = None, 
    password: str = None, 
    limit: int = None
) -> pd.DataFrame:
    """
    指定されたDB設定とテーブル名に基づいてデータを取得し、DataFrameを返します。
    引数が指定されない場合は、環境変数またはデフォルト値を使用します。
    """
    # 引数がNoneの場合、環境変数 または デフォルト値 を使用 (優先順位: 引数 > 環境変数 > デフォルト)
    _host = host or os.environ.get("DB_HOST", "127.0.0.1")
    _port = port or os.environ.get("DB_PORT", "5432")
    _user = user or os.environ.get("DB_USER", "postgres")
    _pass = password or os.environ.get("DB_PASS", "z")

    # 接続URLの構築
    url = f"postgresql+psycopg2://{_user}:{_pass}@{_host}:{_port}/{db_name}"
    
    try:
        engine = create_engine(url)
        
        # クエリ作成
        query = f"SELECT * FROM {table_name}"
        if limit:
            query += f" LIMIT {limit}"
            
        print(f"Connecting to [{db_name}] at {_host}:{_port}...")
        
        # 接続とデータ取得
        with engine.connect() as conn:
            df = pd.read_sql(text(query), conn)
            
        print(f"-> Success! Fetched {len(df)} rows from '{table_name}'.")
        return df

    except Exception as e:
        print(f"\n[Error] Failed to fetch data.")
        print(f"Details: {e}")
        return pd.DataFrame()

# ---------------------------------------------------------
# 2. メイン実行部 (Command Line Interface)
# ---------------------------------------------------------
if __name__ == "__main__":
    # コマンドライン引数の設定
    parser = argparse.ArgumentParser(description="Load data from DB into DataFrame")
    
    # 必須引数
    parser.add_argument("db_name", help="Database name")
    parser.add_argument("table_name", help="Table name")
    
    # オプション引数 (指定がなければNoneとなり、関数内で環境変数が使われる)
    parser.add_argument("--host", help="DB Host")
    parser.add_argument("--port", help="DB Port")
    parser.add_argument("--user", help="DB User")
    parser.add_argument("--pass", dest="password", help="DB Password")
    parser.add_argument("--limit", type=int, help="Limit rows")

    args = parser.parse_args()

    # 関数を呼び出して df に格納
    df = get_data(
        db_name=args.db_name,
        table_name=args.table_name,
        host=args.host,
        port=args.port,
        user=args.user,
        password=args.password,
        limit=args.limit
    )

    # === ここで df を使った処理が可能 ===
    if not df.empty:
        print("\n--- DataFrame Head ---")
        print(df.head().to_markdown(index=False))
        # 例: CSVに保存する場合
        # df.to_csv(f"{args.table_name}.csv", index=False)
    else:
        print("df is empty.")