# LiveCodeBench

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`if i in g: pass` の部分文字列判定で正答が脱落し、分母縮小で pass@1 が水増しされる。**

[既報 #158](https://github.com/LiveCodeBench/LiveCodeBench/issues/158) · [既報 #187](https://github.com/LiveCodeBench/LiveCodeBench/issues/187) · [一覧](../README.md)

`LiveCodeBench/LiveCodeBench`（commit `28fef95e`）の2件を確認。

1. **入力エコー除外（#158 open）**: `compute_code_execution_metrics.py:12` は標準入力 `i` が予測出力 `g` の部分文字列であるとき（例: `"5" in "25"`）に予測を採点せずスキップし、残件数 `n` を分母にする。単独正答 `["25"]` が `0.000` になり、2件中1件正答 `["30", "25"]` が `0.500` ではなく **`1.000`** になる。
2. **pass@k 未ガード（#187 open）**: `k > n` でも `estimator` が `1.0` を返すため、`n=10, c=0, k=25` が `1.000`、`totals=[10,10,3,10], corrects=[0,0,0,0], k=5` の平均が `0.250` になる。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
