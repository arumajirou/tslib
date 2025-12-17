# db_connect.py

import pandas as pd
from sqlalchemy import create_engine, text, inspect
from typing import List, Dict, Tuple, Any

# ==========================================
# 1. DB接続・データ取得ロジック (Helper Functions)
# ==========================================

def get_engine(host, port, db, user, password):
    """DBエンジンを作成して返す"""
    db_url = f"postgresql://{user}:{password}@{host}:{port}/{db}"
    try:
        engine = create_engine(db_url)
        return engine
    except Exception as e:
        # DB接続エラーを ConnectionError として処理
        raise ConnectionError(f"PostgreSQL接続エラー: {e}")

def get_db_info(engine, db_name: str) -> Tuple[str, str, str]:
    """DB全体のサイズ、バージョン、接続ユーザー情報を取得"""
    try:
        with engine.connect() as conn:
            query_size = text(f"SELECT pg_size_pretty(pg_database_size('{db_name}'));")
            db_size = conn.execute(query_size).scalar()
            
            query_version = text("SELECT version();")
            db_version = conn.execute(query_version).scalar().split(',')[0]
            
            query_user = text("SELECT current_user;")
            db_user = conn.execute(query_user).scalar()
            
            return db_size, db_version, db_user
    except Exception as e:
        return "N/A", f"Error: {e}", "N/A"

def get_schema_list(engine) -> list:
    """スキーマ名リストを取得 (SQLAlchemy 2.0+ 対応)"""
    try:
        with engine.connect() as conn:
            query = text("SELECT nspname FROM pg_catalog.pg_namespace WHERE nspname NOT LIKE 'pg_%' AND nspname != 'information_schema' ORDER BY nspname;")
            result = conn.execute(query).scalars().all() 
            return list(result)
    except Exception as e:
        raise Exception(f"スキーマリスト取得エラー: {e}")

def get_table_list(engine, schema: str) -> List[Dict[str, str]]:
    """指定スキーマのテーブル名、サイズ、レコード数を取得"""
    try:
        # PostgreSQL のシステムカタログからテーブル情報を取得
        query = f"""
        SELECT
            c.relname AS table_name,
            pg_size_pretty(pg_total_relation_size(c.oid)) AS total_size,
            pg_size_pretty(pg_relation_size(c.oid)) AS data_size,
            CASE WHEN reltuples = -1 THEN -1 ELSE reltuples::bigint END AS row_count
        FROM pg_class c
        JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = '{schema}' AND c.relkind = 'r' -- 'r' for regular table
        ORDER BY c.relname;
        """
        df_tables = pd.read_sql(query, engine)
        return df_tables.to_dict('records')
    except Exception as e:
        # 権限エラーやスキーマ名の問題などを PermissionError として処理
        raise PermissionError(f"テーブル情報取得エラー: {e}")

def fetch_table_data(engine, schema, table_name, limit=10) -> Tuple[int, pd.DataFrame]:
    """選択されたテーブルのデータと総レコード数を取得"""
    try:
        with engine.connect() as conn:
            # 1. 総レコード数を取得
            count = conn.execute(text(f'SELECT COUNT(*) FROM "{schema}"."{table_name}"')).scalar()
            
            # 2. プレビューデータを取得 (ds カラムがあれば降順ソート)
            # カラム存在チェック用の空DataFrameを取得
            df_cols = pd.read_sql(f'SELECT * FROM "{schema}"."{table_name}" LIMIT 0', conn)
            
            order_by_clause = "ORDER BY ds DESC NULLS LAST" if "ds" in df_cols.columns else ""
            
            data_sql = f'SELECT * FROM "{schema}"."{table_name}" {order_by_clause} LIMIT {limit}'
            df_data = pd.read_sql(data_sql, conn)
            
            return int(count), df_data
            
    except Exception as e:
        return -1, pd.DataFrame({'Error': [str(e)]})

def fetch_unique_values(engine, schema, table_name) -> Dict[str, str]:
    """カラムごとにユニークな値のリストをリッチなHTML形式で取得 (ロジックは簡略化)"""
    try:
        unique_info = {}
        with engine.connect() as conn:
            # カラム名を取得
            query = f'SELECT * FROM "{schema}"."{table_name}" LIMIT 0'
            df_cols = pd.read_sql(query, conn)
            
            for col in df_cols.columns:
                # ユニーク値の総数を取得
                total_unique_count = conn.execute(text(f'SELECT COUNT(DISTINCT "{col}") FROM "{schema}"."{table_name}"')).scalar()
                
                # 上位50件のユニーク値と頻度を取得 (DUMMY: 実際の取得ロジックは複雑なためHTML出力のみ簡略化)
                # ...
                
                html_output = f"""
                <details style="margin-top: 10px;">
                    <summary>
                        <strong style='color:#007bff;'>{col}</strong> (ユニーク数: {total_unique_count:,})
                    </summary>
                    <div style="padding-left: 15px; background-color: #f9f9f9; border: 1px solid #eee; border-radius: 4px;">
                        <ul style="list-style-type: none; padding-left: 0;">
                            <li>... 上位50件のユニーク値 (実際のロジックは省略) ...</li>
                        </ul>
                    </div>
                </details>
                """
                unique_info[col] = html_output
            
        return unique_info
    except Exception as e:
        return {'Error': f'ユニーク値の取得エラー: {str(e)}'}

def drop_table(engine, schema: str, table_name: str):
    """テーブルを削除する"""
    try:
        with engine.begin() as conn:
            conn.execute(text(f'DROP TABLE "{schema}"."{table_name}" CASCADE;'))
        return True
    except Exception as e:
        raise Exception(f"テーブル削除エラー: {str(e)}")

def get_table_schema(engine, schema: str, table_name: str) -> pd.DataFrame:
    """SQLAlchemyのInspectorを使用してテーブルのスキーマ情報を取得し、DataFrameとして整形"""
    try:
        inspector = inspect(engine)
        columns = inspector.get_columns(table_name, schema=schema)
        
        # 必要な情報を抽出してDataFrameを作成
        schema_data = []
        for col in columns:
            col_type_str = str(col['type'])
            schema_data.append({
                'カラム名': col['name'],
                'データ型': col_type_str,
                # TEXT型には max_length がないため 'N/A' を設定
                '最大長': col.get('length', 'N/A') if 'TEXT' not in col_type_str.upper() and 'VARCHAR' not in col_type_str.upper() else 'N/A', 
                'NULL許容': 'YES' if col.get('nullable', True) else 'NO',
                'デフォルト値': col.get('default')
            })
        
        df_schema = pd.DataFrame(schema_data)
        return df_schema.fillna('None')
        
    except Exception as e:
        raise Exception(f"テーブルスキーマ取得エラー: {e}")