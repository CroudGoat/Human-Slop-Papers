# Robust Speech Recognition via Large-Scale Weak Supervision

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**キャッシュ追加時に参照する三角マスクの位置がずれる。**

[実装の境界条件の参照元](https://arxiv.org/abs/2212.04356) · [一覧](../README.md)

[OpenAI実装](https://github.com/openai/whisper/blob/86098128c0b4f24f0e2aa2994de830614b474227/whisper/model.py#L128-L140)で鍵長5、クエリ長2のSDPAを使うと、上端からの因果制約が適用される。末尾の2位置に必要な平均は2.5と3だが、先頭2位置に対応する1と1.5になった。

小型のランダムなデコーダーでも、一括処理と3+1+1分割は許容誤差内で一致し、3+2では不一致。独自に複数トークンを継ぎ足す場合の検証で、通常の文字起こし品質は未評価。[既報 PR #2911](https://github.com/openai/whisper/pull/2911)

上記の model.py を model.py.txt として配置し、python3 verify.py を実行する。

## 検証資料

[verify.py](verify.py) · [trace.jsonl](trace.jsonl)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

## 検証画像・データ整合性

![Verification plot](verification.svg)

- **数値検証:** For q_len=2, k_len=5 SDPA, Whisper returns [1.0, 1.5] instead of [2.5, 3.0]; chunk split [3,2] spikes token-3 error to 0.9340.
- **対照条件:** Chunk split [3,1,1] matches full-sequence output within <=1.44e-6 (max measured 1.430511e-6) across all 5 token positions.
- **データ整合性:** trace.jsonl records exact analytic expectation vs observed values for n=1,2,3 and full 5-token per-position errors for [3,1,1] vs [3,2].
- **再生成:** `python3 scripts/generate_visuals.py`

## 形式検証・判定（Verdict）

- **判定:** `impl-mismatch-proven`
- **誤り／不一致の命題:** Top-left triangular causal mask matches bottom-right offset mask when q_len < k_len.
- **修正版の正の定理:** Both masks agree when q_len == k_len (or with offset k_len - q_len).
- **検証コード:** [Lean 4](../formal/lean/WhisperMask.lean) · [Z3](../formal/z3/verify_all.py)
