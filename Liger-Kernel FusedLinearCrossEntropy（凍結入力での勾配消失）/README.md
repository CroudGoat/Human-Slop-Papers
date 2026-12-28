# Liger-Kernel FusedLinearCrossEntropy（凍結入力での勾配消失）

**`grad_weight` / `grad_bias` が `weight.requires_grad` ではなく `_input.requires_grad` でゲートされ、凍結特徴上のヘッド学習で勾配が `None` になる。**

[参照実装](https://github.com/linkedin/Liger-Kernel/blob/b8acbbef029e0ee1de00a2b04c4c858d924387cf/src/liger_kernel/ops/fused_linear_cross_entropy.py#L89-L124) · [既報 #1644](https://github.com/linkedin/Liger-Kernel/issues/1644) · [一覧](../README.md)

`linkedin/Liger-Kernel`（commit `b8acbbef`）の `ops/fused_linear_cross_entropy.py:89-90, 114-124` は、`input_requires_grad` が `False` のとき `weight.requires_grad=True` でも `grad_weight = None`、`grad_bias = None` を無警告で返す。

`TRITON_INTERPRET=1` での実カーネル実行結果（`BT=8, H=4, V=7`）：

- 凍結入力（`requires_grad=False`）: 損失 `3.55316162`（参照 `3.55316138`）、**`weight.grad is None`**
- 通常入力（`requires_grad=True`）: 損失 `2.46544027`（参照と一致）、`weight.grad` 最大差 `2.980e-08`

既報 issue `#1644`（open）。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
