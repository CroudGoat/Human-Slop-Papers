# RoFormer: Enhanced Transformer with Rotary Position Embedding

**保存重みが一致しても再読込で回転周波数が変わる。**

[実装の境界条件の参照元](https://arxiv.org/abs/2104.09864) · [一覧](../README.md)

小型Llamaを直接BF16化した経路と、保存してBF16指定で読み直した経路を比較。state_dictの全要素は同じでも、保存対象外のinv_freqが前者でBF16、後者でFP32となった。64成分中63成分に差があった。

3シード、長さ32と1024の連続位置で比較。元の周波数を戻すと出力が完全一致した。比較対象はTransformersのLlama実装で、RoFormerの実験結果は再評価していない。[既報 #49288](https://github.com/huggingface/transformers/issues/49288)

## 検証資料

[rope.py](rope.py) · [rope.log](rope.log)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
