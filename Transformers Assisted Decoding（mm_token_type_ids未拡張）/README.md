# Transformers Assisted Decoding（`mm_token_type_ids` 未拡張）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`_prepare_token_type_ids()` が `mm_token_type_ids` と `moe_mm_token_type_ids` を拡張せず、マルチモーダル assisted decoding で形状不一致が起きる。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/generation/candidate_generator.py#L1744) · [一覧](../README.md)

Transformers 5.24.1 の `generation/candidate_generator.py:1744` はコメントで `mm_token_type_ids` に言及しているが、実装は `"token_type_ids"` のみ更新する。最小検証（`MMGPT2`）では通常生成は成功する一方、assisted decoding は `input_ids (1, 5)` に対し `mm_token_type_ids (1, 4)` が渡され形状アサーションで失敗する。ヘルパー直接呼び出しでも長さ 7 への拡張に対し `mm` / `moe_mm` とも `(1, 4)` のまま残る。調査時点で該当 issue は未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
