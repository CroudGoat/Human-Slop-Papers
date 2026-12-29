# BitNet GPU（`wqkv` `weight_scale` の3等分インデックス誤り）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**CUDAカーネルが `wqkv`（2560/640/640行）を1280行ずつ3等分してスケールを参照し、1920/3840行で誤ったスケールを掛ける。**

[カーネル定義](https://github.com/microsoft/BitNet/blob/0b341e582afbf9e1011f24744b554c96a3477eb5/gpu/bitnet_kernels/bitnet_kernels.h#L79-L82) · [呼び出し元](https://github.com/microsoft/BitNet/blob/0b341e582afbf9e1011f24744b554c96a3477eb5/gpu/bitnet_kernels/bitnet_kernels.cu#L4-L5) · [変換処理](https://github.com/microsoft/BitNet/blob/0b341e582afbf9e1011f24744b554c96a3477eb5/gpu/convert_checkpoint.py#L42-L52) · [一覧](../README.md)

`microsoft/BitNet`（commit `0b341e58`）の `convert_checkpoint.py:42-50` は `wqkv` を Q（2560行）・K（640行）・V（640行）の順で連結し、`wqkv_scale = [s_q, s_k, s_v, 0]` を保存する。しかし `bitnet_kernels.h:80` は `ws_idx = out_idx / (N / ws_num)`（`3840 / 3 = 1280`）で均等分割する。

実モデル `layer-0` スケール（`q=1.21875, k=1.796875, v=2.296875`）での影響：

- 誤スケール行数: **1920 / 3840 行**（行 `1280..3199`）
- Q後半（`1280..2559`）が `s_k` を参照（比 **`1.474359`**）
- K全行（`2560..3199`）が `s_v` を参照（比 **`1.278261`**）
- `ws[3] = 0` は未使用。`gpu/test.py` は `ws = ones(6)` を使うためこの誤りを検出できない。

調査時点で該当 issue は未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/BitNetWQKVIndex.lean)
