# Decoupled Weight Decay Regularization

**低精度で重み減衰が丸め落ちる。**

[実装の境界条件の参照元](https://arxiv.org/abs/1711.05101) · [一覧](../README.md)

学習率0.0001、減衰率0.1で乗数は0.99999。勾配を明示的にゼロとし、重みと状態を直接BF16に保持した。有限かつ非ゼロの全ビットパターンで、1ステップ後の重みが変わらなかった。

FP16では既定のεがゼロに丸まり非有限値になる別の問題もある。εを0.0001にした対照では非有限値が消えても減衰は丸め落ちた。FP32のマスター重みを使う構成は対象外。[関連報告](https://github.com/huggingface/transformers/issues/50581)

## 検証資料

[verify.py](verify.py) · [result.json](result.json)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
