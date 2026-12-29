# PyTorch Wishart rsample（特異性フラグ反転と逆伝播クラッシュ）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`is_singular = self.support.check(sample)` の真偽反転により正常サンプルを再抽選し、`has_rsample=True` なのに逆伝播が常時 `RuntimeError` でクラッシュする。**

[実装の参照元](https://docs.pytorch.org/docs/stable/distributions.html#wishart) · [一覧](../README.md)

PyTorch 2.15.0 の `torch/distributions/wishart.py` は `has_rsample = True`（68行）を宣言しているが、デフォルトの `rsample()` からの逆伝播が**常に `RuntimeError` で失敗する**。

- **270行の論理反転**: `is_singular = self.support.check(sample)` は `True = 正定値（正常）` を返すにもかかわらず、以後の分岐（286/291/296/298行）が「`True = 特異`」として処理する。その結果、64/64すべてが正定値でも `"Singular sample detected"` 警告が出て正常サンプルが最大10回破棄・再抽選される。
- **291/296行の autograd 破壊**: `sample[is_singular] = sample_new` に続けて `is_singular[is_singular.clone()] = is_singular_new` が `index_put` 逆伝播の保存マスクを in-place 書き換えし、`torch.autograd.grad` がバージョン不整合 `RuntimeError` でクラッシュする。
- **対照**: `max_try_correction=0` で補正ループをバイパスすると逆伝播は正常に完了し、50,000サンプルのモンテカルロ推定で `1.0002`（解析解 $\partial \mathbb{E}[W_{00}]/\partial \mathrm{df} = 1.0000$）となる。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
