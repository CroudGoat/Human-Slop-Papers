# verl（`rollout_rs` K1 棄却サンプリングの境界反転）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`token_k1 = -log_ratio` を `[log(lower), log(upper)]` と直接比較するため、非対称な比の閾値が逆数側へ反転する。**

[参照実装](https://github.com/volcengine/verl/blob/5b337616684d54adbecea4186599725c6c9ce13b/verl/trainer/ppo/rollout_corr_helper.py#L264-L352) · [一覧](../README.md)

`volcengine/verl`（commit `5b337616`）の `rollout_corr_helper.py:265` は `token_k1 = -log_ratio_safe`（`= log(π_rollout / π_train)`）を定義する一方、`303-304, 315-319, 326-333, 345-352` 行で `math.log(lower) <= token_k1 <= math.log(upper)` を判定している。

そのため実際に通る区間は `[1/upper, 1/lower]` に反転する（`token_k1`・`seq_sum_k1`・`seq_mean_k1` すべて）：

- `"0.6_1.6"`: `ρ=0.61`（範囲内）が棄却、`ρ=1.62`（範囲外）が通過
- ドキュメント記載例 `"0.6_1.4"`（`docs/algo/rollout_corr.md:279`）: 実効区間が **`[0.7143, 1.6667]`**

対照の `ρ=1.0` は両条件とも通過する。調査時点で該当 issue は未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/VerlK1Boundary.lean)
