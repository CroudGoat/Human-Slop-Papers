# Liger-Kernel LUSPO（パディング混入と正規化不一致）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`loss_type="luspo"` が `per_token_loss` に `attention_mask` を掛けず、`token` レベルや `beta != 0` でパディングが混入する。**

[参照実装](https://github.com/linkedin/Liger-Kernel/blob/b8acbbef029e0ee1de00a2b04c4c858d924387cf/src/liger_kernel/chunked_loss/grpo_loss.py#L246-L249) · [既報 #1710](https://github.com/linkedin/Liger-Kernel/issues/1710) · [一覧](../README.md)

`linkedin/Liger-Kernel`（commit `b8acbbef`）の `chunked_loss/grpo_loss.py:246-249`（`ops/grpo_loss.py:583-584`, `transformers/grpo_loss.py:180-182` も同様）は `(per_token_loss * attention_mask.sum(1, keepdim=True)).sum() / (B * T)` を計算しており、`attention_mask` を乗じない。

- `sequence, beta=0.0`（対照）: 差 **`0.000000`**
- `sequence, beta=0.04`: 差 **`-0.035914`**
- `token, beta=0.0`: 差 **`-0.028887`**
- `token, beta=0.04`: 差 **`-0.064801`**

既報 issue `#1710`（open）。実カーネル関数 `LigerFusedLinearGRPOFunction.ppo_loss_fn` でも同一値を確認済み。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
