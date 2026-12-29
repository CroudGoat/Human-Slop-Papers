# Phi-4-multimodal（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**音声エンコーダが bool マスクを `masked_fill` せず加算するため、注意質量の半分超が禁止キーへ漏れる。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/models/phi4_multimodal/modeling_phi4_multimodal.py#L1029) · [一覧](../README.md)

Transformers 5.24.1 の `models/phi4_multimodal/modeling_phi4_multimodal.py:1029` は `attention_mask = hs_mask.unsqueeze(1) + relative_attention_bias` を計算している。`hs_mask` は `torch.bool` であり、`masked_fill(~hs_mask, finfo.min)` が存在しないため、許可キーに `+1.0`、禁止キーに `+0.0` のバイアスが掛かるだけになる。

最小構成（3シード、`T_sub=16` 中 4 キーのみ許可）の実測：

- 禁止キーへ落ちる注意質量: **`0.5282` / `0.5249` / `0.5261`**（正: `0.0000`）
- パディング領域のみ変更したときの有効フレーム変化比: 出力スケール比 **`4.627`**（seed 0）

調査時点で該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
