# PyTorch RMSNorm

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**FP32・BF16の二乗和オーバーフローで、出力と勾配が警告なしにゼロになる。**

[実装の参照元](https://docs.pytorch.org/docs/stable/generated/torch.nn.RMSNorm.html) · [一覧](../README.md)

CPU上のPyTorch 2.15.0（`torch.rms_norm` / `nn.RMSNorm`）では、要素数Cと入力二乗の積がFP32上限（約3.4e38）を超えると、`rsqrt(inf) = 0` により出力が厳密に `0.0` になる。`C=16` では `|x|=1.0e18` で `9.999999e-01` だが、`1.8e19` と `2.0e19` では NaN も警告も出ず `0.0` に落ち、逆伝播の勾配最大値も `0.0` になる。

同一のFP32入力で `nn.LayerNorm` は有限値を保つ。`eps` の有無に依存せず、BF16でも内部FP32累積のため同じ機構が働く。既存の[RMSNorm（固定ε）](../Root%20Mean%20Square%20Layer%20Normalization/)とは別の現象。調査時点でPyTorch本体の該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
