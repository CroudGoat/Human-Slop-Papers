# Transformers token_healing（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`heal_tokens` が BOS を PAD に置換したまま復元せず、空白も無警告で削除する。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/generation/utils.py#L3038-L3120) · [一覧](../README.md)

Transformers 5.24.1 の `generation/utils.py:3038-3120` は、プロンプトを decode → `.strip()` → 再encode した直後に `BOS` を無条件に `PAD` へ置換し、healing 候補がない行でも復元せずに `continue` する。

最小再現: 入力 `[BOS=2, "a", "b", " "]`（`[2, 3, 6, 7]`）に対して出力は `[PAD=1, "a", "b"]`（`[1, 3, 6]`、decode結果 `'<pad>ab'`）。以後の生成は BOS ではなく PAD で条件付けられる。調査時点で該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
