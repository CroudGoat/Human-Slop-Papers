# DeepSeek-V3 Technical Report

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**同じ入力に二つの割り当て。**

[原資料の参照元](https://arxiv.org/abs/2412.19437) · [一覧](../README.md)

[技術報告の式(16)〜(20)、9頁](https://arxiv.org/pdf/2412.19437)を比較する。式(16)で配送先を選ぶときはスコアにバイアスを加える。式(18)で系列ごとの補助損失に使う選択回数を求めるときは、記載上、元のスコアだけを使う。

2トークンの元スコアをそれぞれ(0.51, 0.49)、(0.49, 0.51)とする。補正前にはAとBが1回ずつ選ばれる。バイアス(+0.03, 0)を加えると、2番目も0.52対0.51でAに行く。

**補助損失の集計は1対1、配送は2対0。** 式(17)の値はαのまま変わらない。したがって、この値だけから実際の配送が均等かは判断できない。

これは論文の式を小規模化した例。主たるバッチ単位の制御と補助的な系列単位の制御は別の目的を持ちうる。実際の学習コードの誤りや、公開モデルでの過負荷を示すものではない。

[検算コード](../verify.py) · [出力](../expected.txt)

## 検証画像・データ整合性

![Verification plot](verification.svg)

- **数値検証:** With bias=+0.03 on scores (0.51,0.49)/(0.49,0.51), dispatch becomes (2,0) while aux count stays (1,1) and aux_loss remains 1.000.
- **対照条件:** At bias=0.00, dispatch and aux count agree at (1,1) with aux_loss=1.000.
- **データ整合性:** Exact Fraction verification confirms aux_loss invariance despite full token skew under eq. 16 vs eq. 18 separation.
- **再生成:** `python3 scripts/generate_visuals.py`

追加証跡: [reproduce.py](reproduce.py) · [expected.txt](expected.txt)

## 形式検証・判定（Verdict）

- **判定:** `counterexample-proven`
- **誤り／不一致の命題:** Unbiased auxiliary loss L=1 guarantees balanced biased actual token dispatch.
- **修正版の正の定理:** When routing bias is zero, actual dispatch counts equal auxiliary-loss counts.
- **検証コード:** [Lean 4](../formal/lean/DeepSeekV3.lean) · [Rocq](../formal/rocq/DeepSeekV3.v) · [Z3](../formal/z3/verify_all.py)
