# Transformers RoPE（head_dim=Noneでのフォールバック欠落）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`dynamic`/`yarn`/`longrope` が `getattr(config, 'head_dim', ...)` で `None` をそのまま受け取り `TypeError` でクラッシュする（`linear`/`llama3` と不一致）。**

[実装の参照元](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/modeling_rope_utils.py#L324) · [一覧](../README.md)

Transformers 5.24.1 の `modeling_rope_utils.py` では、`linear`（180行）と `llama3`（638行）が `getattr(config, "head_dim", None) or config.hidden_size // config.num_attention_heads` を使うのに対し、`dynamic`（324行）・`yarn`（415行）・`longrope`（548行）は `or` フォールバックが欠落している。

- `head_dim=None` を宣言する標準的な Config（41モデル設定で実在）を渡すと、**`dynamic`・`yarn`・`longrope` はすべて `TypeError` でクラッシュ**する。
- **対照**: 同一の Config で `linear` と `llama3` は正常に長さ 8 の逆周波数テンソルを返す。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
