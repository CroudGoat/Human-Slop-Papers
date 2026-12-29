# Distributed Representations of Words and Phrases and their Compositionality（サブサンプリング確率の負値）

**word2vecのサブサンプリング式 Eq.(5) は、閾値未満の全語彙に対して負の「確率」を返す。**

[原論文](https://arxiv.org/abs/1310.4546) · [一覧](../README.md)

Sec.2.3 Eq.(5)は語 `w_i` を破棄する確率を

`P(w_i) = 1 − √(t / f(w_i))`　（`t ≈ 10⁻⁵`、`f` はコーパス中の相対頻度）

と定義する。しかし `f(w_i) < t` となる全ての語で `√(t/f) > 1` となり、**P は負になる**。`t=10⁻⁵` での実測値：

| f/t | 0.01 | 0.1 | 0.25 | 0.5 | 1 | 4 | 100 |
|---|---|---|---|---|---|---|---|
| P | −9 | −2.162 | −1 | −0.414 | 0 | 0.5 | 0.9 |

二分法により P=0 の根は `f* = t` に一致する。Zipf語彙では `f < t` の語が**タイプ数の82〜92%**（V=50k, 1Bトークンで82.45%）を占めるため、これは限界的な境界ケースではない。さらに f < t では保持割合 `1−P` が1を超え、実効頻度 `f·(1−P) = √(t·f)` は `f` より大きくなる（`f ≤ t ⟺ √(tf) ≥ f`）——「頻度順位を保ちながら高頻度語を間引く」という記述と正反対に、**希少語を増幅する**。

対照的に `f ≥ t` では P は正しい `[0,1)` の確率となる（`f=4t → 0.5`、`f=100t → 0.9`）。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/Word2VecSubsample.lean)
