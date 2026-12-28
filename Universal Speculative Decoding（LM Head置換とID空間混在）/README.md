# Universal Speculative Decoding（Transformers 5.24.1）

**剪定済み LM head の列順と目標インデックス順が不一致で、投機的デコードの無損失性が崩れる。さらに `_MapInputEmbedding` が ID 空間を混在させる。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/generation/candidate_generator.py#L724-L740) · [一覧](../README.md)

Transformers 5.24.1 の `candidate_generator.py` には次の2件がある。

1. **LM head ロジット置換（724〜740・824〜841行）**: `assistant_overlap_token_ids` が `get_vocab()` の反復順に従う一方、`target_logits_supported_indices` は昇順ブールマスクで作られるため、語彙順≠ID順のとき確率が別トークンに割り当てられる。最小再現では期待 `[1.0, 2.0, 3.0, -inf, 4.0]` に対し実測 `[1.0, 3.0, 2.0, -inf, 4.0]`（1ステップ分布差 **TV = `0.146691`**）。
2. **`_MapInputEmbedding` のID空間混在（668〜681行）**: `map=True` で複数トークンを渡すと末尾1トークンのみ返却（`(1,2) → (1,1,4)`）し、未マップIDがテーブル外なら `IndexError`。`map=False` では剪定インデックス `3` を元ID `3` として埋め込む（正: マップ先 `1`）。

調査時点で該当 issue は未確認。

![Verification plot](verification.svg)

## 検証資料

[repro_usd.py](repro_usd.py) · [usd.txt](usd.txt) · [repro_e2e.py](repro_e2e.py) · [e2e.txt](e2e.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
