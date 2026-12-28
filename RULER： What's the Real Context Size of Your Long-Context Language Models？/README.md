# RULER: What's the Real Context Size of Your Long-Context Language Models?

**一部の頻度課題は単語を数えずに位置だけで解ける。**

[課題生成の参照元](https://arxiv.org/abs/2404.06654) · [一覧](../README.md)

[生成器](https://github.com/NVIDIA/RULER/tree/db43f92ff634bbce1c33d1fb15858aec4bba509a/scripts/data/synthetic)に対応するシャッフル順をseed 42で復元する。CWEは並べ替え前の先頭10個、FWEは70%、80%、85%位置の単語を読む。質問文から頻度は計算しない。

[4096版](https://huggingface.co/datasets/SaylorTwift/RULER-4096/tree/d2f1acca2d1c4639cf9fbfbea06ccad664e092bd/data)で探索後、同じ処理を[8192版](https://huggingface.co/datasets/SaylorTwift/RULER-8192-llama-3.1-tokenizer-chat-template/tree/21b6b4ed53d9002848c9d3971074a762fc763755/data)に適用。両版ともCWE、FWEそれぞれ500行で参照集合と一致した。対照は復元側だけseed 43に変更。別の抽出規則を試した4096版のniah_multikey_1では500行とも集合不一致だった。

第三者配布の固定データに限る。2版の独立性や実モデルの利用は確認していない。DuckDBが必要。[採点関数](https://github.com/NVIDIA/RULER/blob/db43f92ff634bbce1c33d1fb15858aec4bba509a/scripts/eval/synthetic/constants.py)をscoring.txtとして各版のparquetと同じ場所に置き、版ごとにaudit.pyを実行。記録は順に部分文字列スコア、集合一致、対照スコアを含む。

## 検証資料

[audit.py](audit.py)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
