# Muon（微小勾配でのスケール不変性破綻）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**BF16の `X / (X.norm() + 1e-7)` により、微小勾配で `Ortho(cG) = Ortho(G)` が崩れる。**

[参照実装](https://github.com/KellerJordan/Muon/blob/f98f1cacc0263b04290753e32be8d498c1efc806/muon.py#L5-L31) · [一覧](../README.md)

`KellerJordan/Muon`（commit `f98f1cac`）の `zeropower_via_newtonschulz5` は分母に固定 `1e-7` を足して正規化する。`G = s * I_4` の最小反例で出力特異値を測ると：

- `s = 1.0`, `1e-3`（対照）: **`0.71875`**
- `s = 1e-6`: `0.953125`
- `s = 1e-7`: **`1.109375`**
- `s = 1e-12`: **`0.004852`**
- `s = 1e-20`: **`4.866e-11`**

既存の[Muon（Uniform主張）](../Muon%EF%BC%9A%20An%20optimizer%20for%20hidden%20layers%20in%20neural%20networks/)とは別の数値境界現象。調査時点で該当 issue は未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
