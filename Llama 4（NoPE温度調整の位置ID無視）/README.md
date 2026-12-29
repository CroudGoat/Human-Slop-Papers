# Llama 4（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**NoPEの `attn_temperature_tuning` が `position_ids` を無視し、左パディング時にスケールがずれる。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/models/llama4/modeling_llama4.py#L360-L367) · [一覧](../README.md)

Transformers 5.24.1 の `models/llama4/modeling_llama4.py:360-367` は `positions = arange(q_len) + cache_len` を使って注意温度スケールを計算し、行ごとの `position_ids` や左パディングを反映しない。`floor_scale=8192` 境界をまたぐ位置で、単独入力と左パディング入りバッチで異なるスケールが掛かる。

最小構成（CPU FP32）で左パディング行と単独入力を比較すると：

- `attn_temperature_tuning=True`: 最大差 **`2.656020e-04`**
- `attn_temperature_tuning=False`（対照）: `5.960464e-08`

調査時点で該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
