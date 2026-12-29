# Transformers Assisted Decoding（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`stop_strings` がブロック途中で無視され、Prompt Lookupは偽の一様ロジットで候補の半分を禁止する。**

[既報 #48039](https://github.com/huggingface/transformers/issues/48039) · [関連 #50051](https://github.com/huggingface/transformers/issues/50051) · [一覧](../README.md)

Transformers 5.24.1 には次の2件がある。

1. **`stop_strings` 超過（既報 #48039 closed）**: 途中 accept されたブロックに EOS と同等の inline crop がなく、ラウンド末尾でのみ判定される。最小再現（`stop_strings=["cd"]`）では通常生成は **4トークン** で停止する一方、prompt-lookup は **20トークン** 全量を返し `"cd"` を3回またぐ。
2. **Prompt Lookup × Warper（warper側は調査時点未報告）**: `PromptLookupCandidateGenerator` が `torch.ones` の偽ロジットを warper 込みの processor list に通すため、`TopP(0.5)` は語彙32中16個をソート順依存でマスクし、候補 `[5, 6, 16, 17]` を無警告で `[5, 6]` に切り詰める。

![Verification plot](verification.svg)

## 検証資料

[repro_stop.py](repro_stop.py) · [stop.txt](stop.txt) · [repro_warper.py](repro_warper.py) · [warper.txt](warper.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
