# Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity

**均等配分より小さい損失。**

[原資料の参照元](https://arxiv.org/abs/2101.03961) · [一覧](../README.md)

[論文の式(4)〜(6)と直後の説明](https://arxiv.org/pdf/2101.03961)では、均等分布で補助損失が最小になると述べている。正の係数αを除くと、損失は次の形になる。

    L = 2 × (f_A P_A + f_B P_B)

fは実際に各専門家が選ばれた割合、Pは選択前の確率の平均。両者が均等ならLは1になる。

4トークンについて、Aの確率を順に0.51、0.51、0.51、0.01とする。Bの確率は各々の残り。Aは僅差で3回勝ち、残る1回はBが大差で勝つ。

    f = (0.75, 0.25)
    P = (0.385, 0.615)
    L = 2 × (0.75 × 0.385 + 0.25 × 0.615) = 0.885

**均等配分は大域最小ではない。** 一般に L = 1 + 4(f_A − 0.5)(P_A − 0.5) なので、選択回数と平均確率が逆の専門家を支持すると1を下回る。確率はすべて正で、通常のsoftmaxでも実現できる。

ただし、選択先を固定した局所的な勾配は過負荷側の確率を下げる方向に働きうる。上の反例から学習時に負荷分散が機能しないとは言えない。[既知の解説資料（Zenodo）](https://zenodo.org/records/24896477/files/moe-load-balancing-router-collapse.pdf)も参照。

[検算コード](../verify.py) · [出力](../expected.txt)
