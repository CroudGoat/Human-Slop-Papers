# Gemma 4（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`inputs_embeds` のPLE逆引きで非スケール pad 行を参照し、PLE無効KV共有構成の prefill が例外で落ちる。**

[既報 #51857](https://github.com/huggingface/transformers/issues/51857) · [既報 #51578](https://github.com/huggingface/transformers/issues/51578) · [一覧](../README.md)

Transformers 5.24.1 の `models/gemma4/modeling_gemma4.py` には次の2件がある。

1. `inputs_embeds` 経路（2384〜2388行）が非スケールの pad 埋め込み行を使う一方、逆引き側（1726〜1743行）は `weight * sqrt(hidden_size)` と照合するため、非ゼロ pad 行では `RuntimeError` になる（ゼロ pad 行の対照は通過）。
2. `hidden_size_per_layer_input=0` かつ KV 共有層ありの構成で `per_layer_inputs` が `None` のまま添字参照（1833行）し、`TypeError: 'NoneType' object is not subscriptable` になる。

![Verification plot](verification.svg)

## 検証資料

[repro_ple.py](repro_ple.py) · [ple.txt](ple.txt) · [repro_kvshare.py](repro_kvshare.py) · [kvshare.txt](kvshare.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
