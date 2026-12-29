# DeepSeek-V3.2（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**DSA indexerの `F.relu` と `topk` タイブレークにより、キャッシュ・チャンク分割で出力が変わる。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/models/deepseek_v32/modeling_deepseek_v32.py#L236-L269) · [一覧](../README.md)

Transformers 5.24.1 の `models/deepseek_v32/modeling_deepseek_v32.py:236-269` は indexer スコアに `F.relu` を適用し、因果マスクとして `finfo.min` を加算して `torch.topk` を取る。ゼロ値が多発するためタイブレークが系列長に依存し、同一プレフィックスでも選択される鍵集合が変わりうる。

最小構成（CPU FP32、`L=16`）での最大絶対差：

- 全列一括 vs 1トークン逐次キャッシュ: **`6.080e-02`**
- 全列一括 vs 2トークン分割（`L=16`）: **`6.080e-02`**
- 全列一括 vs 3トークン分割（`L=15`）: **`6.124e-02`**
- `index_topk=999`（打ち切り無効の対照、同じキャッシュ・分割条件）: `8.941e-08` / `7.451e-08` / `8.941e-08`

同長系列同士の末尾改変テストでは本構成の12シードとも `≤8.94e-08` に収まったが、系列長が異なる prefix 切り詰め・キャッシュ分割条件で乖離が現れる。最終マスク自体は因果部分集合に留まる。調査時点で該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
