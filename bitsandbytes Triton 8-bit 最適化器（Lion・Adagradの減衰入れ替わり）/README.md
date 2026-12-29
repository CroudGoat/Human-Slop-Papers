# bitsandbytes Triton 8-bit 最適化器

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`OPTIMIZER_ID == 2` の誤記により、LionとAdagradの重み減衰が入れ替わる。**

[対象コード](https://github.com/bitsandbytes-foundation/bitsandbytes/blob/43bbf8bdef94f0120dba1a7180fd4baa9e077f04/bitsandbytes/backends/triton/kernels_optim.py#L948-L953) · [CUDA参照](https://github.com/bitsandbytes-foundation/bitsandbytes/blob/43bbf8bdef94f0120dba1a7180fd4baa9e077f04/csrc/kernels.cu#L1216-L1225) · [関連 #1992](https://github.com/bitsandbytes-foundation/bitsandbytes/issues/1992) · [一覧](../README.md)

`kernels_optim.py`（commit `43bbf8b`）では `ADAGRAD = 2`、`LION = 4` と定義されているが、8-bit blockwise Tritonカーネルの949行目は `# LION` のコメント付きで `OPTIMIZER_ID == 2` を判定している。

結果として Lion には coupled（L2）減衰、Adagrad には decoupled 減衰が適用される。`p0=0.05, g0=-0.004, lr=1e-3, wd=0.1` の最小反例では、Lionの更新が参照 `+9.95e-4` に対して `-1.00e-3` と反転する。別途 `TRITON_INTERPRET=1` による実カーネル実行でも 512/512 座標の反転、10ステップで相対 `6.6%` の乖離を確認した。

既報 #1992（closed）は32-bit経路の修正に留まり、8-bit Tritonカーネル側の Adagrad 入れ替わりは調査時点で未報告。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/BitsAndBytesOptID.lean)
