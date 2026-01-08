#!/bin/bash
# ============================================================
# forecast_analysis.sh - ロト指定・自動終了対応版
# ============================================================
set -u

# --- 引数処理 ---
# $1: TOP_N (Default: 3)
# $2: N_RUNS (Default: 20)
# $3: TARGET_LOTO (Default: empty = all)
TOP_N=${1:-3}
N_RUNS=${2:-20}
TARGET_LOTO=${3:-""}

TABLE_NAME="analysis_forecast_history"

# --- 設定 ---
BASEDIR="$(cd "$(dirname "$0")" && pwd)"
FORECAST_DATA_DIR="$BASEDIR/analysis_data"
RUN_FORECAST_PY="$BASEDIR/tool/forecast_db_runner.py"
FLAG_DIR="$BASEDIR/analysis_flags"
CONDA_PATH="$HOME/miniconda3"
CONDA_ACTIVATE_SCRIPT="$CONDA_PATH/etc/profile.d/conda.sh"

if [ ! -f "$CONDA_ACTIVATE_SCRIPT" ]; then
    echo "Error: Conda script not found."
    exit 1
fi

mkdir -p "$FORECAST_DATA_DIR"
mkdir -p "$FLAG_DIR"
rm -f "$FLAG_DIR"/*

# --- 関数定義 ---
activate_env() {
    set +u
    source "$CONDA_ACTIVATE_SCRIPT"
    conda activate nc
    set -u
}

cleanup() {
    echo ""
    echo "🛑 Stopping all jobs..."
    jobs -p | xargs -r kill
    wait
    echo "Cleanup complete."
}
trap cleanup EXIT SIGINT SIGTERM

echo "=== FORECAST ANALYSIS RUNNER START $(date) ==="
if [ -z "$TARGET_LOTO" ]; then
    echo "Config: Top N = $TOP_N, Runs Back = $N_RUNS, Target = ALL"
else
    echo "Config: Top N = $TOP_N, Runs Back = $N_RUNS, Target = $TARGET_LOTO"
fi

# 1. DB初期化
( activate_env; python "$BASEDIR/tool/init_analysis_db.py" )

# 2. タスク生成
echo "--- Generating Tasks ---"
if [ -z "$TARGET_LOTO" ]; then
    ( activate_env; python "$BASEDIR/tool/plan_analysis_tasks.py" --top_n $TOP_N )
else
    ( activate_env; python "$BASEDIR/tool/plan_analysis_tasks.py" --top_n $TOP_N --loto_type "$TARGET_LOTO" )
fi

if [ -f "forecast_tasks_analysis.csv" ]; then
    mv forecast_tasks_analysis.csv "$FORECAST_DATA_DIR/tasks_01.csv"
fi

# 3. 実行パート
files=($(ls "$FORECAST_DATA_DIR"/*.csv 2>/dev/null | sort || true))

if [ ${#files[@]} -eq 0 ]; then
    echo "No task files found (maybe filtered out?)"
    exit 0
fi

echo "--- Launching Jobs ---"

# シングルジョブ（通常）
if [ ${#files[@]} -eq 1 ]; then
    csv_file="${files[0]}"
    filename=$(basename "$csv_file")
    job_id="${filename%.*}"
    log_file="$FLAG_DIR/${job_id}.log"
    
    echo "🚀 Running single job: $filename"
    echo "   (Press Ctrl+C to stop)"
    
    (
        activate_env
        cd "$BASEDIR"
        python "$RUN_FORECAST_PY" \
            --task_csv "$csv_file" \
            --table_name "$TABLE_NAME" \
            --n_runs "$N_RUNS" \
            2>&1 | tee "$log_file"
    )

# 並列ジョブ（ファイル分割時など）
else
    for csv_file in "${files[@]}"; do
        filename=$(basename "$csv_file")
        job_id="${filename%.*}"
        log_file="$FLAG_DIR/${job_id}.log"
        
        echo "🚀 Launching background job for: $filename"
        
        (
            activate_env
            cd "$BASEDIR"
            python "$RUN_FORECAST_PY" \
                --task_csv "$csv_file" \
                --table_name "$TABLE_NAME" \
                --n_runs "$N_RUNS" \
                > "$log_file" 2>&1
        ) &
    done
    
    echo "running in parallel. Waiting for completion..."
    wait
fi

echo "All Done."