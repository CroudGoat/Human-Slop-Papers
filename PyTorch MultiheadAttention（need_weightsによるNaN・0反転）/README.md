# PyTorch MultiheadAttention

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`need_weights` フラグを切り替えるだけで、全マスク行の出力が `NaN` と `0.0` に反転する。**

[実装の参照元](https://docs.pytorch.org/docs/stable/generated/torch.nn.MultiheadAttention.html) · [一覧](../README.md)

CPU上の PyTorch 2.15.0（`nn.MultiheadAttention`、FP64）で、同一モジュール・同一入力・同一マスク（行2を全遮蔽）のまま `need_weights` のみを変えると、戻り値だけでなく出力テンソルの NaN 挙動が変わる。

- `need_weights=True`（slow経路）: 行2がすべて `NaN`（全 `-inf` の softmax）
- `need_weights=False`（SDPA経路）: 行2がすべて `0.0`（float `-inf` マスク時。bool マスクは `torch.no_grad()` で fast path に入り挙動が変わる場合がある）
- 非マスク行（0, 1, 3, 4, 5）は両者で一致する。

調査時点で docstring にこの `need_weights` 依存の NaN↔0 反転に関する記述は確認されなかった。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
