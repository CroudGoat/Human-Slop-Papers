# Human-Slop-Papers

AI論文の数式や公開実装を、手計算できる小さな入力で検証する日本語ノート。対象は個々の主張とコードで、著者の意図や研究不正については判断しない。

## どこから読むか

**[Switch Transformer の4トークンの反例](notes/moe.md#switch)** から読むと、負荷分散のために最小化する量と、実際の割り当ての違いがわかる。

### MoE の負荷分散

- [Switch Transformers](notes/moe.md#switch) — 均等配分が大域最小という説明への反例。
- [Loss-Free Balancing](notes/moe.md#loss-free) — 2回の更新で元に戻り、各バッチでは偏りが続く条件。
- [DeepSeek-V3](notes/moe.md#v3) — 補助損失が数える割り当てと実際の配送先が異なる例。

### Attention と学習目的

- [Differential Transformer](notes/training.md#diff) — GQAで鍵を複製する順序と差分ペアの対応。
- [ORPO](notes/training.md#orpo) — 右パディングだけで選好スコアの順序が逆転する例。
- [DeepScaleR / verl](notes/training.md#grpo) — 同じ応答をどう分けるかで勾配の符号が変わる条件。

## 検算

Python 3.10以降の標準ライブラリだけで、[6件の計算](verify.py)を再実行できる。リポジトリ直下で実行する。

```sh
python3 verify.py > actual.txt && diff -u expected.txt actual.txt
```

差分がなければ[保存した出力](expected.txt)と一致。各例は探索的な数式検算またはコードの一部を抜き出した等価計算。上流の学習処理は実行しない。実モデルでの発生頻度、性能への影響、発見の新規性は未評価。既報へのリンクは確認できた範囲で添えた。
