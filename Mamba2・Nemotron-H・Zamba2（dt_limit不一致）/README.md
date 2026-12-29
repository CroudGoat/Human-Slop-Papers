# Mamba2・Nemotron-H・Zamba2（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`time_step_limit`（`dt_limit`）がチャンク経路のみに適用され、1トークンdecode経路では未適用。**

[既報 #49465](https://github.com/huggingface/transformers/issues/49465) · [既報 #50187](https://github.com/huggingface/transformers/issues/50187) · [一覧](../README.md)

Transformers 5.24.1 の `models/mamba2/modeling_mamba2.py:280` はチャンク経路で `dt_limit` を clamp する一方、1トークンdecode経路（196行）には引数がない。最小構成で `time_step_limit=(0.5, inf)` を設定すると、`13 prefill + 1 decode` と全列一括の最大絶対差は **`7.506e-02`**（`(0.0, inf)` では `3.576e-07`）。

さらに `nemotron_h:415` / `zamba2:670` は `(config.time_step_min, inf)` をハードコードしており、チェックポイント側の `time_step_limit` 上限を無視する。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [harness.py](harness.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
