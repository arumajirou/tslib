# /mnt/e/env/ts/tslib/tool/init_forecast_db.py
import os
import pandas as pd
from sqlalchemy import create_engine, text

# DB接続設定
DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_USER = os.environ.get("DB_USER", "postgres")
DB_PASS = os.environ.get("DB_PASS", "z")

def init_db():
    # 1. 'postgres' DBに接続して 'forecast' DBを作成
    url_pg = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/postgres"
    engine_pg = create_engine(url_pg, isolation_level="AUTOCOMMIT")
    
    try:
        with engine_pg.connect() as conn:
            # DB存在確認
            res = conn.execute(text("SELECT 1 FROM pg_database WHERE datname='forecast'"))
            if not res.fetchone():
                conn.execute(text("CREATE DATABASE forecast"))
                print("Database 'forecast' created.")
            else:
                print("Database 'forecast' already exists.")
    except Exception as e:
        print(f"DB creation warning: {e}")

    # 2. 'forecast' DBにテーブル作成
    url_fc = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/forecast"
    engine_fc = create_engine(url_fc)

    # テーブル定義 (JSONBを活用して可変のconfigに対応)
    ddl = """
    CREATE TABLE IF NOT EXISTS forecast_history (
        id SERIAL PRIMARY KEY,
        exec_ts TIMESTAMP WITHOUT TIME ZONE,
        loto VARCHAR(50),
        unique_id VARCHAR(50),
        ds DATE,
        ts_type VARCHAR(20),
        y_true DOUBLE PRECISION,
        y_pred DOUBLE PRECISION,
        diff DOUBLE PRECISION,
        model VARCHAR(100),
        process_seconds DOUBLE PRECISION,
        config_json JSONB,
        created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
    );
    
    CREATE INDEX IF NOT EXISTS idx_forecast_loto_uid ON forecast_history (loto, unique_id);
    CREATE INDEX IF NOT EXISTS idx_forecast_ds ON forecast_history (ds);
    """
    
    with engine_fc.begin() as conn:
        conn.execute(text(ddl))
        print("Table 'forecast_history' initialized.")

if __name__ == "__main__":
    init_db()