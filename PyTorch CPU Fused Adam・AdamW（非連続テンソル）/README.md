# PyTorch CPU Fused Adam・AdamW

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**CPUの `fused=True` で非連続ビューを更新すると、親バッファの未対象要素まで無警告で破壊する。**

[実装の参照元](https://docs.pytorch.org/docs/stable/generated/torch.optim.AdamW.html) · [既報 #205497](https://github.com/pytorch/pytorch/issues/205497) · [一覧](../README.md)

CPU上のPyTorch 2.15.0で、`Adam` / `AdamW` に `fused=True` と stride-2 ビュー `big[::2]`（FP64）を渡して1ステップ実行すると、カーネルが連続メモリ前提で書き込む。

- 参照（loop経路）のビュー: `[0.0495, 0.249, 0.2485, 0.348, 0.5475, 0.547]`
- `fused=True` のビュー: `[0.0495, 0.149, 0.3485, 0.4, 0.5, 0.6]`
- `fused=True` の親バッファ: `[0.0495, 0.05, 0.149, -0.05, 0.3485, -0.05, 0.4, 0.0, 0.5, 0.0, 0.6]`

奇数スロット（更新対象外）が上書きされても例外や警告は出ない。連続テンソルでは loop / foreach / fused が一致する。既報 issue #205497（open）。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
