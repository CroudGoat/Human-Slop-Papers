# PEFT OFT・PSoft（Cayley–Neumann 展開の off-by-one）

**`range(3, num_neumann_terms - 1)` の off-by-one により、`t=5` が4次多項式になり直交性誤差が約437倍に悪化する。**

[OFT参照実装](https://github.com/huggingface/peft/blob/ffbece50fa9bb146853a28e92e5cc4cb9f4a31af/src/peft/tuners/oft/layer.py#L145-L158) · [PSoft参照実装](https://github.com/huggingface/peft/blob/ffbece50fa9bb146853a28e92e5cc4cb9f4a31af/src/peft/tuners/psoft/layer.py#L137-L155) · [一覧](../README.md)

`huggingface/peft`（commit `ffbece50`）の OFT（`oft/layer.py:154`）と PSoft（`psoft/layer.py:150`）は、どちらも `for _ in range(3, num_neumann_terms - 1):` で反復を回すため、1項欠落する。

- `t=3` と `t=4` は完全に同一の `I + 2Q + 2Q^2 + Q^3` を返す。
- `t=5` は正しい5項積 `I + 2Q + 2Q^2 + 2Q^3 + 2Q^4 + Q^5` ではなく、`I + 2Q + 2Q^2 + 2Q^3 + Q^4`（4項積）を返す。

実ライブラリ実行（`peft@ffbece50`, `H=8`, `skew std=0.1`, FP32）では直交性誤差 `max |R^T R - I|` がコード **`0.023721`** に対し正しい5項積 **`5.424e-05`**（exact solve `2.384e-07`）。`t=5` で消えるはずの `O(||Q||^4)` 項が残るためである。調査時点で該当 issue は未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例・`t=3 == t=4` 確認込み） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/PEFTCayleyOffByOne.lean)
