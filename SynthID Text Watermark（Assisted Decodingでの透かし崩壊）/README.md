# SynthID Text Watermark（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**assisted decoding の棄却ドラフトが状態付き透かし履歴を汚染し、生成出力と一致しない n-gram 文脈へずれる。**

[既報 #50051](https://github.com/huggingface/transformers/issues/50051) · [一覧](../README.md)

Transformers 5.24.1 の `SynthIDTextWatermarkLogitsProcessor` は呼び出し毎に n-gram 文脈履歴を進めるが、assisted decoding ではドラフト検証と候補生成が同じインスタンスを共有する。最小再現（6トークン生成）で通常デコードは `num_calls=6`（最終文脈 `[20, 10, 26, 18]`）に対し、assisted では `num_calls=13`（最終文脈 `[19, 19, 8, 23]` は出力 `[30, 6, 19, 8, 23, 23]` に現れない並び）となる。

既報 issue #50051（closed、5.24.1時点では未ガード）。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
