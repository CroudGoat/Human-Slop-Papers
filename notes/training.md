# 同じ内容でも計算結果が変わる条件

以下はリンク先のコミットに限った実装の読み解き。現行版や論文の実験で同じ経路が使われたかは未確認。

<a id="diff"></a>
## Differential Transformer — 鍵の複製順で差分の相手が変わる

[論文の式(1)](https://arxiv.org/pdf/2410.05258)は、二組のクエリと鍵でそれぞれ注意分布を作り、片方からもう片方の定数倍を引く。GQAでは複数のクエリヘッドが同じ鍵を共有する。

鍵のペアを(a,b)、複製数を2とする。

- [通常版の83〜112行](https://github.com/microsoft/unilm/blob/94f48d23a0ee53210c4f81f82432418f21724cc8/Diff-Transformer/multihead_diffattn.py#L83-L112)は、平坦化した鍵を個別に複製する。[複製関数](https://github.com/microsoft/unilm/blob/94f48d23a0ee53210c4f81f82432418f21724cc8/Diff-Transformer/multihead_diffattn.py#L15-L24)の結果は(a,a,b,b)。隣同士を組に戻すと(a,a)と(b,b)になる。
- [FlashDiff2の94〜103行](https://github.com/microsoft/unilm/blob/94f48d23a0ee53210c4f81f82432418f21724cc8/Diff-Transformer/multihead_flashdiff_2.py#L94-L103)は、先に枝を分離する。各枝で鍵を共有するので、組は(a,b)と(a,b)になる。

同じ重みでも、少なくとも一方の枝で異なる鍵を使いうる。複製数1では差は消える。クエリは枝ごとに異なるので、同じ鍵を使うだけで差分がゼロになるとは限らない。移植時には鍵のペアを保って複製し、枝ごとの対応を比較すると切り分けられる。

<a id="orpo"></a>
## ORPO — 右端にPADを足すだけで選好の順序が逆転する

[ORPOの式(3)、(7)](https://arxiv.org/pdf/2403.07691)と[著者実装のcompute_logps](https://github.com/xfactlab/orpo/blob/208d2d648068e700cbb1ae0e8320b1dc99b014ec/src/orpo_trainer.py#L32-L36)を比較する。予測対象は1位置先だが、応答全体の有効マスクは予測元の位置で読まれる。

入力を「プロンプト、応答、EOS、PAD」とすると、全体のマスクは[1,1,1,0]、プロンプトのマスクは[1,0,0,0]。実装の差し引きでは[1,1,1]が残り、EOSの次にあるPADも採点される。PADを取り除くと[1,1]になる。

1. 同じプロンプトに対し、応答Aの確率を0.55、Bを0.35、続くEOSをともに0.9とする。確率の積はAが0.495、Bが0.315でAが上。
2. EOS後のPADの予測確率をAで0.001、Bで0.9とする。右にPADを追加した場合の積はAが0.000495、Bが0.2835でBが上。

各条件内では両応答の採点長が等しい。幾何平均と対数オッズはどちらも大小関係を保つので、選好項のスコアも逆転する。正解ラベルやモデルの分布は変更していない。余分な位置については[既報 #35](https://github.com/xfactlab/orpo/issues/35)がある。

<a id="grpo"></a>
## DeepScaleR / verl — 分割に依存する勾配

[DeepScaleRの設定](https://github.com/rllm-org/rllm/blob/591253771fe6aa36b775e6737b89129c1caacc45/scripts/train/run_deepscaler_1.5b_8k.sh)では動的バッチが有効。[方策損失](https://github.com/agentica-project/verl/blob/b76a6826d151e632d6aafbf94e8a6cebb55c6d8b/verl/trainer/ppo/core_algos.py#L294-L302)は有効トークンで平均し、[勾配蓄積時](https://github.com/agentica-project/verl/blob/b76a6826d151e632d6aafbf94e8a6cebb55c6d8b/verl/workers/actor/dp_actor.py#L274-L278)は応答件数の比で重み付けする。

あるパラメータに対するトークンごとの損失微分を、長い応答で[−1,−1,−1,−1]、短い応答で[+2]と仮定する。

- まとめると5トークン平均で (−4 + 2) / 5 = −0.4。
- 1件ずつに分けると各平均を半分ずつ足して (−1 + 2) / 2 = +0.5。

同じ5個の微分でも更新方向が反転する。全トークン平均を保つなら各分割の有効トークン比で重み付けし、応答ごとの均等な重みを保つなら先に応答単位で平均する。どちらを選ぶかは学習目的による。

この例は集約演算だけを取り出したもの。実際の分割器がこの2通りを生成することや、学習全体の勾配が反転することまでは示さない。[関連する議論 #5072](https://github.com/verl-project/verl/issues/5072)も参照。

[検算コード](../verify.py) · [出力](../expected.txt)
