# Understanding R1-Zero-Like Training: A Critical Perspective (Dr. GRPO)

**グループ平均ベースラインは自分自身の報酬 `R_i` を含むため、Appendix A Eq.(6) の方策勾配推定量の期待値は `∇J` ではなく `(1 − 1/G)·∇J` になる。**

[原論文](https://arxiv.org/abs/2503.20783) (arXiv:2503.20783v2, Appendix A Eq.(6)) · [一覧](../README.md)

Dr. GRPO は GRPO の `std` 正規化と `1/|o_i|` を外し、Eq.(6) でベースラインをグループ平均 `mean({R(q,o_1),...,R(q,o_G)})` とした上で、

`∇J = E[(1/G) Σ_i Σ_t ∇log π(o_{i,t}) Ã_{i,t}],  Ã_{i,t} = R(q,o_i) − mean({R_1..R_G})`

を**不偏**な方策勾配の等式として表示する。しかしグループ平均は `R_i` 自身を含むため、score `∇log π(o_i)` が自分のベースライン項と相関する。単一トークン応答のモデル（語彙 `{a,b}`、`π(a)=p`、`R(a)=1`、`R(b)=0`、score は `1/p` と `−1/(1−p)`、真の勾配 `∇J = dE[R]/dp = 1` は任意の `G` で一定）で全 2^G 個の結果を有理数厳密に列挙すると、

`E[Eq.(6) 推定量] = (1 − 1/G)·∇J`

となる。`G=2` で `1/2`、`G=3` で `2/3`、`G=4` で `3/4`、`G=8` で `7/8`（いずれも `∇J=1` に対して）。表示された Eq.(6) の等式はちょうど係数 `(1−1/G)` だけずれている。実際、この推定量は点ごとに RLOO 推定量（自分を除く `G−1` 個の平均をベースラインに使う）の定数倍 `((G−1)/G)` に一致し、RLOO 自体は厳密に不偏（`E = 1`）。つまり不偏性は、`R_i` を自分のベースラインから取り除いて初めて成立する。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/DrGRPOBias.lean) — 任意の `G` と `p ∈ (0,1)` について `E[Eq.(6) 推定量] = (G−1)/G`、RLOO は `E = 1`、そして `G=2` での反例 `1/2 ≠ 1` を検証。
