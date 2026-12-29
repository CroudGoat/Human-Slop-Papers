# AFMoE・GPT-OSS（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`mask_kwargs` が `position_ids` を渡さず、パック系列で文書境界を越えて注意が漏れる。**

[関連 #51072](https://github.com/huggingface/transformers/issues/51072) · [一覧](../README.md)

Transformers 5.24.1 の `models/afmoe/modeling_afmoe.py:555-560` および `models/gpt_oss/modeling_gpt_oss.py:461-468` は、`create_causal_mask` へ渡す `mask_kwargs` に `position_ids` を含めていない。そのため `position_ids` のリセットによる文書パック検出が発動せず、2番目の文書が1番目の文書へ注意を向ける（`use_cache=False` 時）。

最小構成（CPU FP32）での文書B出力と単独実行の最大絶対差：

- AFMoE（3シード）: **`4.088e-01` / `4.229e-01` / `5.486e-01`**（明示ブロック対角マスクでは `8.94e-08〜2.09e-07`）
- GPT-OSS: **`8.3378e-02`**（対照の Llama: `1.192e-07`）、パック損失 `4.864902` vs 文書別平均 `4.858781`

![Verification plot](verification.svg)

## 検証資料

[repro_afmoe.py](repro_afmoe.py) · [afmoe.txt](afmoe.txt) · [repro_gptoss.py](repro_gptoss.py) · [gptoss.txt](gptoss.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
