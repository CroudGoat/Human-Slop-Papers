# Flow Straight and Fast: Learning to Generate and Transfer Data with Rectified Flow

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Theorem 3.4 証明中の式 `diff` は左辺の2乗が脱落しており、`E‖X_1 - X_0‖ - E‖Z_1 - Z_0‖ = S(Z) + V((X_0, X_1))` は成り立たない。**

[原論文](https://arxiv.org/abs/2209.03003) · [一覧](../README.md)

Liu ら (`arXiv:2209.03003v1`) の §3 Theorem 3.4 証明内の式 `diff` には `E‖X_1 - X_0‖ - E‖Z_1 - Z_0‖ = S(Z) + V((X_0, X_1))` と印刷されているが、右辺の `S(Z)` と `V((X_0, X_1))` はいずれも2乗ノルム積分で定義されており、スケール変換に対して左辺は1次、右辺は2次にスケールするため一般には成立しない。

1. **1次元独立標準正規分布 `X_0, X_1 ~ N(0, 1)` の反例:**
   `W_t = 2t^2 - 2t + 1` とすると Rectified Flow の速度場は `v(x, t) = (2t - 1) x / W_t`、厳密解は `Z(t) = Z_0 √W_t` となるため `Z_1 = Z_0`（よって `E‖Z_1 - Z_0‖ = E‖Z_1 - Z_0‖^2 = 0`）。一方 `S(Z) = 2 - π/2 = 0.429204`、`V((X_0, X_1)) = π/2 = 1.570796` より右辺は `S + V = 2.000000` であるのに対し、印刷された左辺は `E|X_1 - X_0| = 2/√π = 1.128379 ≠ 2.000000`（比 `1/√π = 0.564190`）となる。
2. **離散 Rademacher 結合の厳密有理反例:**
   一様 `X_0, X_1 ∈ {-1, 1}`, `Z_1 = Z_0` でも非2乗左辺は `1`、2乗左辺は `2` となり一致しない。
3. **対照条件（2乗付き恒等式）:**
   同じ流れ（RK4 検証 `PASS < 1e-12`、数値積分 `n=100000`）で左辺に2乗を補った `E‖X_1 - X_0‖^2 - E‖Z_1 - Z_0‖^2 = 2.000000` は `S + V = 2.000000` と `< 1e-12` で一致する。

![verification](verification.svg)

## 判定（Verdict）

- **判定:** `counterexample-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** Theorem 3.4 証明の式 `diff` として `E‖X_1 - X_0‖ - E‖Z_1 - Z_0‖ = S(Z) + V((X_0, X_1))` が成立する。
- **修正版の正の命題:** 正しい恒等式は左辺に2乗を含む `E‖X_1 - X_0‖^2 - E‖Z_1 - Z_0‖^2 = S(Z) + V((X_0, X_1))` であり、任意の直交分解・周辺分布一致条件の下で厳密に成立する。

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [output.txt](output.txt)
- **形式検証（Lean 4）:** [RectifiedFlowIdentity.lean](../formal/lean/RectifiedFlowIdentity.lean)
