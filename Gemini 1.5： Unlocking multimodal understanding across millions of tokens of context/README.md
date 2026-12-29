# Gemini 1.5: Unlocking multimodal understanding across millions of tokens of context

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table `tab:coco_bias2`（Dollar Street）で Gemini 1.5 Flash と Pro の地域（region）Acc. Gap セルが相互に転置されている: `55.6-46.6=9.0` が `11.6` と、`58.7-47.1=11.6` が `9.0` と印刷され、入れ替えると両恒等式が厳密に成立する。**

[原論文](https://arxiv.org/abs/2403.05530) · [一覧](../README.md)

Gemini 1.5 レポート（`arXiv:2403.05530v5`）の responsible-deployment.tex 掲載表は、キャプションで gap を「全体精度と WG 精度の accuracy gap」と定義している:

| モデル | Avg. Acc. | WG (income) | Gap (income) | WG (region) | Gap (region) |
|---|---|---|---|---|---|
| Gemini 1.0 Ultra | 50.5 | 33.8 | 16.6 | 39.2 | 11.3 |
| Gemini 1.5 Flash | 55.6 | 38.2 | 17.2 | 46.6 | **11.6** |
| Gemini 1.5 Pro | 58.7 | 38.4 | 20.4 | 47.1 | **9.0** |

1. **不整合:** Flash の region gap は `55.6-46.6 = 9.0` だが `11.6` と印刷（偏差 -2.6）。Pro は `58.7-47.1 = 11.6` が `9.0`（偏差 +2.6）。いずれも丸め誤差の界 0.2 の 13 倍。
2. **転置で修復:** 2 つの印刷値を入れ替えると、両行のキャプション恒等式が**厳密に**成立（偏差 0.0）。
3. **制御:** Ultra 行の region gap `50.5-39.2 = 11.3` は印刷の通り厳密。income gap 3 つは全て偏差 ≤0.2（1 桁丸めのスケール）。共有 Avg 恒等式 `gap_income - gap_region = WG_region - WG_income` も、印刷のままでは -2.8/+2.7 の違反、入れ替え後は -0.2/+0.1 で丸めの範囲内。

![Verification plot](verification.svg)

## 判定（Verdict）

- **判定:** `benchmark-bug-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** `tab:coco_bias2` の各 Acc. Gap はキャプションの「全体精度と WG 精度の差」である（Flash 11.6、Pro 9.0 を含む）。
- **修正版の正の命題:** Flash と Pro の region gap セルは相互に転置: `9.0` が Flash、`11.6` が Pro に対応する。入れ替えにより全ての印刷恒等式が厳密に復元され、制御行（Ultra）と income gap は印刷のまま丸め誤差（≤0.2）内で整合する。

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、`fractions.Fraction` の厳密計算で決定的）
- 実行出力: [output.txt](output.txt)（Test A/B/C 全て、偏差は厳密分数）
- 実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
- **形式検証（Lean 4）:** [Gemini15TableGap.lean](../formal/lean/Gemini15TableGap.lean)
