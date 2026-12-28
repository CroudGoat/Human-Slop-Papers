# Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer

**全位置を隠した行でマスク対象の値が出力に影響する。**

[実装の境界条件の参照元](https://arxiv.org/abs/1910.10683) · [一覧](../README.md)

[t5-small](https://huggingface.co/google-t5/t5-small/tree/df1b051c49625cf57a3d0d8d3863ed4d13564fe4)で入力を[1,2,3]から[1,9,12]に変えた。マスク[0,0,0]ではeagerとSDPAの両方で先頭出力の最大ロジット差が約17.1。eagerの先頭ヘッドの注意は均等だった。

[1,0,0]なら差はゼロ。SDPAで全要素が有限最小値の行を負の無限大に置き換えた対照でも差は消えた。全位置を隠したsoftmaxには通常の確率分布としての一意な答えがない。通常のパディング全般には適用できない。

モデルのconfig.jsonとmodel.safetensorsを同じ場所に用意し、pretrained.py と control.py を別プロセスで実行する。

## 検証資料

[pretrained.py](pretrained.py) · [results.jsonl](results.jsonl) · [control.py](control.py) · [control.jsonl](control.jsonl)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
