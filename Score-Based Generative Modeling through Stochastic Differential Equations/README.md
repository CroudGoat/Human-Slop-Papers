# Score-Based Generative Modeling through Stochastic Differential Equations

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Appendix F「Ancestral sampling for SMLD models」は `s_θ(x_i, i)` が `+z / σ_i` を推定すると記述しているが、直前の自身の損失関数と真の事後平均が要求する符号は `-z / σ_i` である。**

[原論文](https://arxiv.org/abs/2011.13456) · [一覧](../README.md)

Song ら (`arXiv:2011.13456v2`, ICLR 2021 camera-ready) の Appendix F「Ancestral sampling for SMLD models」は、`μ_θ(x_i, i) = x_i + (σ_i^2 - σ_{i-1}^2) s_θ(x_i, i)` とパラメータ化し、「`s_θ(x_i, i)` は `z / σ_i` を推定する」と述べている。しかしその 2 行前の損失関数 `L = E[ 1/(2 τ_i^2) ‖ x_i - ((σ_i^2 - σ_{i-1}^2)/σ_i) z - μ_θ ‖^2 ]` を最小化する最適平均は `μ^* = x_i - ((σ_i^2 - σ_{i-1}^2)/σ_i) z` であり、デノイジングスコア `∇_{x_i} log p(x_i | x_0) = -z / σ_i` と逆符号である。

1. **1次元反例（`σ_{i-1}^2 = 1`, `σ_i^2 = 2`, `x_0 = 0`, `z = 1`, `x_i = √2 = 1.414214`）:**
   真の事後平均 `E[x_{i-1} | x_i, x_0]` および損失最小平均は `1/√2 = 0.707107` であるが、論文の主張符号 `+z / σ_i` を代入すると `μ_claimed = √2 + 1/√2 = 3/√2 = 2.121320` となる。これは元のデータ `x_0 = 0` から `x_i` よりもさらに遠ざかり（事後平均の `3` 倍の距離）、損失値も `2.000000 > 0` となる。
2. **対照条件（正しい符号 `s_θ = -z / σ_i`）:**
   デノイジングスコア `s_θ = -z / σ_i = -1/√2` を用いると `μ_correct = 1/√2 = 0.707107` となり、真の事後平均と `< 1e-12` で一致し、論文自身の損失も `0.000000` になる。
4. **有理数の反例（Lean で使用、`σ_{i-1} = 3`, `σ_i = 5`, `x_0 = 0`, `z = 1`, `x_i = 5`）:**
   事後平均は `9/5` だが、主張符号は `41/5` を与え `x_i = 5` を超えて遠ざかる（損失 `1024/25`）。正しい符号は `9/5`（損失 `0`）。

![verification](verification.svg)

## 判定（Verdict）

- **判定:** `counterexample-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** Appendix F「Ancestral sampling for SMLD models」のパラメータ化 `μ_θ = x_i + (σ_i^2 - σ_{i-1}^2) s_θ` において `s_θ(x_i, i)` は `+z / σ_i` を推定する。
- **修正版の正の命題:** 論文自身の損失関数とガウス事後平均を一致させるスコア推定量は `s_θ(x_i, i) = -z / σ_i`（`= ∇_{x_i} log p(x_i | x_0)`）である。

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [output.txt](output.txt)
- **形式検証（Lean 4）:** [ScoreSDESign.lean](../formal/lean/ScoreSDESign.lean)
