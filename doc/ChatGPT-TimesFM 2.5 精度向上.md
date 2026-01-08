# TimesFM 2.5 精度向上

**User:** Anonymous (tajimaharu98@gmail.com)  
**Created:** 1/6/2026 11:57:26  
**Updated:** 1/6/2026 12:02:50  
**Exported:** 1/6/2026 12:03:25  
**Link:** [https://chatgpt.com/c/695c79fe-9270-8323-94b7-92c6f4b4f57a](https://chatgpt.com/c/695c79fe-9270-8323-94b7-92c6f4b4f57a)  

## Prompt:
timesfm\_trainer.py

Python

## 役割
- あなたは優秀なリードエンジニアです
- 特に時系列分析や時系列予測モデルの優秀な研究者兼データサイエンティストです
!python /mnt/e/env/ts/tslib/model/timesfm/model/timesfm_trainer.py \
  --loto "loto6" \
  --ts_type "raw" 
Loading TimesFM 2.5 model (200M PyTorch)...
config.json: 100%|█████████████████████████████| 475/475 [00:00<00:00, 9.40MB/s]
Downloaded.
Fetching and merging data from database...
Processing IDs: ['N1', 'N2', 'N3', 'N4', 'N5', 'N6']
[N1] 有効な動的数値特徴量数: 3
[N1] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (480,) 
[N1] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (992,) 
[N1] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (480,) 
[N1] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (992,) 
[N1] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (480,) 
[N1] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (992,) 
[N1] Best MAE: 3.1132 with {'ridge': 0.1, 'xreg_mode': 'xreg + timesfm', 'max_context': 512}
[N2] 有効な動的数値特徴量数: 3
[N2] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (480,) 
[N2] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (992,) 
[N2] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (480,) 
[N2] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (992,) 
[N2] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (480,) 
[N2] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (992,) 
[N2] Best MAE: 4.5077 with {'ridge': 0.1, 'xreg_mode': 'xreg + timesfm', 'max_context': 512}
[N3] 有効な動的数値特徴量数: 3
[N3] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (480,) 
[N3] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (992,) 
[N3] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (480,) 
[N3] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (992,) 
[N3] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (480,) 
[N3] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (992,) 
[N3] Best MAE: 4.5344 with {'ridge': 10.0, 'xreg_mode': 'xreg + timesfm', 'max_context': 512}
[N4] 有効な動的数値特徴量数: 3
[N4] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (480,) 
[N4] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (992,) 
[N4] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (480,) 
[N4] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (992,) 
[N4] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (480,) 
[N4] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (992,) 
[N4] Best MAE: 5.4607 with {'ridge': 0.1, 'xreg_mode': 'xreg + timesfm', 'max_context': 512}
[N5] 有効な動的数値特徴量数: 3
[N5] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (480,) 
[N5] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (992,) 
[N5] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (480,) 
[N5] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (992,) 
[N5] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (480,) 
[N5] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (992,) 
[N5] Best MAE: 5.3972 with {'ridge': 1.0, 'xreg_mode': 'xreg + timesfm', 'max_context': 512}
[N6] 有効な動的数値特徴量数: 3
[N6] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (480,) 
[N6] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (992,) 
[N6] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (480,) 
[N6] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (992,) 
[N6] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (480,) 
[N6] Combination failed (timesfm + xreg): operands could not be broadcast together with shapes (2019,) (992,) 
[N6] Best MAE: 3.6060 with {'ridge': 1.0, 'xreg_mode': 'xreg + timesfm', 'max_context': 512}
より予測精度を向上させる方法を先行事例、公式ドキュメントなどを網羅的、再帰的、探索的に検索、調査して考察、分析、解析してください
方法を一覧表でまとめてください
https://github.com/google-research/timesfm

## Response:
思考時間: 4m 18s

結論：**TimesFM 2.5 で精度を上げる“効く順”は**、①**評価設計（リーク排除・バックテスト）**→②**TimesFM 2.5 の推奨フラグを有効化**→③**XReg（外生変数）の「長さ・未来利用可能性・モード」整合**→④（必要なら）**コンテキスト長を伸ばす／微調整（finetuning）**です。いま出ている broadcast エラーは、**`timesfm + xreg` 側が内部で学習長を `input_patch_len` 分だけ短くする挙動**と整合しないことが主因っぽいです（512→480、1024→992 というズレがログと一致）。[GitHub](https://github.com/google-research/timesfm/issues/275)

* * *

### 精度向上の施策一覧（TimesFM 2.5 / XReg 前提）

| # | 施策 | 何が良くなる？（狙い） | 具体策（あなたの状況に合わせた要点） | 落とし穴 / 注意 | 根拠 |
| --- | --- | --- | --- | --- | --- |
| 1 | **“未来を見てない”評価に修正** | 見かけの精度ではなく **再現性ある精度**になる | **ローリング（walk-forward）検証**に変更（例：最後の14点だけでなく、複数の検証窓で平均）。ブログでも「最後のウィンドウMAE」など窓評価が前提。 | ここを飛ばすと改善が全部“錯覚”になりがち | [Google Research](https://research.google/blog/a-decoder-only-foundation-model-for-time-series-forecasting/) |
| 2 | **外生変数（動的covariates）は“未来に存在する値だけ”に限定** | XReg が本当に役立つ条件を満たす | いま `futr_lag_1 / futr_lag_7 / futr_roll_mean_7` を **ターゲット `y` から作って**います（つまり未来14日の特徴量に **未来のyが混入**し得る）。
timesfm\_trainer

動的covariatesは「観測区間+予測区間をカバー」かつ「未来で入手可能」が前提。 | ここが一番の罠：リークすると MAE は下がるけど本番で死ぬ | [PyPI](https://pypi.org/project/timesfm/) |
| 3 | **TimesFM 2.5 推奨フラグを追加** | ゼロショット（事前学習済み）性能を素直に引き出す | `ForecastConfig` に `normalize_inputs=True`, `force_flip_invariance=True`, `infer_is_positive=True`, `fix_quantile_crossing=True` を入れる（README/モデルカードの例）。あなたは `use_continuous_quantile_head=True` は既にON。

timesfm\_trainer

 | `infer_is_positive` は **負値があり得る系列**だと悪化し得る（ロト番号ならOK） | [GitHub+1](https://github.com/google-research/timesfm) |
| 4 | **max\_context を伸ばす（512/1024→もっと）** | 長周期（ゆっくりした揺らぎ）を拾える可能性 | TimesFM 2.5 は **最大16kコンテキスト**対応。いまは 512/1024 でグリッド。

timesfm\_trainer

可能なら 2048/4096/8192 を追加（ただし計算資源と相談）。 | “ロトのように信号が薄い”場合、伸ばしても伸びない（むしろ過学習っぽい挙動） | [GitHub](https://github.com/google-research/timesfm) |
| 5 | **`timesfm + xreg` の broadcast エラーを根治** | 使える探索空間が増え、条件次第で精度上振れ | いま `timesfm + xreg` だけが `(2019,)` vs `(480/992,)` で落ちる。ログの 480/992 は `max_context - input_patch_len` と整合し、実装側で学習長を短くする分岐が報告されている。[GitHub](https://github.com/google-research/timesfm/issues/275) ⇒ 対応方針：**入力系列と covariates を “モデルが実際に使う窓”（末尾 `max_context + horizon`）に合わせて切る**。 | 切らないと内部で入力だけトリムされ、covariates が全長のまま残って形状崩壊しやすい | [GitHub](https://github.com/google-research/timesfm/issues/275)

timesfm\_trainer

 |
| 6 | **XReg の正則化（ridge）とモードの意味を疑う** | 無駄な探索を減らし、安定して改善 | `xreg_mode` は docstring と実装が逆という指摘がある（=意味を鵜呑みにしない）。[GitHub](https://github.com/google-research/timesfm/issues/275) ⇒ モード名ではなく **実測（検証窓MAE）で選ぶ**／`ridge` は対数グリッド（例：1e-4〜1e2）に拡張。 | “説明通りに動くはず”という思い込みが精度を殺す（地味に多い） | [GitHub](https://github.com/google-research/timesfm/issues/275) |
| 7 | **確率（quantile）を評価に使う** | MAEだけでは見えない **不確実性**を扱える（意思決定が強くなる） | 2.5 は **連続分位（continuous quantile）ヘッド**対応。[GitHub+1](https://github.com/google-research/timesfm) 点予測だけでなく P50/P90 を保存し、評価を pinball loss 等に拡張。 | 目的が“当てる”より“リスク管理”寄りのときに真価 | [GitHub+1](https://github.com/google-research/timesfm) |
| 8 | **（ドメイン注意）ロトを“回帰のMAE”で追わない** | 指標と現実の整合が取れる | ロト番号は離散・順序制約（重複なし等）が強いので、N1..N6 を独立回帰して MAE 最小化は意味が薄いことが多い。やるなら **集合一致率**や **Top-k 的指標**など“当たりの定義”を指標に寄せる。 | そもそも宝くじは設計上ランダムなので、上限はかなり低い（改善しても再現しにくい） | （一般論。TimesFM自体の前提は出典参照）[Google Research](https://research.google/blog/a-decoder-only-foundation-model-for-time-series-forecasting/) |
| 9 | **微調整（finetuning）を検討** | “あなたの系列の癖”に寄せられる可能性 | 公式に **finetuning notebook 例**が案内されている（特に旧系）。適用できるなら、短い学習で上積みの余地。 | 2.5 の周辺APIは更新中で、環境差分が出やすい | [PyPI](https://pypi.org/project/timesfm/) |

* * *

#### いまのログ/コードから見える「最優先の改善ポイント」2つ

*   **(A) リーク対策**：`futr_*` をターゲット `y` から作り、さらに `fillna(0)` しているため、**未来14日の covariates が“未来の y を含む”構造**になり得ます。
    timesfm\_trainer
    → ここを直さない限り、精度改善は科学的に評価できません。
*   **(B) `timesfm + xreg` の形状整合**：`max_context=512/1024` に対して 480/992 が出ているのは、`input_patch_len` 分短く扱う分岐と整合します。[GitHub](https://github.com/google-research/timesfm/issues/275) → **入力とcovariatesを末尾窓に揃える**のが第一候補です。

この2点を押さえるだけで、「精度が上がったのか」「評価が壊れてただけか」がハッキリ分離できます。世界は残酷だけど、公平。



---
Powered by [ChatGPT Exporter](https://www.chatgptexporter.com)