# Gemma 4 Unified（Transformers 5.24.1）

**`forward()` が汎用マスク生成関数を呼ぶため、画像ブロックで未来トークン参照と窓逸脱が起きる。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/models/gemma4_unified/modeling_gemma4_unified.py#L1181) · [一覧](../README.md)

Transformers 5.24.1 の `models/gemma4_unified/modeling_gemma4_unified.py:1181` は `block_sequence_ids` を汎用ヘルパー `create_masks_for_generate` に渡している。兄弟の `gemma3` / `gemma4` は専用の `create_masks_for_vision_model` を呼ぶが、`gemma4_unified` だけが汎用ヘルパーを使うため、full-attention層で画像ブロック内が双方向化し、sliding-attention層で窓外を参照しうる。

最小構成（`use_bidirectional_attention="vision"`、`sliding_window=4`）では、`S=8` で full_attention の 6/64 エントリ（`query=1 → key=2` の未来方向を含む）が `generate` 側マスクより広く許可される。調査時点で値乖離の該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
