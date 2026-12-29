# MMLU-Pro: A More Robust and Challenging Multi-Task Language Understanding Benchmark

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**誤答のみ再試行するオプションは正解ラベルを参照する。**

[採点器の参照元](https://arxiv.org/abs/2406.01574) · [一覧](../README.md)

[評価スクリプト](https://github.com/TIGER-AI-Lab/MMLU-Pro/blob/f418b116db00b065c2aea046518d8fcf74d39872/evaluate_from_apiX.py#L1369-L1495)には、誤答した場合だけ再試行する設定がある。既定値は0で、[使用例](https://github.com/TIGER-AI-Lab/MMLU-Pro/tree/f418b116db00b065c2aea046518d8fcf74d39872)は2を指定する。

正解がA、B、C、Dの4問に、呼び出すたびにA、B、Cと返す模擬APIを使った。既定値では保存結果はAAAA。再試行2回ならABCCになる。模擬APIは問題を読んでいない。試行回数に加え、正解した時点で停止できることが違いを生む。

通常の単発評価とは条件が異なる。原論文の報告値がこの経路を使用した証拠はない。リンク先をapix.txtとして保存し、reproduce.pyを実行する。外部APIは呼ばない。

## 検証資料

[reproduce.py](reproduce.py) · [trace.jsonl](trace.jsonl)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

## 検証画像・データ整合性

![Verification plot](verification.svg)

- **数値検証:** Content-blind mock API cycling A,B,C jumps from 0.25 (1/4) at retries=0 to 0.75 (3/4) at retries=2 when stopping on gold labels.
- **対照条件:** Default retries=0 executes exactly one call per item (['A'] x 4) and saves AAAA without consulting gold answers.
- **データ整合性:** trace.jsonl records exact per-item API call lists and saved predictions, distinguishing single-shot vs gold-gated retry paths.
- **再生成:** `python3 scripts/generate_visuals.py`

## 形式検証・判定（Verdict）

- **判定:** `benchmark-bug-proven`
- **誤り／不一致の命題:** Stopping retries upon matching the gold label does not inflate a content-blind API.
- **修正版の正の定理:** Single-shot evaluation (retries=0) evaluates attempt 0 without gold-gated stopping.
- **検証コード:** [Lean 4](../formal/lean/MMLUProRetry.lean) · [Rocq](../formal/rocq/MMLUProRetry.v)
