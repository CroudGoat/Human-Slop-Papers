# Bamba（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**キャッシュありの既定 `position_ids` が `+ past_seen_tokens` を欠き、毎ステップ RoPE 位置が 0 に戻る。**

[既報 #52145](https://github.com/huggingface/transformers/issues/52145) · [一覧](../README.md)

Transformers 5.24.1 の `models/bamba/modeling_bamba.py:973-974` は `position_ids = torch.arange(hidden_states.shape[1])` のみを生成し、`past_seen_tokens` を加算しない。最小構成（CPU FP32、`L=8`）で全列一括と1トークン逐次を比較すると：

- `attn_layer_indices=[0]`: 既定 **`4.322e-04`** / 明示 `position_ids` **`1.416e-07`**
- `attn_layer_indices=[1]`: 既定 **`5.838e-04`** / 明示 `position_ids` **`1.043e-07`**
- `attn_layer_indices=[0, 2]`: 既定 **`1.817e-03`** / 明示 `position_ids` **`8.941e-08`**

既報 issue #52145（closed）。`generate()` は事前計算した `position_ids` を渡すため回避される。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
