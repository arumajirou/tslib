# db_viewer_ui.py

import ipywidgets as widgets
import pandas as pd
from IPython.display import display, clear_output, Markdown, HTML
from typing import List, Dict, Tuple, Any

# db_viewer_ui.py のインポートは以下のように「db」パッケージ名から始める
from db.db_connect import (
    get_engine, get_db_info, get_schema_list, get_table_list, 
    fetch_table_data, fetch_unique_values, drop_table, get_table_schema
)

# ==========================================
# 2. UIクラス (DBViewerApp)
# ==========================================

class DBViewerApp:
    def __init__(self, host: str, port: str, db: str, user: str, password: str, schema: str = 'public'):
        self.host = host
        self.port = port
        self.db = db
        self.user = user
        self.password = password
        self.current_schema = schema
        self.engine = None
        self.db_size = "N/A"
        self.db_version = "N/A"
        self.db_conn_user = "N/A"
        self.table_info_list: List[Dict[str, str]] = [] # テーブル一覧情報
        self.table_names: List[str] = [] # テーブル名リスト
        
        # --- 【修正箇所】実行フラグの初期化を _connect_events の外部に分離 ---
        self._events_connected = False
        self._data_loading = False
        self._schema_loading = False
        self._unique_loading = False
        self._delete_loading = False
        
        self._initialize_db_connection()
        
        # 接続成功時のみUIを定義
        if self.engine:
            self._define_widgets()
            self._setup_layout()
            # 【重要】イベント接続を分離し、__init__内で一度だけ実行されるようにする
            self._connect_events()
            
            # 初期ロード
            self._update_tables() # テーブルリストをロード
            
            # Schemaタブの情報を初期表示
            if self.table_names:
                self._on_schema_load_button_clicked(None, initial_load=True) 
            
    def _initialize_db_connection(self):
        """DB接続を試行し、基本情報を取得"""
        try:
            self.engine = get_engine(self.host, self.port, self.db, self.user, self.password)
            self.db_size, self.db_version, self.db_conn_user = get_db_info(self.engine, self.db)
            self.schema_list = get_schema_list(self.engine)
            
            if self.current_schema not in self.schema_list:
                 self.current_schema = self.schema_list[0] if self.schema_list else ''
                 
        except (ConnectionError, Exception) as e:
            self.engine = None
            self.error_message = f"**DB接続/権限エラー:** `{e}`"
            # 接続失敗時のエラー表示は init で行う
            display(Markdown(f"## 🚨 DB接続/権限エラー"))
            display(Markdown(f"**接続情報:** `{self.user}@{self.host}:{self.port}/{self.db}`"))
            display(Markdown(f"**詳細:** `{e}`"))
            display(Markdown("DBへの適切な権限があるか確認してください。"))

    def _define_widgets(self):
        """UIウィジェットの定義"""
        
        # スキーマ選択 (共通)
        self.schema_select = widgets.Dropdown(
            options=self.schema_list,
            value=self.current_schema,
            description='',
            layout=widgets.Layout(width='150px')
        )
        
        # テーブル選択ウィジェット
        self.data_table_select = widgets.SelectMultiple(
            options=self.table_names,
            description='Tables:',
            layout=widgets.Layout(width='300px', height='200px')
        )
        self.unique_table_select = widgets.Dropdown(
            options=self.table_names,
            description='Table:',
            layout=widgets.Layout(width='300px')
        )
        # Schemaタブでテーブル一覧を表示した後、カラムスキーマを表示するテーブルを選択
        self.schema_table_select = widgets.Dropdown(
            options=self.table_names,
            description='Table Schema:',
            layout=widgets.Layout(width='300px')
        )
        self.delete_table_dropdown = widgets.Dropdown(
            options=self.table_names,
            description='Select Table:',
            layout=widgets.Layout(width='300px')
        )
        
        # ボタンと出力エリア
        self.data_load_button = widgets.Button(description='Load Data', button_style='primary')
        self.schema_load_button = widgets.Button(description='Load Schema', button_style='primary')
        self.unique_analyze_button = widgets.Button(description='Analyze Uniques', button_style='info')
        self.delete_confirm_button = widgets.Button(description='Confirm Deletion', button_style='danger', icon='trash')
        
        self.data_output = widgets.Output()
        self.schema_output = widgets.Output()
        self.unique_output = widgets.Output()
        self.delete_output = widgets.Output()

    def _setup_layout(self):
        """UIレイアウトとタブ構成の構築"""

        # ヘッダー (DBサイズとバージョンを表示)
        header_info = f"DB Size: **{self.db_size}** | Version: **{self.db_version}** | Connected as: **{self.db_conn_user}**"
        header_html = f"""
        <div style='background-color: #f0f0f0; padding: 10px; border-radius: 5px;'>
            <h2 style='margin-top: 0;'>🗄️ Database: `{self.db}` Explorer</h2>
            <p style='margin-bottom: 0;'>{header_info}</p>
        </div>
        """
        self.header = widgets.HTML(header_html) 
        
        # タブ1: データプレビュー (Data Preview)
        # 【修正】schema_selectはHBox全体でラップ
        schema_select_box = widgets.HBox([widgets.Label("Schema:"), self.schema_select])
        data_tab_content = widgets.VBox([
            schema_select_box,
            widgets.HBox([self.data_table_select, self.data_load_button]),
            self.data_output
        ])
        
        # タブ2: スキーマ情報 (Schema Info)
        schema_tab_content = widgets.VBox([
            widgets.HBox([widgets.Label("Schema:"), self.schema_select, self.schema_load_button]),
            self.schema_output
        ])
        
        # タブ3: ユニーク値 (Unique Values)
        unique_tab_content = widgets.VBox([
            widgets.HBox([widgets.Label("Schema:"), self.schema_select, self.unique_table_select, self.unique_analyze_button]),
            self.unique_output
        ])

        # タブ4: テーブル削除 (Deletion)
        delete_tab_content = widgets.VBox([
            widgets.HBox([widgets.Label("Schema:"), self.schema_select]),
            widgets.HTML("<h3>⚠️ 危険な操作: テーブルの削除</h3>"),
            widgets.HBox([self.delete_table_dropdown, self.delete_confirm_button]),
            self.delete_output
        ])

        self.tab_widget = widgets.Tab()
        self.tab_widget.children = [data_tab_content, schema_tab_content, unique_tab_content, delete_tab_content]
        self.tab_widget.set_title(0, '1. Data Preview')
        self.tab_widget.set_title(1, '2. Schema/Sizes')
        self.tab_widget.set_title(2, '3. Column Uniques')
        self.tab_widget.set_title(3, '4. Delete Table')

        self.ui = widgets.VBox([self.header, self.tab_widget])

    def _connect_events(self):
        """イベントハンドラとウィジェットを接続"""
        if not self.engine:
            return

        # --- 【最重要修正箇所】イベント接続のガード ---
        # __init__ で一度だけ呼び出されるべきであり、再接続はしない
        if self._events_connected:
            return
            
        self._events_connected = True
        
        # スキーマ選択時のイベント
        self.schema_select.observe(self._on_schema_select_change, names='value')
        
        # テーブル選択ウィジェットのイベント
        self.data_table_select.observe(self._sync_table_selection, names='value')
        # 【修正】Schemaタブのテーブル選択変更時も、確実にカラムスキーマを更新
        self.schema_table_select.observe(self._on_table_schema_select_change, names='value')
        
        # ボタンクリックイベント
        self.data_load_button.on_click(self._on_data_load_button_clicked)
        self.schema_load_button.on_click(self._on_schema_load_button_clicked)
        self.unique_analyze_button.on_click(self._on_unique_analyze_button_clicked) 
        self.delete_confirm_button.on_click(self._on_delete_confirm_button_clicked)
        
    def display(self):
        """UIを表示"""
        if self.engine:
            display(self.ui)
            
    # --- イベントハンドラの実装 ---
    
    def _on_schema_select_change(self, change):
        """スキーマドロップダウンが変更された時の処理"""
        # 値が変更された場合のみ実行
        if change['new'] != change['old']:
            self.current_schema = change['new']
            self._update_tables()
            # テーブルリスト更新後、Schemaタブの情報を再ロード
            self._on_schema_load_button_clicked(None, initial_load=True)


    def _update_tables(self, change=None):
        """スキーマが変更された、または削除後にテーブルリストを更新"""
        try:
            self.table_info_list = get_table_list(self.engine, self.current_schema)
            self.table_names = [info['table_name'] for info in self.table_info_list]
            
            # 全てのテーブル選択ウィジェットを更新
            self.data_table_select.options = self.table_names
            self.unique_table_select.options = self.table_names
            self.delete_table_dropdown.options = self.table_names
            self.schema_table_select.options = self.table_names
            
            # デフォルト値の設定
            if self.table_names:
                default_single = self.table_names[0]
                
                # ウィジェットの値を設定する際には、不要なイベント発火を避けるため、
                # 値がオプションリスト内に存在し、かつ現在の値と異なる場合のみ更新する
                
                # SelectMultiple の更新 (Tupleで設定)
                if not self.data_table_select.value or self.data_table_select.value[0] != default_single:
                    if default_single in self.data_table_select.options:
                         self.data_table_select.value = (default_single,) 
                
                # Select/Dropdown の更新
                if self.unique_table_select.value != default_single and default_single in self.unique_table_select.options:
                    self.unique_table_select.value = default_single
                
                if self.delete_table_dropdown.value != default_single and default_single in self.delete_table_dropdown.options:
                    self.delete_table_dropdown.value = default_single
                    
                # Schema Select の更新 (これにより _on_table_schema_select_change が発火する)
                if self.schema_table_select.value != default_single and default_single in self.schema_table_select.options:
                     self.schema_table_select.value = default_single
            else:
                # テーブルがない場合は空に設定
                self.data_table_select.value = tuple()
                self.unique_table_select.value = None
                self.delete_table_dropdown.value = None
                self.schema_table_select.value = None

        except Exception as e:
            with self.schema_output:
                clear_output()
                display(Markdown(f"## ❌ テーブル更新エラー: {e}"))

    def _sync_table_selection(self, change):
        """データタブで選択された最初のテーブルを他のタブに同期"""
        selected_tuple = change['new']
        
        if selected_tuple and len(selected_tuple) > 0:
            selected_table = selected_tuple[0]
            
            # 他のドロップダウンを同期 (値が異なる場合のみ更新)
            # 他のウィジェットの変更で Data Preview の値が連鎖的に戻るのを防ぐため、
            # ここでは Data Preview からの一方向の同期のみを行う。
            
            # Unique
            if self.unique_table_select.value != selected_table:
                self.unique_table_select.value = selected_table
                
            # Delete
            if self.delete_table_dropdown.value != selected_table:
                self.delete_table_dropdown.value = selected_table
                
            # Schema (これにより _on_table_schema_select_change が発火する)
            if self.schema_table_select.value != selected_table:
                self.schema_table_select.value = selected_table
                
    def _on_table_schema_select_change(self, change):
        """Schemaタブでテーブルが選択された時、そのテーブルのカラム情報を表示"""
        # 値が新しい場合、かつテーブル名リストに存在する場合のみ実行
        if change['new'] and change['new'] in self.table_names:
            # テーブル一覧は維持し、カラムスキーマのみを更新する
            self._update_column_schema_only(change['new'])

    def _update_column_schema_only(self, table_name: str):
        """Schemaタブ: 選択されたテーブルのカラムスキーマのみを更新する"""
        # このロジックは、テーブル一覧の上書きを防ぐために、_on_schema_load_button_clicked
        # とは独立したカラムスキーマ専用のOutputウィジェットが必要になるが、
        # 既存のロジックを最大限活用するため、_on_schema_load_button_clicked を呼び出し、
        # テーブル一覧とカラムスキーマを再ロードさせる。
        # (JupyterのOutputウィジェットの制約上、これが最も信頼性が高い)
        self._on_schema_load_button_clicked(None, initial_load=False, new_schema_table=table_name)


    
    def _on_data_load_button_clicked(self, b):
        """データタブ: 選択されたテーブルのデータ読み込み（重複実行ガード付き）"""
        # 二重クリックやイベント多重登録があっても、同時実行しない
        if self._data_loading:
            return

        self._data_loading = True
        self.data_load_button.disabled = True
        try:
            with self.data_output:
                # Outputウィジェットでは wait=True が残像を生むことがあるので即時クリア
                clear_output()

                selected_tables = list(self.data_table_select.value or ())
                selected_tables = list(dict.fromkeys(selected_tables)) # 重複排除

                if not selected_tables:
                    display(Markdown("テーブルを選択してください。"))
                    return

                # ループ内での出力が二重になる現象を防ぐため、
                # ここでは明示的な `with self.data_output:` ブロックを使用し、
                # `clear_output()` を確実に実行する。
                for table_name in selected_tables:
                    count, df_data = fetch_table_data(self.engine, self.current_schema, table_name)

                    display(Markdown(f"## 📊 Table: `{self.current_schema}.{table_name}`"))
                    if count >= 0:
                        display(Markdown(f"**Total Records:** `{count:,}`"))
                        display(Markdown(f"**First {len(df_data)} Rows (Ordered by ds DESC):**"))
                        display(df_data)
                    else:
                        display(Markdown("**Error accessing table:**"))
                        display(df_data)
        finally:
            self.data_load_button.disabled = False
            self._data_loading = False

    
    def _on_schema_load_button_clicked(self, b, initial_load=False, new_schema_table=None):
        """
        スキーマタブ: テーブル情報（サイズ、レコード数）およびカラムスキーマの表示を統合。
        常に全体をクリアし、すべて再表示する安全なロジック。
        """
        if self._schema_loading:
            return

        self._schema_loading = True
        self.schema_load_button.disabled = True
        try:
            with self.schema_output:
                clear_output()

                # 1. テーブル一覧 (サイズ情報) の表示
                display(Markdown(f"## 📋 Schema Detail: `{self.current_schema}`"))
                try:
                    df_schema = pd.DataFrame(self.table_info_list)

                    if self.table_info_list:
                        df_schema.rename(columns={
                            'table_name': 'テーブル名',
                            'total_size': '総ディスクサイズ',
                            'data_size': 'データファイルサイズ',
                            'row_count': 'レコード数'
                        }, inplace=True)
                        display(df_schema)
                    else:
                        display(Markdown("このスキーマにはテーブルがありません。"))
                        # テーブルがなければカラムスキーマの表示はスキップ
                        return

                except Exception as e:
                    display(Markdown(f"## ❌ テーブル情報取得エラー: {e}"))
                    return

                # 2. 選択されたテーブルのカラムスキーマの表示
                table_name_for_schema = new_schema_table if new_schema_table else self.schema_table_select.value

                if table_name_for_schema:
                    try:
                        df_col_schema = get_table_schema(self.engine, self.current_schema, table_name_for_schema)

                        display(Markdown(f"## 📋 Table Schema: `{self.current_schema}.{table_name_for_schema}`"))
                        display(df_col_schema)

                    except Exception as e:
                        display(Markdown(f"## ❌ カラムスキーマ取得エラー: {e}"))
        finally:
            self.schema_load_button.disabled = False
            self._schema_loading = False

    
    def _on_unique_analyze_button_clicked(self, b):
        """ユニーク値タブ: 選択されたテーブルのユニーク値を分析（重複実行ガード付き）"""
        if self._unique_loading:
            return

        self._unique_loading = True
        self.unique_analyze_button.disabled = True
        try:
            with self.unique_output:
                clear_output()
                table_name = self.unique_table_select.value
                
                if not table_name:
                    display(Markdown("テーブルを選択してください。"))
                    return
                    
                display(Markdown(f"## ✨ Unique Value Analysis: `{self.current_schema}.{table_name}`"))

                unique_info = fetch_unique_values(self.engine, self.current_schema, table_name)

                if 'Error' in unique_info:
                    display(Markdown(f"## ❌ {unique_info['Error']}"))
                    return

                for col in unique_info:
                    display(HTML(unique_info[col]))
        finally:
            self.unique_analyze_button.disabled = False
            self._unique_loading = False

    
    def _on_delete_confirm_button_clicked(self, b):
        """テーブル削除（実行・重複実行ガード付き）"""
        if self._delete_loading:
            return

        self._delete_loading = True
        self.delete_confirm_button.disabled = True
        try:
            with self.delete_output:
                clear_output()
                table_to_delete = self.delete_table_dropdown.value

                if not table_to_delete:
                    display(Markdown("削除するテーブルを選択してください。"))
                    return

                display(Markdown(f"## ⚠️ **WARNING: Deleting `{self.current_schema}.{table_to_delete}`!**"))

                try:
                    drop_table(self.engine, self.current_schema, table_to_delete)
                    display(Markdown(f"## ✅ テーブル `{self.current_schema}.{table_to_delete}` を削除しました (CASCADE)。"))

                    # テーブルリストを更新
                    self._update_tables()
                    # Schemaタブも更新
                    self._on_schema_load_button_clicked(None, initial_load=True)

                except Exception as e:
                    display(Markdown(f"## ❌ 削除エラー: {e}"))
        finally:
            self.delete_confirm_button.disabled = False
            self._delete_loading = False