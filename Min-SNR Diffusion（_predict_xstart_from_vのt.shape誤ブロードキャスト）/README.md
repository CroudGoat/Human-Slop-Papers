# Min-SNR Diffusion（`_predict_xstart_from_v` の `t.shape` 誤ブロードキャスト）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`_predict_xstart_from_v` が `x_t.shape` ではなく `t.shape` でブロードキャストし、`B != W` でクラッシュ、`B == W` でサイレント誤計算を起こす。**

[参照実装](https://github.com/TiankaiHang/Min-SNR-Diffusion-Training/blob/5189997d6bbde5a1301bcf31a54d2b3589f7309c/guided_diffusion/gaussian_diffusion.py#L393-L398) · [一覧](../README.md)

`TiankaiHang/Min-SNR-Diffusion-Training`（commit `5189997d`）の `guided_diffusion/gaussian_diffusion.py:396-397` は、直前の390行（`_predict_xstart_from_eps`）と異なり `_extract_into_tensor(..., t, t.shape)` を呼んでいる。

- `B=2, 64×64`: `RuntimeError: The size of tensor a (2) must match tensor b (64) at non-singleton dimension 3`
- `B=4, 4×4`: エラーなく通過し、サンプル `0` の列 `j` が `α[t_0]` ではなく `α[t_j]` を乗算する（seed 0 のフル式テストで `x_t.shape` 版との最大絶対差 **`1.889433`**）。

調査時点で該当 issue は未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
