# StaticSlidingWindowLayer（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**満杯後に `crop()` するとテンソル版 `cumulative_length` が古い値のまま残り、KVスロットが破損する。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/cache_utils.py#L547-L655) · [一覧](../README.md)

Transformers 5.24.1 の `cache_utils.py:547-655`（`StaticSlidingWindowLayer`）は、満杯時・満杯化時の更新分岐で `cumulative_length_int` を更新する一方、テンソル版 `cumulative_length` を更新しない。最小構成（全層 sliding の Gemma3、`prefill 5 → append 5 → crop(-3) → 1-token forward`）では、`crop` 後に `cum_int=7` に対し `tensor=2` となる。

- `StaticCache` + rollback vs 全列一括: 最大絶対差 **`0.133611`**
- `DynamicCache` + rollback（対照）: `1.154840e-07`
- `StaticCache` rollback なし（対照）: `6.146729e-08`

調査時点で `StaticSlidingWindowLayer.crop` に一致する該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
