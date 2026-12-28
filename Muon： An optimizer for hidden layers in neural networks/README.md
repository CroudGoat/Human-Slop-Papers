# Muon

**docstringの「出力特異値は Uniform(0.5, 1.5)」という主張が、自身の5ステップ反復で成り立たない。**

[対象コード](https://github.com/KellerJordan/Muon/blob/f98f1cacc0263b04290753e32be8d498c1efc806/muon.py) · [一覧](../README.md)

`KellerJordan/Muon`（commit `f98f1cac`）の `zeropower_via_newtonschulz5` は係数 `(a, b, c) = (3.4445, -4.7750, 2.0315)` の5次多項式反復について、docstring で `S'_{ii} ~ Uniform(0.5, 1.5)` と記述している。

スカラー特異値写像 `λ -> λ(a + bλ + cλ^2)^2` を `λ=1.0` から追うと、1ステップ目で `0.4914` と下限 `0.5` を割り、その後も `1.2401, 0.5194, 1.1880, 0.4850, 1.2516...` と振動する。正の不動点は `0.75347` と `1.59701` で、後者は上限 `1.5` の外側にある。

実反復（BF16キャスト・Frobenius正規化込み）では、1024×1024 ランダム行列で出力特異値が約 `[0.002, 1.20]` に広がり、微小特異値方向は直交化されず通過しやすい。性能低下の有無は本記録では扱わず、docstring記述の不成立のみを示す。調査時点で該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
