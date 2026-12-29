# LoRA: Low-Rank Adaptation of Large Language Models

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**初期出力が同一でも最初の更新は初期行列の向きに依存する。**

[数式の参照元](https://arxiv.org/abs/2106.09685) · [一覧](../README.md)

原論文§4.1の ΔW = BA でBをゼロとし、倍率とSGDの学習率を1に固定する。実効重みの損失勾配をGとすると、初回はAの勾配がゼロ、Bの勾配がGAᵀ。更新後の差分は −GAᵀA になる。

G=(1,0) でランク1のAを(1,0)にすると差分は(−1,0)、(0,1)ならゼロ。同じ初期出力かつ同じノルムでも、更新可能な方向が違う。直交は構成した極端な例であり、連続乱数で頻発するという意味ではない。

[LoRA-GA](https://arxiv.org/abs/2407.05000)は初回の勾配整合を明示的に扱う。これは既知の設計上の性質で、実装ミスではない。

[検算](../identities.py)

## 検証画像・データ整合性

![Verification plot](verification.svg)

- **数値検証:** With B=0 and unit ||A||=1, first-step update norm decreases monotonically from 1.0000 (0 deg) through 0.7071 (45 deg) to 0.0000 (90 deg).
- **対照条件:** Aligned initialization (0 deg) achieves full gradient projection norm 1.0000 under identical zero initial delta-W.
- **データ整合性:** Asserts constant unit norm across all 5 orientations and strict monotonic attenuation of ||delta W_1||.
- **再生成:** `python3 scripts/generate_visuals.py`

追加証跡: [reproduce.py](reproduce.py) · [expected.txt](expected.txt)

## 形式検証・判定（Verdict）

- **判定:** `counterexample-proven`
- **誤り／不一致の命題:** First-step LoRA update at B=0 depends only on the norm of A, not its orientation.
- **修正版の正の定理:** Unit-norm A aligned with G recovers the full negative gradient direction.
- **検証コード:** [Lean 4](../formal/lean/LoRA.lean)
