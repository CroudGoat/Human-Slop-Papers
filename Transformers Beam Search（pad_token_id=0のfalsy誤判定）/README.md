# Transformers Beam Search（`pad_token_id=0` の falsy 誤判定）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`pad_token_id=0` が 0次元テンソルとして falsy 評価され、終了済み系列が PAD ではなく EOS で埋められる。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/generation/utils.py#L3680) · [既報 #50857](https://github.com/huggingface/transformers/issues/50857) · [一覧](../README.md)

Transformers 5.24.1 の `generation/utils.py:3680` は `output_fill_value = pad_token_id or eos_token_id[0] ...` と評価する。`bool(torch.tensor(0))` が `False` になるため、`pad_token_id=0, eos_token_id=2` の最小検証では早期終了した行0が `[1, 2, 2, 2, 2]`（EOS 埋め）になる。対照の `pad_token_id=7` では `[1, 2, 7, 7, 7]` と正しく埋まる。既報 issue #50857（closed）。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/BeamPadFalsy.lean)
