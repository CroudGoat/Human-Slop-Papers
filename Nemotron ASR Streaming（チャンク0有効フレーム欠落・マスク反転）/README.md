# Nemotron ASR Streaming（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**チャンク0で1層目の有効フレーム数計上が1枚少なく出力が最大約40%ずれ、eager経路ではマスク反転で全NaNになる。**

[関連 PR #48817](https://github.com/huggingface/transformers/pull/48817) · [関連 PR #49721](https://github.com/huggingface/transformers/pull/49721) · [一覧](../README.md)

Transformers 5.24.1 の `models/nemotron_asr_streaming/modeling_nemotron_asr_streaming.py` には2件の欠陥がある。

1. **チャンク0フレーム数過小計上（296〜303行、調査時点未報告）**: `output_length(streaming=True)` が `left_pad = k - s` を使うが、チャンク0は実際には `left_pad_init = k - 1` のゼロを前置する。`T=49, k=3, s=2` では1層目の実フレーム25に対し24と報告し（チャンク1は24/24で一致）、`_mask_subsampled_frames` が1層目の有効末尾フレームをゼロ化するため、パッチ適用版とのサブサンプラ出力差が `max|diff| = 1.429e-01`（`T=49`、相対 `38.4%`）〜 `1.530e-01`（`T=161`、相対 `40.1%`）に達する。
2. **eagerマスク反転（615行、既報）**: 0/`-inf` の float マスクに `logical_not()` を適用し、マスク率 `1.000` となって出力が全フレーム NaN になる（SDPA の bool マスクは影響なし）。

![Verification plot](verification.svg)

## 検証資料

[repro_chunk0.py](repro_chunk0.py) · [chunk0.txt](chunk0.txt) · [repro_mask_inv.py](repro_mask_inv.py) · [mask_inv.txt](mask_inv.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
