# Batch Normalization: Accelerating Deep Network Training by Reducing Internal Covariate Shift

**Algorithm 1 が分母に `ε > 0` を加えるため、§3.1 の `γ = √Var[x], β = E[x]` では恒等写像を復元できない。**

[原論文](https://arxiv.org/abs/1502.03167) · [一覧](../README.md)

Ioffe & Szegedy (`arXiv:1502.03167v3`) の §3.1 は、学習可能パラメータを `γ^(k) = √Var[x^(k)]`、`β^(k) = E[x^(k)]` と設定すれば元の活性化を復元できる（恒等変換を表現できる）と述べている。しかし実際の Algorithm 1（3-4行目）は安定化定数 `ε > 0`（通常 `10^{-5}`）を含む `x̂_i = (x_i - μ_B) / √(σ_B^2 + ε)` を計算する。

1. **微小分散バッチ（Case A, `x = [-1.5e-4, -0.5e-4, 0.5e-4, 1.5e-4]`, `Var = 1.25×10^{-8}`, `ε = 10^{-5}`）:**
   論文通りの `γ = √Var = 1.118034×10^{-4}`, `β = 0` を代入すると、出力は `y_i = μ + √(Var/(Var+ε)) (x_i - μ) = 0.035333 x_i` となり、信号の `96.4667%` が減衰する（`max |y - x| = 1.447000×10^{-4}`）。正規化後の分散 `(1/m)∑ x̂_i^2` も `1` ではなく有理数値 `1/801 = 1.248439×10^{-3}` に留まる。
2. **分散スイープ:**
   `Var ≤ ε` の領域ではゲイン `√(Var/(Var+ε))` が `1/√2 = 0.707107` 以下となり、`Var = 10^{-10}` では `99.68%` が失われる。
3. **対照条件（正しい恒等パラメータ・高分散極限）:**
   同じ Case A で `γ = √(Var[x] + ε) = 3.164253×10^{-3}` を用いると誤差 `< 1e-12` で完全な恒等写像 `y = x` が復元される。また `Var = 1.25 ≫ ε`（Case C）ではゲイン `0.999996` となり近似的に恒等写像へ近づく。

![verification](verification.svg)

## 判定（Verdict）

- **判定:** `counterexample-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** Algorithm 1（`ε > 0`）の下で `γ = √Var[x]`, `β = E[x]` と置けば元の活性化 `y = x` を復元できる。
- **修正版の正の命題:** `Var > 0` かつ `ε > 0` では `γ = √Var[x]` は必ず非定数バッチを減衰させ、厳密な恒等変換の復元には `γ = √(Var[x] + ε)`, `β = E[x]` が必要十分である。

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [output.txt](output.txt)
- **形式検証（Lean 4）:** [BatchNormIdentity.lean](../formal/lean/BatchNormIdentity.lean)
