# Transformers StopStringCriteria（トークン内部分一致による早期停止誤爆）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**末尾一致だけでなく最新トークン内部に停止文字列が含まれるだけで即時停止する（`'Unavailable'`＋`['b']` 等で偽陽性停止）。**

[実装の参照元](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/generation/stopping_criteria.py#L413) · [一覧](../README.md)

Transformers 5.24.1 の `generation/stopping_criteria.py:413-420` は、バイトレベルトークナイザ向け停止文字列判定で `overlap = min(i + 1, len(stop_string))` と計算しつつ `i + 1 == overlap`（トークン末尾または先頭整列）を確認していない。

- **`Unavailable` に `stop_strings=["b"]`**: 末尾は `e` で `"b"` で終わらないにもかかわらず、`StopStringCriteria` は **`True`（即時停止）**を返す。
- **`stop_now` に `stop_strings=["stop"]`**: 末尾は `"stop"` ではないのに **`True`** を返す。
- **対照**: 実際に `"b"` で終わる `"cab"` は `True`、`"b"` を含まない `"world"` は `False`。

`generate(stop_strings=...)` 経由でバイトレベルトークナイザ全般に到達し、文字がトークン内部に現れただけで生成が途中で打ち切られる。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
