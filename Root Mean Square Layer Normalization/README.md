# Root Mean Square Layer Normalization

**固定のεがあると小振幅入力でスケール不変性が崩れる。**

[数式の参照元](https://arxiv.org/abs/1910.07467) · [一覧](../README.md)

論文の正規化 x / RMS(x) は正の定数倍で変わらない。実装で分母を √(mean(x²) + ε) とすると、入力をc倍した効果はεをε/c²に置き換えることと等しい。

例としてε = 10⁻⁶、全成分を0.001とする。正規化後の成分の二乗は1/2。入力を2倍にすると4/5になる。εをゼロとする対照はどちらも1。丸めがなくても差が生じる。

これはゼロ除算を避ける設計とのトレードオフ。比較時は[実装のeps](https://docs.pytorch.org/docs/stable/generated/torch.nn.RMSNorm.html)と入力の平均二乗を併記したい。特定のモデルで実害が出たという結果ではない。

[有理数で検算](../identities.py)
