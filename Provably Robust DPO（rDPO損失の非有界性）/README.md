# Provably Robust DPO (rDPO)

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**不偏推定量として定義された損失が、有限標本では下に非有界になる。**

[原論文](https://arxiv.org/abs/2403.00409) · [TRL実装](https://github.com/huggingface/trl/blob/2dee4ef57cb8cefc940612c856ad1700341c3e67/trl/trainer/dpo_trainer.py#L1587-L1590) · [Liger-Kernel実装](https://github.com/linkedin/Liger-Kernel/blob/b8acbbef029e0ee1de00a2b04c4c858d924387cf/src/liger_kernel/chunked_loss/dpo_loss.py#L103-L105) · [一覧](../README.md)

rDPOは対称ラベル反転ノイズ率 `ε ∈ [0, 0.5)` の下で、clean DPO損失の不偏推定量

`L_rDPO(Δ) = ((1-ε)(-log σ(βΔ)) - ε(-log σ(-βΔ))) / (1-2ε)`

を最小化する。期待値上はノイズなし損失に一致する（`Δ=40, β=0.1, ε=0.1` で `E[rDPO] = 0.018150 == clean`）が、各点の微分 `dL_rDPO/dΔ = β(-(1-ε)σ(-βΔ) - εσ(βΔ))/(1-2ε)` は全域で負である。

そのため `ε=0.1, β=0.1` では `Δ=20` で `-0.1231`、`Δ=80` で `-0.9997` と負に発散し続ける。TRLの `loss_type="robust"` は原論文の式通りの実装である。一方 Liger-Kernel のコメントはこれを `cDPO / robust loss` と併記しているが、cDPO（`+ε` の混合）とは符号が異なり挙動が正反対（`Δ=80` で `+0.8003`）になる。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/RDPOUnbounded.lean)
