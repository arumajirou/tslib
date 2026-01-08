#!/bin/bash
# ============================================================
# forecast_db.sh - DB保存版 並列実行スクリプト (修正版)
# ============================================================
set -euo pipefail

echo "=== FORECAST DB RUNNER START $(date) ==="

# --- 基本パス設定 --------------------------------------------
BASEDIR="$(cd "$(dirname "$0")" && pwd)"
# タスクCSVが置かれるディレクトリ
FORECAST_DATA_DIR="$BASEDIR/forecast_data"
# 実行するPythonスクリプト (DB版)
RUN_FORECAST_PY="$BASEDIR/tool/forecast_db_runner.py"

# フラグ管理用ディレクトリ (進捗管理用)
FLAG_DIR="$BASEDIR/forecast_flags"
mkdir -p "$FLAG_DIR"
rm -f "$FLAG_DIR"/*

# Condaのパス設定
CONDA_PATH="$HOME/miniconda3"
CONDA_ACTIVATE_SCRIPT="$CONDA_PATH/etc/profile.d/conda.sh"

if [ ! -f "$CONDA_ACTIVATE_SCRIPT" ]; then
    echo "Error: Conda activation script not found at $CONDA_ACTIVATE_SCRIPT"
    exit 1
fi

echo "Base directory: $BASEDIR"
echo "Runner script:  $RUN_FORECAST_PY"
echo "Data directory: $FORECAST_DATA_DIR"

# --- チェック ------------------------------------------------
if [ ! -f "$RUN_FORECAST_PY" ]; then
  echo "エラー: 実行スクリプトが見つかりません: $RUN_FORECAST_PY"
  exit 1
fi

# --- タスクファイルの取得 ------------------------------------
files=($(ls "$FORECAST_DATA_DIR"/*.csv 2>/dev/null | sort || true))

if [ ${#files[@]} -eq 0 ]; then
  echo "エラー: $FORECAST_DATA_DIR にCSVファイルが見つかりません。"
  exit 1
fi

echo "タスクファイル数: ${#files[@]}"

# --- 並列実行ループ ------------------------------------------
jobs_created=0

for csv_file in "${files[@]}"; do
  filename=$(basename "$csv_file")
  job_id="${filename%.*}"
  
  # 進捗監視用ファイルパス
  progress_file="$FLAG_DIR/${job_id}.progress"
  log_file="$FLAG_DIR/${job_id}.log"
  done_file="$FLAG_DIR/${job_id}.done"
  
  echo "🚀 Launching job for: $filename"
  
  # コマンド文字列 (Conda対策済み)
  # forecast_db.sh はデフォルトで forecast_history テーブルを使用するため --table_name 引数は不要ですが
  # 明示的に指定しても問題ありません。ここではデフォルトに任せます。
  cmd_str="set +u; source '$CONDA_ACTIVATE_SCRIPT'; conda activate nc; set -u; cd '$BASEDIR'; python '$RUN_FORECAST_PY' --task_csv '$csv_file' --progress_file '$progress_file' > '$log_file' 2>&1; touch '$done_file'; echo 'Job Finished. Press Enter to close.'; read"

  # Windows Terminal (wt.exe) で実行
  if [ -z "${WSL_DISTRO_NAME:-}" ]; then
      bash -c "$cmd_str" &
  else
      wt.exe -w 0 nt --title "DB_Job_$jobs_created" bash -c "$cmd_str"
  fi

  jobs_created=$((jobs_created + 1))
  sleep 1
done

echo ""
echo "=== 全ジョブ投入完了 ($jobs_created 件) ==="
echo "完了確認: ls -l $FLAG_DIR/*.done"
echo "ログ確認: grep 'Error' $FLAG_DIR/*.log"
echo ""

# --- 簡易監視モード ------------------------------------------
echo "DBへの保存状況を監視しますか？ (Ctrl+Cで終了)"
echo "5秒おきにレコード数を表示します..."

while true; do
    # forecast_history テーブルを監視
    python tool/check_forecast_db.py --table forecast_history | grep "Total Records" || true
    sleep 5
done