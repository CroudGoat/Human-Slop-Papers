# PyTorch F.cosine_similarity（FP16既定epsアンダーフローによるNaN崩壊）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**既定 `eps=1e-8` が FP16 で `0.0` に丸まり、ゼロベクトル入力で順伝播・逆伝播ともに `NaN` になる。**

[実装の参照元](https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.cosine_similarity.html) · [一覧](../README.md)

PyTorch 2.15.0 の `F.cosine_similarity` はゼロ除算防止のため `eps=1e-8` を既定値としているが、FP16 の最小正非正規化数は `5.96e-8` であるため、`eps=1e-8` は FP16 にキャストされた時点で **`0.0` にアンダーフロー**する。

- **FP16 既定 (`eps=1e-8`)**: ゼロベクトル入力に対して `0 / 0` が発生し、順伝播出力が **`nan`**、逆伝播勾配もすべて **`nan`** になる。
- **対照**: FP16 で `eps=1e-4` を明示した場合、および FP32 既定 (`eps=1e-8`) では順伝播は `0.0`、逆伝播も `NaN` なしで有限に保たれる。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
