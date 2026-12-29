# PEFT DoRA（`lora_dropout` 併用時のベース経路二重計算）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**訓練時に `lora_dropout > 0` を指定すると、DoRA が `base_layer(x_drop)` を再計算しつつ未ドロップの `base_layer(x)` を加算する。**

[参照実装](https://github.com/huggingface/peft/blob/ffbece50fa9bb146853a28e92e5cc4cb9f4a31af/src/peft/tuners/lora/variants.py#L241-L247) · [関連 #4381](https://github.com/huggingface/peft/issues/4381) · [一覧](../README.md)

`huggingface/peft`（commit `ffbece50`）の `variants.py:241-247` は、訓練かつ `lora_dropout` 有効時に `x = dropout(x)` として `base_result = None` を `DoraLinearLayer`（`dora.py:155-165`）へ渡す。その結果、`DoraLinearLayer` が `(mag_norm_scale - 1) * F.linear(x_drop, W)` を返す一方、`Linear.forward` 側は未ドロップの `base_layer(x)`（バイアス込み）を加算する。`ConvNd` 側（`variants.py:451-465`）も同じ構造。

`repro.py`（上記ロジックの FP64 最小反例、`p=0.5` の固定マスク）では、正しい DoRA との最大差が **`1.020454`**。ドロップアウト無効の対照は `< 1e-12` で一致する。

隣接する open issue `#4381` は Conv の bf16/fp16 型クラッシュのみを報告しており、本数式不一致は調査時点で未報告。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
