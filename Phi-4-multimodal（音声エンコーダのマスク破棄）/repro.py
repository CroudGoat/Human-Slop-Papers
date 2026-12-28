"""Repro: phi4_multimodal audio encoder throws its boolean mask away.

modeling_phi4_multimodal.py:1029
    relative_attention_bias = self.relative_attention_bias_layer(hidden_states)
    attention_mask = hs_mask.unsqueeze(1) + relative_attention_bias
hs_mask is bool (True = allowed). `bool + float` upcasts: allowed keys +1.0, disallowed keys +0.0
plus the relative bias. No -inf / finfo.min is ever written, and the eager attention only does
`attn_weights + attention_mask` (line 1177). The +1.0 offset is per-key, so softmax does not
cancel it: a "masked" key is only down-weighted by e^-1 ~ 0.37 instead of being removed.

microsoft/Phi-4-multimodal-instruct (the reference this port is based on) does
    attention_mask = hs_mask.unsqueeze(1) + relative_attention_bias
    attention_mask = attention_mask.masked_fill(~hs_mask.unsqueeze(1), torch.finfo(dtype).min)

Verified consequences:
  1. attention mass on disallowed keys (should be exactly 0.0)
  2. batch padding / cross-sample leakage: changing only padded frames changes valid-frame output
  3. streaming chunk mask inert: frames outside the allowed chunk window change the current frame
  4. backward: gradients flow into padded frames instead of being exactly zero
"""
import os, warnings
import torch

os.environ["CUDA_VISIBLE_DEVICES"] = ""
warnings.filterwarnings("ignore")
from transformers.models.phi4_multimodal.configuration_phi4_multimodal import Phi4MultimodalAudioConfig
from transformers.models.phi4_multimodal.modeling_phi4_multimodal import Phi4MultimodalAudioModel


def build(seed=0, chunk_size=4, left_chunk=1):
    torch.manual_seed(seed)
    cfg = Phi4MultimodalAudioConfig(
        hidden_size=16, intermediate_size=32, num_blocks=1, num_attention_heads=2,
        chunk_size=chunk_size, left_chunk=left_chunk, dropout_rate=0.0, ext_pw_out_channel=16,
        depthwise_separable_out_channel=16, depthwise_multiplier=1, kernel_size=3,
        input_size=8, conv_glu_type="swish", time_reduction=8, bias_max_distance=32,
        bias_symmetric=False, nemo_activation="relu", nemo_conv_channels=4, downsample_rate=1,
    )
    cfg._attn_implementation = "eager"
    return Phi4MultimodalAudioModel(cfg).eval().double(), cfg


if __name__ == "__main__":
    print("=== 1. attention mass landing on disallowed keys ===")
    for seed in [0, 1, 2]:
        m, cfg = build(seed)
        x = torch.randn(1, 128, 8, dtype=torch.float64)
        am = torch.zeros(1, 128, dtype=torch.long)
        am[:, :64] = 1                                     # 64 valid raw frames, 64 padded
        with torch.no_grad():
            hs, hs_mask, _ = m.forward_embeddings(m.encoder_embedding(x), am)
            rel = m.relative_attention_bias_layer(hs)
            buggy = (hs_mask.unsqueeze(1) + rel)[0, 0, 0]
            allowed = hs_mask[0, 0]
            correct = (hs_mask.unsqueeze(1) + rel)[0, 0, 0].masked_fill(~allowed, float("-inf"))
            w_bug = torch.softmax(buggy, -1)
            w_ok = torch.softmax(correct, -1)
        print(f"  seed={seed} T_sub={hs.shape[1]} allowed={int(allowed.sum())}/{allowed.numel()}"
              f" | mass_on_disallowed buggy={w_bug[~allowed].sum().item():.4f}"
              f" correct={w_ok[~allowed].sum().item():.4f}"
              f" | max_single_pad_weight={w_bug[~allowed].max().item():.4f}")
        assert w_bug[~allowed].sum().item() > 0.5 and w_ok[~allowed].sum().item() == 0.0

    print("\n=== 2. batch padding leakage into valid frames ===")
    for seed in [0, 1, 2]:
        m, cfg = build(seed)
        B, T = 2, 512
        x = torch.randn(B, T, 8, dtype=torch.float64)
        am = torch.zeros(B, T, dtype=torch.long)
        am[0, :256] = 1
        am[1, :512] = 1
        with torch.no_grad():
            base = m(x, am)
        x2 = x.clone()
        x2[0, 384:] = torch.randn_like(x2[0, 384:]) * 50.0   # only explicitly padded frames
        with torch.no_grad():
            pert = m(x2, am)
        n_valid = (256 // 8) - 1                              # subsampled valid frames of item 0
        d0 = (base[0, :n_valid] - pert[0, :n_valid]).abs().max().item()
        d1 = (base[1, 32:64] - pert[1, 32:64]).abs().max().item()
        scale = base.abs().max().item()
        print(f"  seed={seed}: max|d| valid frames item0={d0:.3e} item1={d1:.3e} "
              f"output_scale={scale:.3e} ratio_item0={d0 / scale:.3f}")
        assert d0 / scale > 1.0

    print("\n=== 3. streaming chunk mask is inert (lookahead past the window) ===")
    for seed in [0, 1, 2]:
        m, cfg = build(seed, chunk_size=4, left_chunk=1)
        T = 512
        x = torch.randn(1, T, 8, dtype=torch.float64)
        am = torch.ones(1, T, dtype=torch.long)
        with torch.no_grad():
            base = m(x, am)
            hs, hs_mask, _ = m.forward_embeddings(m.encoder_embedding(x), am)
        win = hs_mask[0, 0]
        future = [j for j in range(hs.shape[1]) if not win[j]]
        print(f"  seed={seed} T_sub={hs.shape[1]} frame0 allowed={int(win.sum())} "
              f"first_disallowed={future[0]}")
        x2 = x.clone()
        raw = future[0] * 8
        x2[0, raw: raw + 8] += 5.0                            # touch one disallowed future frame
        with torch.no_grad():
            pert = m(x2, am)
        print(f"        |d| on frame 0 = {(base[0, 0] - pert[0, 0]).abs().max().item():.3e} "
              f"(correct value: 0), output scale {base.abs().max().item():.3e}")

    print("\n=== 4. backward: gradients on padded frames must be exactly 0 ===")
    for seed in [0, 1]:
        m, cfg = build(seed)
        B, T = 2, 512
        x = torch.randn(B, T, 8, dtype=torch.float64, requires_grad=True)
        am = torch.zeros(B, T, dtype=torch.long)
        am[0, :256] = 1
        am[1, :512] = 1
        # `out.sum()` is a degenerate loss here (layernorm output sums to ~0), use a random projection
        w = torch.randn_like(m(x, am))
        m(x, am).mul(w).sum().backward()
        g = x.grad
        g_pad = g[0, 384:].abs().sum().item()
        g_valid = g[0, :256].abs().sum().item()
        print(f"  seed={seed}: |grad| padded frames={g_pad:.6e} valid frames={g_valid:.6e} "
              f"ratio={g_pad / max(g_valid, 1e-30):.4f}")
