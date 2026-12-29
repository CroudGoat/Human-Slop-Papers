# PyTorch clip_grad_norm_（共有勾配の√2水増しと二重縮小）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**共有 `.grad` を含むリストで総ノルムが √2 倍に水増しされ、CPU ではクリップ係数が2回掛かる（二乗縮小）。**

[実装の参照元](https://docs.pytorch.org/docs/stable/generated/torch.nn.utils.clip_grad_norm_.html) · [一覧](../README.md)

CPU上の PyTorch 2.15.0（`torch.nn.utils.clip_grad_norm_`）で、重み共有（Weight Tying）等により同一の `.grad` ストレージを持つパラメータがリストに2回渡ると、2つの誤りが複合する。

1. 総ノルムが $\sqrt{2}$ 倍に水増しされ、本来 `max_norm` 未満の勾配（真のノルム `0.8 < 1.0`）が誤ってクリップ閾値を超える（報告値 `1.131371`）。
2. CPU（`foreach=True`・`foreach=False` 両方）では同じ `.grad` テンソルにクリップ係数 $c$ が**2回**適用され、結果のノルムが $g \cdot c^2$ に二乗縮小される（`0.8` → `0.624999`、`18.0` → `1.0` ではなく `0.027778` で **36倍過小**）。

対照（重複排除した `[p]`）では `0.8` は無変換のまま、`18.0` は正確に `1.000000` へクリップされる。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
