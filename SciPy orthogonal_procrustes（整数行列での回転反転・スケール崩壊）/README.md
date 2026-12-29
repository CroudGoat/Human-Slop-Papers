# SciPy orthogonal_procrustes（整数行列での回転反転・スケール崩壊）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`B.T @ A` を整数型のまま乗算して桁溢れし、`int8` 同一行列 `M` の整列で単位行列 `+I` ではなく反転行列 `-I` と誤スケールを返す。**

[実装の参照元](https://github.com/scipy/scipy/blob/v1.18.1/scipy/linalg/_procrustes.py#L114) · [一覧](../README.md)

SciPy 1.18.1 の `scipy/linalg/_procrustes.py:114` は、直交プロクルステス問題の核となる積 `(B.T @ xp.conj(A)).T` を整数型のまま計算するため、入力が `int8` 等の整数行列だと警告なしで桁溢れする。

- **`int8` 行列 $M = [[20, 1], [1, 20]]$ の自己整列 `orthogonal_procrustes(M, M)`**: 本来は単位回転 $R = +I$・スケール `802.0` であるべきところ、**180度反転した $R = -I$・スケール `222.0`** をサイレントに返す。
- **対照（`float64` キャスト）**: 同一行列に対して正確に $R = +I$・スケール `802.0` を返す。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
