# SciPy quadratic_assignment（整数行列での桁溢れによる誤割当）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**目的関数 `A * B[perm][:, perm]` を整数型のまま積算して桁溢れし、3×3 `uint8` で最適値 `5000` に対し誤割当・誤コスト `1216` を返す（7×7ランダム200問中200問で劣化）。**

[実装の参照元](https://github.com/scipy/scipy/blob/v1.18.1/scipy/optimize/_qap.py#L195) · [一覧](../README.md)

SciPy 1.18.1 の `scipy/optimize/_qap.py:195-200` は、`A * B[perm][:, perm]` の要素積を入力整数型のまま計算して桁溢れするため、警告なしで誤ったコストと誤った割当を返す。

- **3×3 `uint8` (`maximize=True`, `2opt`)**: 報告コスト `1216`（真のコスト `4800.0`）の誤割当 `[1, 2, 0]` を返す一方、同一行列の `float64` 入力では全探索最適解 `[1, 0, 2]`（`5000.0`）を正確に返す。
- **7×7 ランダム `uint8` 200問**: **200/200問すべて**で `uint8` 入力の割当が `float64` 入力より真のコストで劣化した。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
