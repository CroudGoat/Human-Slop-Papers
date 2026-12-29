# Transformers YaRN RoPE（ネストrope_parametersでのtruncate参照先誤り）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**層別ネスト `rope_parameters` で親辞書から `truncate` を読んでしまい、層ごとの `truncate=False` が無警告無視され逆周波数が最大40.6%ズレる。**

[実装の参照元](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/modeling_rope_utils.py#L475) · [一覧](../README.md)

Transformers 5.24.1 の `modeling_rope_utils.py:475` は、他のすべての YaRN パラメータを層別辞書 `rope_parameters_dict` から読む一方で、`truncate` のみ `config.rope_parameters.get("truncate", True)` とトップレベル辞書を参照している。

- **層別ネスト設定（`{"full_attention": {..., "truncate": False}}`）**: 層別の `truncate=False` が無警告で無視され、`truncate=True` と完全一致の逆周波数になる（`inv_freq[1]=0.075` vs `0.085399`、`inv_freq[2]=0.005` vs `0.003557`、最大相対誤差 **40.57%**）。
- **対照（フラット設定）**: 同一パラメータのフラット辞書では `truncate=False` が正しく反映される。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
