# Qwen2.5-Math Technical Report: Toward Mathematical Expert Model via Self-Improvement

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table `instruct_en_main_results`（EN）の Qwen2.5-Math-7B-Instruct CoT 行は Avg. = 62.9 と印刷されているが、7 ベンチマークの厳密平均は 443/7 = 63.2857（偏差 +0.3857、丸め誤差の界の 3.86 倍）。アブストラクトの TIR MATH 85.3 も表の 85.2 と不一致。**

[原論文](https://arxiv.org/abs/2409.12122) · [一覧](../README.md)

Qwen2.5-Math 技術レポート（`arXiv:2409.12122v1`）の EN 表 `instruct_en_main_results` は、GSM8K / MATH / MinervaMath / GaoKao2023En / OlympiadBench / CollegeMath / MMLU-STEM の 7 列と Avg. 列を持つ。

1. **不整合行:** Qwen2.5-Math-7B-Instruct（CoT）行 `(95.2, 83.6, 37.1, 66.8, 41.6, 46.8, 71.9)` の和は厳密に 443、平均は `443/7 = 63.285714…`。印刷値 `62.9` との偏差は `27/70 = +0.3857` で、1 桁丸め（セル ±0.05 → 平均 ±0.05、Avg. 自体の丸め ±0.05、計 ±0.10）では説明できない（3.86 倍）。
2. **制御:** 同表の他 40 行は全て ±0.10 内（うち 39 行は ±0.05 内）。最大偏差は 1.5B-Instruct CoT 行の +0.0714 のみ。7B 行の 7 列から 1 列除いた部分平均も 62.9 を再現しない（最も近い 62.70 でも 0.2 ズレ）。
3. **副次的:** アブストラクト（main.tex 99 行目）「MATH scores of 83.6 and 85.3」に対し、表の同行 TIR MATH は `85.2`（CoT 83.6 は一致）。

![Verification plot](verification.svg)

## 判定（Verdict）

- **判定:** `benchmark-bug-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** `instruct_en_main_results` の Avg. 列は全行で 7 列の平均に等しい（7B-Instruct CoT の 62.9 を含む）。
- **修正版の正の命題:** 7B-Instruct CoT の Avg. は 443/7 = 63.2857（丸めれば 63.3）。印刷値 62.9 は丸めの界を 3.86 倍超過し、他 40 行は全て界内。Lean 証明は和 443・偏差 27/70・隣接行（maj@8/rm@8/72B）と最悪対照行（1.5B, 1/14）の整合を機械検証する。

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、`fractions.Fraction` の厳密計算で決定的）
- 実行出力: [output.txt](output.txt)（全 41 行の厳密平均・偏差、±0.05 内 39 行、±0.10 内 40 行）
- 実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
- **形式検証（Lean 4）:** [Qwen25MathTableAvg.lean](../formal/lean/Qwen25MathTableAvg.lean)
