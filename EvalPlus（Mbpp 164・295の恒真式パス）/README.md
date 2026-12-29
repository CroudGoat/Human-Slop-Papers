# EvalPlus

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`exact_match = exact_match or True` の恒真式により、`Mbpp/164` は常に合格する。**

[対象コード](https://github.com/evalplus/evalplus/blob/26d6d00bb1fd0fa37f39c99d5290da67891d1c5e/evalplus/eval/__init__.py#L162-L165) · [一覧](../README.md)

`evalplus/evalplus`（commit `26d6d00b`）の `evalplus/eval/__init__.py:162-163` は `Mbpp/164`（`are_equivalent`）に対して `exact_match = exact_match or True` を評価しており、常に `True` を返す。同ブロック165行目の `Mbpp/295`（`sum_div`）も `exact_match = exact_match or out == 0` のため、常に `0` を返す実装が全テストを通過する。

調査時点で該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/EvalPlusTautology.lean)（`Mbpp/164` の `exact_match or True` が常に真になることのみを証明。`Mbpp/295` は対象外で、`repro.py` で確認）
