# Instruction-Following Evaluation for Large Language Models

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**言語を判定できない出力が言語指定の検査を通る。**

[採点器の参照元](https://arxiv.org/abs/2311.07911) · [一覧](../README.md)

[Google Researchの固定版](https://github.com/google-research/google-research/tree/b58316bfe718ba898b4a6f332624186b17140061/instruction_following_eval)のstrict判定に固定応答を与えた。言語検出に失敗すると成功を返すため、数字の0だけでもピリオドだけでも言語指定31件をすべて通過した。それぞれ他の指示も含めて通ったのはそのうち19件。

三つの選択肢をすべて列挙した応答は該当10件を通過。復唱に続いて回答する課題では、指定された接頭辞だけで復唱の検査41件を通過した。後者は各行のメタデータを使用。指示ごとの検査とプロンプト全体の合否を分けて読む。実際のモデルの採点変化は未測定。[既報 PR #1065](https://github.com/thinking-machines-lab/tinker-cookbook/pull/1065)

Python 3.12で固定版のinstruction_following_evalパッケージとinput_data.jsonlを配置。requirements.lockの依存関係とnltk_data内のpunkt_tabを用意してaudit.pyを実行する。

## 検証資料

[audit.py](audit.py) · [audit.txt](audit.txt) · [requirements.lock](requirements.lock) · [SHA256SUMS](SHA256SUMS) · [zero.csv](zero.csv) · [dot.csv](dot.csv) · [echo.csv](echo.csv) · [options.csv](options.csv)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

## 検証画像・データ整合性

![Verification plot](verification.svg)

- **数値検証:** Fixed strings '0' and '.' pass 31/31 (100%) language:response_language checks (19/31 full prompts); echo prefix passes 41/41 metadata-only repeat checks.
- **対照条件:** Detectable multi-option response (options.csv) avoids language-detection fallback and triggers constrained_response (10/10).
- **データ整合性:** SHA256SUMS pins the 6 external input/code files (not the output CSVs); output CSVs and audit.txt are pinned in scripts/data_checksums.json. zero/dot/options.csv each hold 834 rows (541 prompts) with prompt_pass=(96,81,66) and instruction_pass=(239,222,198) matching audit.txt. Caveat: requirements.lock lists regex==2026.12.31 (unverified against PyPI).
- **再生成:** `python3 scripts/generate_visuals.py`

## 形式検証・判定（Verdict）

- **判定:** `benchmark-bug-proven`
- **誤り／不一致の命題:** Undetectable language outputs are rejected by strict language-constraint checking.
- **修正版の正の定理:** Fail-closed handling (None -> false) rejects outputs whose language cannot be detected.
- **検証コード:** [Lean 4](../formal/lean/IFEvalFallback.lean) · [Rocq](../formal/rocq/IFEvalFallback.v)
