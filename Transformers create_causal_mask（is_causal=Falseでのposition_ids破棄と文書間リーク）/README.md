# Transformers create_causal_mask（is_causal=Falseでのposition_ids破棄と文書間リーク）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`is_causal=False` 分岐が `position_ids` 等を `**kwargs` へ無警告破棄し、パック系列で文書境界を越えた注意リークが発生する。**

[実装の参照元](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/masking_utils.py#L944) · [一覧](../README.md)

Transformers 5.24.1 の `masking_utils.py:944-952` は、`config.is_causal=False` で `create_causal_mask` が呼ばれた際に `create_bidirectional_mask`（1023行）へ委譲するが、受け手側に `position_ids`・`block_sequence_ids`・`layer_idx` の仮引数がなく `**kwargs` に無警告で破棄される。

- **パック系列 `position_ids=[0, 1, 2, 0, 1, 2, 3]`・`attention_mask=None`（文書1: 3トークン、文書2: 4トークン）**:
  - `is_causal=True`（対照）: ブロック対角の4Dマスクを生成し、文書間注意ペア **0** 件（境界を厳守）。
  - `is_causal=False`: `position_ids` が無視されて **`None`（全結合・無マスク）**を返し、文書間注意ペア **24** 件（$3\times 4 + 4\times 3$）すべてがリークする。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
