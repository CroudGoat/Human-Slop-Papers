# BitNet（`weight_scale` 逆量子化方向の反転）

**HF `transformers` の既定 `BitLinear` と `microsoft/BitNet` の GGUF F16/F32 変換器が、`weight_scale` を乗算ではなく除算している。**

[HF参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/integrations/bitnet.py#L180-L197) · [GGUF変換器](https://github.com/microsoft/BitNet/blob/0b341e582afbf9e1011f24744b554c96a3477eb5/utils/convert-hf-to-gguf-bitnet.py#L800-L808) · [一覧](../README.md)

`microsoft/bitnet-b1.58-2B-4T`（`layer-0 q_proj.weight_scale = 1.21875`）は `bf16` 重みの absmean（`1.218850`）であり、逆量子化では ternary `{-1, 0, 1}` に `weight_scale` を**掛ける**。`AutoBitLinear`（`bitnet.py:281`）と GPU カーネル（`bitnet_kernels.h:82`）は乗算する一方、以下は除算している：

- `transformers` 5.24.1 の `BitLinear.post_quant_process`（`bitnet.py:182`、既定 `linear_class="bitlinear"`）
- `microsoft/BitNet@0b341e58` の `utils/convert-hf-to-gguf-bitnet.py:807, 1108`（F16/F32出力時）

最小反例（`s = 2.0`）では、`AutoBitLinear` 出力 `[1.007874, -2.992126]` に対し `BitLinear` は `[0.251969, -0.748031]`（厳密に **`0.25 = 1/s²`**）。調査時点で該当 issue は未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
