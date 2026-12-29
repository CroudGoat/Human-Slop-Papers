# Liger-Kernel FusedLinearCrossEntropy（凍結入力での勾配消失）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`grad_weight` / `grad_bias` が `weight.requires_grad` ではなく `_input.requires_grad` でゲートされ、凍結特徴上のヘッド学習で勾配が `None` になる。**

[参照実装](https://github.com/linkedin/Liger-Kernel/blob/b8acbbef029e0ee1de00a2b04c4c858d924387cf/src/liger_kernel/ops/fused_linear_cross_entropy.py#L89-L124) · [既報 #1644](https://github.com/linkedin/Liger-Kernel/issues/1644) · [一覧](../README.md)

`linkedin/Liger-Kernel`（commit `b8acbbef`）の `ops/fused_linear_cross_entropy.py:89-90, 114-124` は、`input_requires_grad` が `False` のとき `weight.requires_grad=True` でも `grad_weight = None`、`grad_bias = None` を無警告で返す。

`repro.py`（勾配ゲートの純Pythonミラー、2入力・3クラス・2トークン）の出力：

- 凍結入力（`input.requires_grad=False`、`weight.requires_grad=True`）: 損失 `1.28190435`、**`grad_weight=None`**、`grad_bias=None`
- 通常入力（対照）: 同じ損失で、参照の `grad_weight`（最大絶対値 `0.79018209`）・`grad_bias` と一致
- 通常入力・凍結ヘッド: `grad_weight=None`、`grad_bias` は計算される

この再現は Triton カーネル自体を実行しない。

既報 issue `#1644`（open）。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
