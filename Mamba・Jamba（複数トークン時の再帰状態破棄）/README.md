# Mamba・Jamba（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**キャッシュありの複数トークン投入で、再帰状態を破棄してゼロから計算する。**

[既報 #50195](https://github.com/huggingface/transformers/issues/50195) · [一覧](../README.md)

Transformers 5.24.1 の `models/mamba/modeling_mamba.py:175`（`mamba_selective_scan`）には `initial_state` 引数がなく、再帰状態を渡す分岐は `seq_len == 1` のときのみ動く（444行）。複数トークンをキャッシュ付きで渡すと、`conv_state` は引き継がれる一方、`recurrent_state` だけがゼロ初期化される。`jamba` にも同構造がある。

最小構成（CPU FP32）で `prefill 12 + 1 tok` の最大絶対差は `4.768e-07` だが、`prefill 11 + 3 tok` では **`1.716e-03`** に跳ね上がる。既報 issue #50195（open）。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [harness.py](harness.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
