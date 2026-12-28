# Nemotron ASR Streaming（Transformers 5.24.1）

**チャンク0の有効フレーム1枚が無警告でゼロ化され、eager経路ではマスク反転で全NaNになる。**

[関連 PR #48817](https://github.com/huggingface/transformers/pull/48817) · [関連 PR #49721](https://github.com/huggingface/transformers/pull/49721) · [一覧](../README.md)

Transformers 5.24.1 の `models/nemotron_asr_streaming/modeling_nemotron_asr_streaming.py` には2件の欠陥がある。

1. **チャンク0フレーム欠落（296〜303行、調査時点未報告）**: `output_length(streaming=True)` が `left_pad = k - s` を使うが、チャンク0は実際には `left_pad_init = k - 1` のゼロを前置する。`T=49, k=3, s=2` では実フレーム25に対し24と報告し、`_mask_subsampled_frames` が完全有効な末尾フレームをゼロ化する（チャンク1は24/24で一致）。
2. **eagerマスク反転（615行、既報）**: 0/`-inf` の float マスクに `logical_not()` を適用し、マスク率 `1.000` となって出力が全フレーム NaN になる（SDPA の bool マスクは影響なし）。

![Verification plot](verification.svg)

## 検証資料

[repro_chunk0.py](repro_chunk0.py) · [chunk0.txt](chunk0.txt) · [repro_mask_inv.py](repro_mask_inv.py) · [mask_inv.txt](mask_inv.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
