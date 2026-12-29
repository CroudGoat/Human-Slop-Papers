# Mixtral of Experts

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**ルーターと補助損失が異なる専門家を選ぶ。**

[実装の境界条件の参照元](https://arxiv.org/abs/2401.04088) · [一覧](../README.md)

[Mixtral](https://github.com/huggingface/transformers/blob/aeedfcfe01a2e3a893812e151563f03eac7d31de/src/transformers/models/mixtral/modeling_mixtral.py#L522)と[Qwen2-MoE](https://github.com/huggingface/transformers/blob/aeedfcfe01a2e3a893812e151563f03eac7d31de/src/transformers/models/qwen2_moe/modeling_qwen2_moe.py#L561)で合成ロジットを使った。補助損失側でBF16のsoftmaxから上位候補を再計算すると、僅差の候補が同値に丸まる。Mixtralでは配送先が0と2、補助側では0と1になった。FP32の対照では一致。タイの解消順は環境に依存する。

## 勾配蓄積の別問題

Transformers 5.24.1のTrainerで同じ4行をまとめた場合と4分割した場合を比較した。補助項なしの勾配を差し引くと、蓄積時のゲート補助勾配のノルムは一括時の約4倍。Mixtral、Qwen2-MoE、Qwen3-MoE、OLMoEの小型モデル各3シード。教師トークン数を変えた対照も含む。[関連PR](https://github.com/huggingface/transformers/pull/49769)。補助項を使わない経路への指摘ではない。

上記2ソースを順にmixtral.txt、qwen.txtとして配置して native_sizes.py を実行。蓄積は check.py と check.py --unequal を実行。出力末尾から2列目がノルム比。

## 検証資料

[native_sizes.py](native_sizes.py) · [native.jsonl](native.jsonl) · [check.py](check.py) · [results.txt](results.txt) · [unequal.txt](unequal.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

## 検証画像・データ整合性

![Verification plot](verification.svg)

- **数値検証:** BF16 aux-loss top-k selects experts [0,1] vs actual dispatch [0,2] (Mixtral); Trainer 4-chunk accumulation inflates aux gradient norm ratio to 4.00x across 4 MoE architectures.
- **対照条件:** FP32 aux-loss control matches dispatch [0,2] == [0,2]; unequal-split control (unequal.txt) changes total loss (e.g. Mixtral seed 0: 3.4983 vs 3.4863) while the aux-gradient norm ratio stays ~4.00x.
- **データ整合性:** native.jsonl contains 8 rows (mixtral/qwen x mask x dtype, no seed column). results.txt and unequal.txt contain 12 rows each (4 architectures x 3 seeds) with distinct loss values.
- **再生成:** `python3 scripts/generate_visuals.py`

## 形式検証・判定（Verdict）

- **判定:** `impl-mismatch-proven`
- **誤り／不一致の命題:** Recomputing top-k on BF16-rounded scores always agrees with dispatched router indices.
- **修正版の正の定理:** Sharing the actual dispatch indices guarantees exact router/aux-loss agreement.
- **検証コード:** [Lean 4](../formal/lean/MixtralAuxTopK.lean)
