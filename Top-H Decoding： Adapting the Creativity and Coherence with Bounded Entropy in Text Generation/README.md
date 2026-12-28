# Top-H Decoding

**NeurIPS 2025論文・公式リポジトリ・HF Transformers が互いに異なる3種類のアルゴリズムを実装している。**

[原論文](https://arxiv.org/abs/2509.02510) · [公式実装](https://github.com/ErfanBaghaei/Top-H-Decoding/blob/8b94d62b238ed62793627f4a2556d90188560854/logit_processor.py) · [HF関連 #50228](https://github.com/huggingface/transformers/issues/50228) · [一覧](../README.md)

公式リポジトリ（commit `8b94d62b`、issue 0件）には次の乖離がある。

1. 先読み off-by-one: トークン `k` の採否判定に `k+1` のエントロピー項を使う。
2. 閾値違反トークンの保持: 論文Algorithm 1は停止トリガのトークンを除外するが、公式コードは残す。
3. エントロピー予算の不一致: `H(p_full)` ではなく上位100正規化後の値を使う。
4. 範囲外参照: `coef=1.0`（検証通過値）で `top_n_probs[100]` を読み、ランダム200試行中 **115/200（57.5%）** で `IndexError`。

代表的な反例（float64）:

- `p=(0.99, 0.009, 0.001), α=0.875`: 論文は `[0, 1]`（質量 `0.9990`）を保持、HF・公式は `[0]`（質量 `0.9900`）。
- 1000語一様分布、`α=0.873`: 論文は **415語（41.5%）**、HF・公式は **87語（8.7%）** と約 **4.8倍** 乖離。
- 100語一様分布、`α=0.99`: 論文は95語、公式は98語を保持し、末尾の `H(q_S)=6.6147 > τ=6.5774`。

HF側の不整合は #50228（PR #50471 closed・未マージ）。公式リポジトリ側の逸脱は調査時点で未報告。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
