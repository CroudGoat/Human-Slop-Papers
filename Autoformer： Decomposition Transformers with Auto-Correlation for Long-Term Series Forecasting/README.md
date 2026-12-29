# Autoformer: Decomposition Transformers with Auto-Correlation for Long-Term Series Forecasting

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**訓練中の遅延選択は同じバッチの他の系列に依存する。**

[既報の参照元](https://arxiv.org/abs/2106.13008) · [一覧](../README.md)

[原実装](https://github.com/thuml/Autoformer/blob/51c7d416ae120b805fd5beef2f4ccf7de496a6ff/layers/AutoCorrelation.py#L30-L60)の訓練経路はバッチ平均から候補を選び、推論時は系列ごとに選ぶ。

候補を1個とし、ある系列の相関を(2,1,0)、別の系列を(0,4,0)とする。前者だけなら遅延0だが、同時に訓練すると平均(1,2.5,0)から遅延1が選ばれる。推論時の前者は遅延0のまま。

付録の高速化版と[著者回答](https://github.com/thuml/Autoformer/issues/167)に記載された設計。別実装で報告された奇数長の問題については、この版の逆FFTが[長さを明示](https://github.com/thuml/Autoformer/blob/51c7d416ae120b805fd5beef2f4ccf7de496a6ff/layers/AutoCorrelation.py#L110-L113)するので同じ指摘は当てはまらない。

[候補選択の検算](../identities.py)

## 検証画像・データ整合性

![Verification plot](verification.svg)

- **数値検証:** Series u=(2,1,0) selects lag 0 alone; paired with v=(0,4,0), batch mean (1,2.5,0) selects lag 1.
- **対照条件:** Homogeneous batch (u,u) and per-series inference preserve lag 0 with mean (2.0,1.0,0.0).
- **データ整合性:** Asserts u != v, matching row lengths, and exact Fraction means before comparing lag indices.
- **再生成:** `python3 scripts/generate_visuals.py`

追加証跡: [reproduce.py](reproduce.py) · [expected.txt](expected.txt)

## 形式検証・判定（Verdict）

- **判定:** `impl-mismatch-proven`
- **誤り／不一致の命題:** Batch-averaged training lag selection always agrees with per-series inference lag selection.
- **修正版の正の定理:** Homogeneous batches preserve per-series lag selection (avg(u,u) = u).
- **検証コード:** [Lean 4](../formal/lean/Autoformer.lean) · [Rocq](../formal/rocq/Autoformer.v)
