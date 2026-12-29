# BIG-Bench Hard（lm-evaluation-harness）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`bbh_cot_fewshot` の抽出正規表現が末尾1文字を要求し、正しい応答を切り詰めて 0 点にする。**

[関連 #4720](https://github.com/EleutherAI/lm-evaluation-harness/issues/4720) · [一覧](../README.md)

`EleutherAI/lm-evaluation-harness`（commit `65a25f43`）の `bbh/cot_fewshot/_cot_fewshot_template_yaml:20-24` は `ignore_case` / `ignore_punctuation` がコメントアウトされ、正規表現 `(?<=the answer is )(.*)(?=.)` を使っている（`zeroshot` 側は正規化有効）。

正解 `123` に対し：

- `"So the answer is 123."` → `'123'`（1点）
- `"So the answer is 123"` → **`'12'`**（0点）
- `"So the answer is 123. "` → `'123.'`（0点）
- `"The answer is 123."` → `'[invalid]'`（0点）

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/BBHTruncation.lean)
