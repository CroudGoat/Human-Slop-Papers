# Gemma 4 Unified（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`forward()` が汎用マスク生成関数を呼ぶため、`full_attention` 層の画像ブロックで未来トークン参照が起き `generate()` とマスク・ロジットが乖離する。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/models/gemma4_unified/modeling_gemma4_unified.py#L1181) · [一覧](../README.md)

Transformers 5.24.1 の `models/gemma4_unified/modeling_gemma4_unified.py:1181` は `block_sequence_ids` を汎用ヘルパー `create_masks_for_generate` に渡している。兄弟の `gemma3` / `gemma4` は専用の `create_masks_for_vision_model` を呼ぶが、`gemma4_unified` だけが汎用ヘルパーを使うため、`full_attention` 層で画像ブロック内が双方向化する（画像ブロックが `sliding_window` より大きい条件では `sliding_attention` 側でも窓外参照になりうる）。

最小構成（`use_bidirectional_attention="vision"`、`sliding_window=4`、`S=8`）では、`full_attention` の 6/64 エントリ（`query=1 → key=2` の未来方向を含む）が `generate` 側マスクより広く許可され、ロジット最大差は `1.211e-02`（スケール `2.938e-01`）となる（この `S=8` 構成では `sliding_attention` の差分は 0/64）。調査時点で値乖離の該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
