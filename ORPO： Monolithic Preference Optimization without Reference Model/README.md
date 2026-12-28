# ORPO: Monolithic Preference Optimization without Reference Model

**右端にPADを足すだけで選好の順序が逆転する。**

[原資料の参照元](https://arxiv.org/abs/2403.07691) · [一覧](../README.md)

[ORPOの式(3)、(7)](https://arxiv.org/pdf/2403.07691)と[著者実装のcompute_logps](https://github.com/xfactlab/orpo/blob/208d2d648068e700cbb1ae0e8320b1dc99b014ec/src/orpo_trainer.py#L32-L36)を比較する。予測対象は1位置先だが、応答全体の有効マスクは予測元の位置で読まれる。

入力を「プロンプト、応答、EOS、PAD」とすると、全体のマスクは[1,1,1,0]、プロンプトのマスクは[1,0,0,0]。実装の差し引きでは[1,1,1]が残り、EOSの次にあるPADも採点される。PADを取り除くと[1,1]になる。

1. 同じプロンプトに対し、応答Aの確率を0.55、Bを0.35、続くEOSをともに0.9とする。確率の積はAが0.495、Bが0.315でAが上。
2. EOS後のPADの予測確率をAで0.001、Bで0.9とする。右にPADを追加した場合の積はAが0.000495、Bが0.2835でBが上。

各条件内では両応答の採点長が等しい。幾何平均と対数オッズはどちらも大小関係を保つので、選好項のスコアも逆転する。正解ラベルやモデルの分布は変更していない。余分な位置については[既報 #35](https://github.com/xfactlab/orpo/issues/35)がある。

[検算コード](../verify.py) · [出力](../expected.txt)

## 実装による検算

リンク先の orpo_trainer.py を同じフォルダに置いて [check.py](check.py) を実行する。[出力](results.txt)の post_eos_grad はEOS直後の予測に対する微分。パディングを足した場合だけ非ゼロになる。後半はPADとEOSが同じIDの場合に正例のEOSも教師ラベルから除かれる挙動を確認する。教師あり損失全体の値は計算していない。
