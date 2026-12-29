# Mamba・Mamba2（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**旧引数名 `past_key_values=` を警告ゼロで無視し、ステートレスに生成する。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/models/mamba2/modeling_mamba2.py) · [一覧](../README.md)

Transformers 5.24.1 の `mamba` / `mamba2` は `@deprecate_kwarg("cache_params", ...)` のみを持つため、`**kwargs` 付きの `forward()` に `past_key_values=` を渡すと例外も警告も出ず無視される。

最小構成（CPU FP32）での `cache=` と `past_key_values=` の比較：

- `mamba`: `cache=` **`9.54e-07`** / `past_key_values=` **`3.22e-01`**（警告 **0件**）
- `mamba2`: `cache=` **`5.96e-07`** / `past_key_values=` **`1.76e+00`**（警告 **0件**）
- 対照の `nemotron_h` / `zamba2` / `qwen3_next`: 両経路とも `1.19e-07〜2.09e-07`（警告 2件）

調査時点で該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [harness.py](harness.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
