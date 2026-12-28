# LongBench: A Bilingual, Multitask Benchmark for Long Context Understanding

**正解そのものを渡してもコード採点がゼロになる。**

[採点器の参照元](https://arxiv.org/abs/2308.14508) · [一覧](../README.md)

[固定版の採点器](https://github.com/THUDM/LongBench/blob/2e00731f8d0bff23dc4325161044d0ed8af94c1e/LongBench/metrics.py#L80-L87)は、予測のうち #、//、バッククォートを含む行を飛ばす。文字列や演算子として使われていても対象になる。参照解は同じ処理を受けない。

[配布データ](https://huggingface.co/datasets/THUDM/LongBench/resolve/main/data.zip)の参照解をそのまま予測に使った。ゼロ点はLCCで500行中5行、RepoBench-Pで500行中8行、各E版で300行中8行と3行。分割間で重複しうる。掲載モデルの順位への影響は未検証。

metrics.py を metrics.txt として data.zip と同じ場所に置き、fuzzywuzzy 0.18.0で verify.py を実行する。保存したCSVは問題文とコードを除いた行別記録。

## 検証資料

[verify.py](verify.py)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
