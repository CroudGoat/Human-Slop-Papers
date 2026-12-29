# Decoupled Weight Decay Regularization

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**低精度で重み減衰が丸め落ちる。**

[実装の境界条件の参照元](https://arxiv.org/abs/1711.05101) · [一覧](../README.md)

学習率0.0001、減衰率0.1で乗数は0.99999。勾配を明示的にゼロとし、重みと状態を直接BF16に保持した。有限かつ非ゼロの全ビットパターンで、1ステップ後の重みが変わらなかった。

FP16では既定のεがゼロに丸まり非有限値になる別の問題もある。εを0.0001にした対照では非有限値が消えても減衰は丸め落ちた。FP32のマスター重みを使う構成は対象外。[関連報告](https://github.com/huggingface/transformers/issues/50581)

## 検証資料

[verify.py](verify.py) · [result.json](result.json)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

## 検証画像・データ整合性

![Verification plot](verification.svg)

- **数値検証:** After 1 AdamW step (grad=0, lr=1e-4, wd=0.1), BF16 changes 0/65,278 bit patterns; FP16 turns 63,486/63,486 nonfinite with default eps.
- **対照条件:** Setting eps=1e-4 eliminates FP16 nonfinite values (0/63,486) while weight decay still rounds to 0 changed; FP32 yields 0.99003 vs ideal 0.99005.
- **データ整合性:** Exhaustive enumeration over all finite nonzero BF16 (65,278) and FP16 (63,486) bit patterns logged in result.json with exact ideal references.
- **再生成:** `python3 scripts/generate_visuals.py`

## 形式検証・判定（Verdict）

- **判定:** `numeric-boundary-proven`
- **誤り／不一致の命題:** Positive lr*weight_decay always changes positive weights after finite-precision rounding.
- **修正版の正の定理:** Weight decay moves strictly past half-ULP whenever w*lr*wd > half_ulp.
- **検証コード:** [Lean 4](../formal/lean/AdamWDecay.lean) · [Z3](../formal/z3/verify_all.py)
