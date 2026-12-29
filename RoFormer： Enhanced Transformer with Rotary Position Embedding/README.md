# RoFormer: Enhanced Transformer with Rotary Position Embedding

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**保存重みが一致しても再読込で回転周波数が変わる。**

[実装の境界条件の参照元](https://arxiv.org/abs/2104.09864) · [一覧](../README.md)

小型Llamaを直接BF16化した経路と、保存してBF16指定で読み直した経路を比較。state_dictの全要素は同じでも、保存対象外のinv_freqが前者でBF16、後者でFP32となった。64成分中63成分に差があった。

3シード、長さ32と1024の連続位置で比較。元の周波数を戻すと出力が完全一致した。比較対象はTransformersのLlama実装で、RoFormerの実験結果は再評価していない。[既報 #49288](https://github.com/huggingface/transformers/issues/49288)

## 検証資料

[rope.py](rope.py) · [rope.log](rope.log)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

## 検証画像・データ整合性

![Verification plot](verification.svg)

- **数値検証:** Direct BF16 cast vs save_pretrained/from_pretrained leaves 63/64 inv_freq components different; max output gap reaches 0.00781 (pos 31) and 0.01172-0.01367 (pos 1023) across 3 seeds.
- **対照条件:** Restoring original inv_freq yields exact match (restored True, gap=0.0) on all 3 seeds and both sequence lengths.
- **データ整合性:** rope.log records 3 seeds (0, 1, 2) with identical saved state_dict weights and pos-1023 gaps 0.01171875 (seed 0), 0.013671875 (seed 1), and 0.01171875 (seed 2).
- **再生成:** `python3 scripts/generate_visuals.py`

## 形式検証・判定（Verdict）

- **判定:** `impl-mismatch-proven`
- **誤り／不一致の命題:** save_pretrained/from_pretrained preserves non-persistent inv_freq dtype across BF16 reload.
- **修正版の正の定理:** Restoring the original inv_freq dtype eliminates reload discrepancy.
- **検証コード:** [Lean 4](../formal/lean/RoFormerReload.lean)
