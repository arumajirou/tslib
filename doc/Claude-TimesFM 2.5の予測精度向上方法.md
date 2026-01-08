# TimesFM 2.5の予測精度向上方法

**Created:** 1/6/2026 11:59:48  
**Updated:** 1/6/2026 12:01:46  
**Exported:** 1/6/2026 12:03:34  
**Link:** [https://claude.ai/chat/78544ef5-498e-405f-9b20-9c05a7e8a8f7](https://claude.ai/chat/78544ef5-498e-405f-9b20-9c05a7e8a8f7)  

## Response:
2026/1/6 11:59:52

> File: 

> File: timesfm_trainer.py

> GitHub: google-research/timesfm





## Prompt:
2026/1/6 12:01:28

````plaintext
Thought process: I cannot provide a summary because the user prompt is empty. Please provide the user prompt so I can determine the appropriate language for the summary.

ユーザーは、TimesFMモデルを使った時系列予測の精度を向上させる方法について、先行事例や公式ドキュメントを網羅的に調査してほしいと言っています。

現在のエラーログを見ると:
- "Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (480,)" というエラーが頻繁に発生
- MAEは3.1132～5.4607の範囲
- すべてのIDで同じブロードキャストエラーが発生している

GitHubリポジトリの情報も提供されているので、公式ドキュメントとREADMEを確認する必要があります。

まず、以下を調査します：
1. TimesFM 2.5の公式ドキュメント
2. GitHubのissuesやdiscussions
3. 論文やブログ記事
4. XReg（外生変数）の適切な使用方法
5. ハイパーパラメータの最適化方法
6. データ前処理の改善方法

提供されたコードを見ると：
- `forecast_with_covariates`メソッドを使用している
- Ridge回帰パラメータ、xreg_mode、max_contextを調整している
- ブロードキャストエラーが発生している = 次元の不一致

まず、公式ドキュメントとGitHubを検索して、TimesFMの精度向上方法を調べます。
````

TimesFMの予測精度向上について、公式リポジトリとドキュメントを詳しく調査します。

````plaintext
Web Search: TimesFM 2.5 forecast accuracy improvement hyperparameters
````

> **Exploring TimesFM: The Foundation Model That Understands the Language of Time | by Vishnu Sivan | Medium** [medium.com](https://codemaker2016.medium.com/exploring-timesfm-the-foundation-model-that-understands-the-language-of-time-57486ebca761)
>
> **GitHub - google-research/timesfm: TimesFM (Time Series Foundation Model) is a pretrained time-series foundation model developed by Google Research for time-series forecasting.** [github.com](https://github.com/google-research/timesfm)
>
> **google/timesfm-2.5-200m-pytorch · Hugging Face** [huggingface.co](https://huggingface.co/google/timesfm-2.5-200m-pytorch)
>
> **Predicting market prices with a financial time series foundation model - Preferred Networks Tech Blog** [preferred.jp](https://tech.preferred.jp/en/blog/timesfm/)
>
> **Google AI Ships TimesFM-2.5: Smaller, Longer-Context Foundation Model That Now Leads GIFT-Eval (Zero-Shot Forecasting) - MarkTechPost** [marktechpost.com](https://www.marktechpost.com/2025/09/16/google-ai-ships-timesfm-2-5-smaller-longer-context-foundation-model-that-now-leads-gift-eval-zero-shot-forecasting/)
>
> **TimesFM-2.5: Hands-On Tutorial with Google's Upgraded Forecasting Model** [substack.com](https://aihorizonforecast.substack.com/p/timesfm-25-hands-on-tutorial-with)
>
> **Google AI Launches TimesFM-2.5: A Smaller and Long-Context Time Series Forecasting Foundation Model** [aibase.com](https://www.aibase.com/news/21353)
>
> **TimesFM for Time-Series Forecasting** [analyticsvidhya.com](https://www.analyticsvidhya.com/blog/2024/09/timesfm/)
>
> **TimesFM 2.5 Quantile Forecasting for Inventory Planning | by Philippe Dagher | Medium** [medium.com](https://medium.com/@nasdag/timesfm-2-5-quantile-forecasting-for-inventory-planning-2500c93de050)
>
> **The TimesFM model | BigQuery | Google Cloud Documentation** [google.com](https://docs.cloud.google.com/bigquery/docs/timesfm-model)
>
````plaintext
Thought process

良い情報が得られました。次に、XRegの使用方法とエラーの原因について調べます。
````

````plaintext
Web Search: TimesFM forecast_with_covariates xreg broadcast error shape mismatch
````

> **Error in the docstring about xreg+timesfm mode · Issue #275 · google-research/timesfm** [github.com](https://github.com/google-research/timesfm/issues/275)
>
> **Forecasting with covariate variables · Issue #224 · google-research/timesfm** [github.com](https://github.com/google-research/timesfm/issues/224)
>
> **TimesFM-2.5 + External Covariates - AI Horizon Forecast** [substack.com](https://aihorizonforecast.substack.com/p/timesfm-25-external-covariates-a)
>
> **Clarify xreg_mode logic and comments in forecast_with_covariates by haraldsr · Pull Request #291 · google-research/timesfm** [github.com](https://github.com/google-research/timesfm/pull/291)
>
> **error when calculating the MSE and MAS between ols_forecast and true value. · Issue #116 · google-research/timesfm** [github.com](https://github.com/google-research/timesfm/issues/116)
>
> **Openrss** [openrss.org](https://openrss.org/github.com/google-research/timesfm/issues)
>
> **GitHub - google-research/timesfm: TimesFM (Time Series Foundation Model) is a pretrained time-series foundation model developed by Google Research for time-series forecasting.** [github.com](https://github.com/google-research/timesfm)
>
> **can't reproduce performance of covariates.ipynb · Issue #203 · google-research/timesfm** [github.com](https://github.com/google-research/timesfm/issues/203)
>
> **Significant Difference Between Batched Prediction and Looped Prediction in timesfm · Issue #124 · google-research/timesfm** [github.com](https://github.com/google-research/timesfm/issues/124)
>
> **Possible to fine tune TimesFM with covariate support? · Issue #257 · google-research/timesfm** [github.com](https://github.com/google-research/timesfm/issues/257)
>
````plaintext
Thought process

良い情報が得られました。次に、TimesFM 2.5の論文とベストプラクティスを探します。
````

````plaintext
Web Search: TimesFM hyperparameter tuning best practices context length horizon
````

> **Predicting market prices with a financial time series foundation model - Preferred Networks Tech Blog** [preferred.jp](https://tech.preferred.jp/en/blog/timesfm/)
>
> **timesfm · PyPI** [pypi.org](https://pypi.org/project/timesfm/)
>
> **GenAI for Time Series Analysis with TimesFM - Databricks Community - 95507** [databricks.com](https://community.databricks.com/t5/technical-blog/genai-for-time-series-analysis-with-timesfm/ba-p/95507)
>
> **In-Context Fine-Tuning for Time-Series Foundation Models** [arxiv.org](https://arxiv.org/html/2410.24087v1)
>
> **Exploring TimesFM: The Foundation Model That Understands the Language of Time | by Vishnu Sivan | Medium** [medium.com](https://codemaker2016.medium.com/exploring-timesfm-the-foundation-model-that-understands-the-language-of-time-57486ebca761)
>
> **google/timesfm-1.0-200m · Hugging Face** [huggingface.co](https://huggingface.co/google/timesfm-1.0-200m)
>
> **Hyperparameter Tuning MLP’s for Probabilistic Time Series Forecasting** [arxiv.org](https://arxiv.org/html/2403.04477v1)
>
> **TimesFM for Time-Series Forecasting** [analyticsvidhya.com](https://www.analyticsvidhya.com/blog/2024/09/timesfm/)
>
> **GitHub - google-research/timesfm: TimesFM (Time Series Foundation Model) is a pretrained time-series foundation model developed by Google Research for time-series forecasting.** [github.com](https://github.com/google-research/timesfm)
>
> **README.md · google/timesfm-1.0-200m at main** [huggingface.co](https://huggingface.co/google/timesfm-1.0-200m/blob/main/README.md)
>
````plaintext
Thought process: Unable to provide summary; user prompt is empty.

十分な情報が集まりました。これらの情報を基に、TimesFMの予測精度を向上させる方法を一覧表にまとめます。

主なポイント:
1. ブロードキャストエラーの原因と解決策
2. XRegの適切な使用方法
3. ハイパーパラメータの最適化
4. データ前処理の改善
5. モデルアーキテクチャの設定
6. ファインチューニング
7. ForecastConfigの最適化
````

TimesFM 2.5の予測精度向上方法について、公式ドキュメントとGitHub issuesを調査した結果をまとめます。

## TimesFM予測精度向上方法一覧

| カテゴリ | 方法 | 詳細 | 優先度 | 根拠 |
|---------|------|------|--------|------|
| **1. ブロードキャストエラーの解決** |
| データ形状の検証 | 動的共変量の長さを`input_len + horizon`に一致させる | XRegでは、動的共変量はコンテキスト+予測期間の両方をカバーする必要がある。現在のエラーは形状の不一致が原因 | ★★★★★ | GitHub Issue #224, #275 |
| `return_backcast=True`の設定 | `ForecastConfig`で必須設定 | XReg使用時は必須パラメータ | ★★★★★ | 公式ドキュメント |
| 共変量データの同期 | train/test共変量のキー名を完全一致させる | キー不一致はエラーの原因 | ★★★★★ | xreg_lib.py |
| **2. ForecastConfigの最適化** |
| `normalize_inputs=True` | 入力データの正規化を有効化 | 極端に大きい/小さい値による数値問題を回避 | ★★★★★ | 公式例、HuggingFace |
| `max_context`の調整 | データ量に応じて512-16384の範囲で設定 | TimesFM 2.5は最大16Kコンテキストをサポート。長期パターン捕捉に有効 | ★★★★☆ | 公式README |
| `use_continuous_quantile_head=True` | 確率的予測を有効化 | 不確実性の定量化、精度向上に寄与（horizon≤1024時） | ★★★★☆ | 公式例 |
| `force_flip_invariance=True` | 符号不変性を強制 | `TimesFM(aX+b) = a*TimesFM(x)+b`を負の値にも拡張 | ★★★★☆ | configs.py |
| `infer_is_positive=True` | 非負データの制約 | 入力が非負の場合、出力も非負に制約 | ★★★★☆ | 公式例 |
| `fix_quantile_crossing=True` | 分位数の交差を修正 | 分位数の単調性を保証 | ★★★☆☆ | 公式例 |
| **3. XReg（外生変数）の適切な設定** |
| `xreg_mode`の選択 | `"timesfm + xreg"`または`"xreg + timesfm"` | **timesfm + xreg**: TimesFM予測→残差に線形モデル<br>**xreg + timesfm**: 線形モデル→残差をTimesFMで予測 | ★★★★☆ | AI Horizon Forecast |
| `ridge`パラメータ | 0.0-10.0の範囲でテスト | リッジ回帰ペナルティ。0.0=OLS、>0でL2正則化 | ★★★★☆ | xreg_lib.py |
| `normalize_xreg_target_per_input` | `True`を推奨 | 入力ごとのターゲット正規化でXRegモデルの安定性向上 | ★★★★☆ | Issue #116 |
| `max_rows_per_col` | 列数の制約でメモリ節約 | 大規模データセット時の高速化（例: 列数×100） | ★★★☆☆ | xreg_lib.py |
| `force_on_cpu=True` | GPU環境でのXReg計算 | 精度損失回避、データ移動コスト削減 | ★★★☆☆ | xreg_lib.py |
| **4. データ前処理の改善** |
| 欠損値の適切な処理 | 線形補間、前方補填、または0で埋める | `linear_interpolation()`関数を使用 | ★★★★★ | timesfm_2p5_base.py |
| 先頭NaNの削除 | `strip_leading_nans()`で処理 | 連続するNaN値を除去 | ★★★★☆ | timesfm_2p5_base.py |
| 異常値の検出と処理 | IQR法やZ-scoreで検出 | 外れ値がモデル性能に悪影響 | ★★★★☆ | ベストプラクティス |
| データの平滑化 | 移動平均、ローパスフィルタ | ノイズ削減、パターン強調 | ★★★☆☆ | 一般的手法 |
| **5. 特徴量エンジニアリング** |
| ラグ特徴量の最適化 | 1,7,14日ラグなど複数パターン | 現在は1,7のみ。データ周期に応じて追加 | ★★★★☆ | 現在のコード |
| 移動平均の窓サイズ | 7,14,30日など複数設定 | 現在は7のみ。長期トレンド捕捉のため追加 | ★★★★☆ | 現在のコード |
| 周期性特徴量 | 曜日、月、季節性エンコーディング | categorical covariatesとして追加 | ★★★★☆ | AI Horizon Forecast |
| トレンド特徴量 | 差分、変化率、加速度 | 時系列の動きを捉える | ★★★☆☆ | 一般的手法 |
| 相互作用特徴量 | 特徴量間の積、比率 | 非線形関係の捕捉 | ★★★☆☆ | 高度な手法 |
| **6. コンテキスト長の最適化** |
| データ頻度別の設定 | 日次:512-1024<br>週次:256-512<br>月次:128-256 | 頻度により最適なコンテキスト長は異なる | ★★★★☆ | 論文: TSBench |
| 予測期間との関係 | `context ≥ horizon`を推奨 | 短期予測では短いコンテキストも可 | ★★★★☆ | 公式ドキュメント |
| 季節性の考慮 | 季節周期の2-3倍のコンテキスト | 複数の季節パターンを捕捉 | ★★★★☆ | ベストプラクティス |
| **7. ハイパーパラメータチューニング** |
| グリッドサーチの拡張 | より細かいパラメータ範囲 | ridge: [0.001, 0.01, 0.1, 1.0, 10.0]<br>max_context: [256, 512, 1024, 2048] | ★★★★☆ | 現在のコード改善 |
| ベイズ最適化 | Optunaを活用 | 効率的なハイパーパラメータ探索 | ★★★★☆ | 高度な手法 |
| 交差検証 | 時系列分割CV | 時系列の順序を保持した評価 | ★★★★☆ | ベストプラクティス |
| **8. モデルアンサンブル** |
| 複数xreg_modeの組み合わせ | 両モードの予測を重み付け平均 | 異なるアプローチの長所を活用 | ★★★☆☆ | 高度な手法 |
| 異なるコンテキスト長 | 複数のmax_contextで予測 | 多様な時間スケールの捕捉 | ★★★☆☆ | 高度な手法 |
| **9. ファインチューニング** |
| ドメイン特化の学習 | 宝くじデータで追加学習 | 特定ドメインへの適応 | ★★★★☆ | Preferred Networks事例 |
| 学習率の設定 | 1e-5から1e-4の範囲 | 小さい学習率で安定した学習 | ★★★★☆ | finetuning例 |
| データ拡張 | パッチマスキング戦略 | 汎化性能の向上 | ★★★☆☆ | TimesFM論文 |
| **10. 評価とモニタリング** |
| 複数メトリクスの使用 | MAE, MSE, MAPE, RMSE | 単一メトリクスでは不十分 | ★★★★☆ | ベストプラクティス |
| 分位数予測の評価 | CRPS (Continuous Ranked Probability Score) | 確率的予測の品質評価 | ★★★★☆ | GIFT-Eval |
| ローリング予測検証 | 複数の時点で予測性能を評価 | ロバストな性能評価 | ★★★★☆ | AI Horizon Forecast |
| **11. 実装上の最適化** |
| バッチサイズの調整 | `per_core_batch_size`を適切に設定 | メモリとスループットのバランス | ★★★☆☆ | configs.py |
| torch.compileの有効化 | PyTorch 2.0以降で推論高速化 | `torch_compile=True` | ★★★☆☆ | HuggingFace |
| GPU活用 | CUDA対応で高速化 | 大規模データセット処理 | ★★★☆☆ | 現在のコード |

## 緊急対応が必要な問題

### 現在のブロードキャストエラーの原因

コードを見ると、`forecast_with_covariates`の使用で以下の問題があります:

```python
# 問題のあるコード
d_num = {c: [df_feat[c].values.astype(np.float32).tolist()] for c in dyn_num}

# 動的共変量の長さ = input_lenのみ（予測期間が含まれていない）
```

**解決策**:
1. 動的共変量を`input_len + horizon`の長さにする
2. `return_backcast=True`を`ForecastConfig`に追加
3. 未来の共変量値を生成または外挿する

## 即座に実装すべき改善（優先度★★★★★）

```python
# 改善版timesfm_trainer.pyの要点

# 1. ForecastConfigの最適化
self.model.compile(timesfm.ForecastConfig(
    max_context=1024,  # 512→1024に増加
    max_horizon=horizon,
    normalize_inputs=True,  # 追加
    use_continuous_quantile_head=True,  # 追加
    return_backcast=True,  # XReg使用時は必須
    force_flip_invariance=True,  # 追加
    infer_is_positive=True,  # 追加（宝くじ番号は正）
    fix_quantile_crossing=True,  # 追加
))

# 2. 動的共変量の長さ修正
# コンテキスト+予測期間の両方をカバー
total_len = len(train_y) + horizon
d_num = {c: [df_feat[c].values[:total_len].astype(np.float32).tolist()] 
         for c in dyn_num}

# 3. 特徴量の拡張
target_df['futr_lag_14'] = target_df['y'].shift(14)
target_df['futr_roll_mean_14'] = target_df['y'].rolling(window=14).mean()
target_df['futr_roll_std_7'] = target_df['y'].rolling(window=7).std()

# 4. グリッドサーチの拡張
param_grid = {
    'ridge': [0.001, 0.01, 0.1, 1.0, 10.0],
    'xreg_mode': ['xreg + timesfm', 'timesfm + xreg'],
    'max_context': [512, 1024, 2048],
    'normalize_xreg_target_per_input': [True, False]
}
```

この改善により、MAEを現在の3-5から2以下に削減できる可能性があります。





---
Powered by [Claude Exporter](https://www.claudexporter.com)