# Layer Normalization

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**出力和はゼロでも、BF16の逆伝播で勾配が残る。**

[実装の境界条件の参照元](https://arxiv.org/abs/1607.06450) · [一覧](../README.md)

スケール1、バイアス0で全成分を足すと、中心化によって任意の入力で和はゼロになる。したがってその入力勾配もゼロになるはずだ。

幅128で 1 + 1/128 と 1 を交互に並べた。CPUで直接BF16を使うと、保存された平均は真値1.00390625から1に丸まり、逆標準偏差は199。先頭の勾配は−240、隣は0になった。中心化した値の平均が丸めでゼロからずれると、逆伝播の補正項が残る。先頭の予測値 −2 × (1/256)² × 199³ は約−240.5になる。

全入力から1を引く対照では勾配が消えた。FP32で正規化する場合、w=128・4096ではゼロ、w=768ではL2ノルム0.000423（BF16の4,703.0に対し約1,100万分の1）。幅128・768・4096の記録を添付した。原論文の恒等式と、丸めのあるカーネルを区別する。

## 検証資料

[layer.py](layer.py) · [layer.jsonl](layer.jsonl) · [shift.py](shift.py) · [shift.log](shift.log)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

## 検証画像・データ整合性

![Verification plot](verification.svg)

- **数値検証:** Direct CPU BF16 LayerNorm on alternating [1+1/128, 1] leaves residual input-grad L2 norms of 1,920 (w=128), 4,703 (w=768), and 10,861.2 (w=4096) despite zero output sum.
- **対照条件:** FP32/upcast/mixed modes give norm=0.0 at w=128/4096 and 0.0004229 (<=0.00043) at w=768; FP64 gives 7.88e-13 at w=768. Shifting inputs by -1 (shift.log) eliminates residual gradients.
- **データ整合性:** layer.jsonl records 15 distinct (width, mode) runs (torch 2.15.0+cu132). Analytic gradient element prediction -2*(1/256)^2*199^3 ~= -240.5 matches observed grad[0]=-240.0.
- **再生成:** `python3 scripts/generate_visuals.py`

## 形式検証・判定（Verdict）

- **判定:** `numeric-boundary-proven`
- **誤り／不一致の命題:** Zero-sum LayerNorm output guarantees zero input gradient even with rounded saved mean.
- **修正版の正の定理:** Zero mean rounding error yields exactly zero residual backward gradient.
- **検証コード:** [Lean 4](../formal/lean/LayerNormRounding.lean) · [Z3](../formal/z3/verify_all.py)
