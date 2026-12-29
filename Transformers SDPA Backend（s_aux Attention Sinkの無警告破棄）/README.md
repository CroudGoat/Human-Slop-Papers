# Transformers SDPA Backend

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`s_aux`（attention sink）がSDPA経路で警告なしに破棄される。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/integrations/sdpa_attention.py) · [一覧](../README.md)

Transformers 5.24.1 の `integrations/sdpa_attention.py` は `s_aux` を受け取らず `**kwargs` として破棄する（`flash_attention.py` 側は実装済み）。`softcap` のような例外送出や警告はない。

最小構成（`deepseek_v4` sliding層、CPU FP32）で `sinks` を書き換えると：

- `sinks=0.0`（初期値）: eager と SDPA の最大差 **`5.740e-02`**（ゼロsinkでもsoftmax分母を消費するため）
- `sinks=+2.0`: eager変化 `1.679e-01`、SDPA変化 **`0.000e+00`**
- `sinks=-3.0`: eager変化 `5.379e-02`、SDPA変化 **`0.000e+00`**

同じ `s_aux` 引数を渡す他モデル（`gpt_oss`、`flint`、`granite_swa`、`granitemoe_swa`、`hy_v4`、`mimo_v2_flash` 等）にも同機構が波及する。調査時点で該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
