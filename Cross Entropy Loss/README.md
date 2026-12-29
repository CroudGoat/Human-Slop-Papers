# Cross Entropy Loss

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**同じ確率分布の勾配が共通シフトで逆転する。**

[実装の境界条件の参照元](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html) · [一覧](../README.md)

正解をクラス0とし、ロジットを (6+(2−s)t, (1−s)t) とする。差は常に6+t。t=0の損失微分は −1/(1+exp(6)) で、sには依存しない。

CPUの直接BF16ではsを0、1、2と変えると勾配が順に正、ゼロ、負になった。正解側の確率が1に丸まる一方、他方の寄与が残る。FP64では3通りとも理論値と一致する範囲だった。

別の境界として、全ロジットがゼロの2クラスで平均損失はlog(2)になる。直接FP16で65,519行から65,520行に増やすと、この環境では損失も勾配もゼロになった。入力を先にFP32にすると消失しない。これはPyTorchの演算例で、特定の論文には帰属させない。[既報 PR #202038](https://github.com/pytorch/pytorch/pull/202038)も参照。

## 検証資料

[ce.py](ce.py) · [ce.log](ce.log) · [reduce.py](reduce.py) · [reduce.jsonl](reduce.jsonl)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

## 検証画像・データ整合性

![Verification plot](verification.svg)

- **数値検証:** At gap=6, BF16 gradient flips sign across common shifts s=0,1,2 (+0.00247, 0.0, -0.00247); FP16 zero-logit mean overflows to 0.0/nan at 65,520 rows.
- **対照条件:** FP64 reference stays invariant near -0.0024726 across shifts; casting inputs to FP32 preserves loss=0.69315/3.46574 and nonzero gradients.
- **データ整合性:** Cross-checks ce.log (48 shift/dtype rows) and reduce.jsonl (20 batch-size/cast rows) with unique parameters and no duplicate records.
- **再生成:** `python3 scripts/generate_visuals.py`

## 形式検証・判定（Verdict）

- **判定:** `numeric-boundary-proven`
- **誤り／不一致の命題:** Common additive logit shifts remain gradient-invariant under low-precision rounding.
- **修正版の正の定理:** Logit differences and exact softmax probabilities are strictly shift-invariant.
- **検証コード:** [Lean 4](../formal/lean/CrossEntropyShift.lean)
