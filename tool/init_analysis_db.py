import os
import psycopg2
from sqlalchemy import create_engine, text

# DB接続情報
DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_USER = os.environ.get("DB_USER", "postgres")
DB_PASS = os.environ.get("DB_PASS", "z")
DB_NAME = "forecast"

def init_analysis_db():
    url = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(url)

    # テーブル定義 (カラムを追加: model_source_uid, dir_path)
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS analysis_forecast_history (
        id SERIAL PRIMARY KEY,
        exec_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        loto VARCHAR(20),
        unique_id VARCHAR(10),        -- 予測対象 (Target)
        model_source_uid VARCHAR(10), -- 学習元 (Source) ★追加
        ds DATE,
        ts_type VARCHAR(10),
        y_true FLOAT,
        y_pred FLOAT,
        diff FLOAT,
        model VARCHAR(50),
        process_seconds FLOAT,
        dir_path TEXT,                -- モデルパス ★追加
        config_json JSONB,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """
    
    # 既存のカラムがない場合のALTER文 (既存データを維持したい場合用)
    # ですが、今回は分析用テーブルなのでDROPして作り直す方が安全かつ簡単です
    drop_sql = "DROP TABLE IF EXISTS analysis_forecast_history;"

    with engine.connect() as conn:
        # ★注意: テーブル構造が変わるため、一度DROPします
        conn.execute(text(drop_sql))
        conn.execute(text(create_table_sql))
        conn.commit()

    print(f"Table 'analysis_forecast_history' (re)initialized with new columns.")

if __name__ == "__main__":
    init_analysis_db()