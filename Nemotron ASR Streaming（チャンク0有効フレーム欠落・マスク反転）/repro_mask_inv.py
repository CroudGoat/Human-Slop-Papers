"""Repro: nemotron_asr_streaming / parakeet invert an *additive* (0/-inf) eager mask with logical_not().

Eager attention masks in transformers 5.x are float additive (0 = keep, -inf = drop), see
masking_utils.eager_mask -> "The masks for eager attention are simply boolean mask from sdpa,
casted to 0 and -inf". `attention_mask.logical_not()` therefore keeps exactly the *dropped*
entries and -inf's every allowed entry -> whole row -inf -> softmax -> NaN.
"""
import os, torch, warnings
os.environ["CUDA_VISIBLE_DEVICES"] = ""
warnings.filterwarnings("ignore")
from transformers.masking_utils import create_bidirectional_mask
from transformers.cache_utils import DynamicCache

from transformers.models.nemotron_asr_streaming.configuration_nemotron_asr_streaming import (
    NemotronAsrStreamingEncoderConfig,
)
from transformers.models.nemotron_asr_streaming.modeling_nemotron_asr_streaming import (
    NemotronAsrStreamingEncoder,
    chunked_limited_mask_function,
)
from transformers.models.parakeet.configuration_parakeet import ParakeetEncoderConfig
from transformers.models.parakeet.modeling_parakeet import ParakeetEncoder


def make_cfg(impl, seed=0, hidden=16, heads=2):
    torch.manual_seed(seed)
    cfg = NemotronAsrStreamingEncoderConfig(
        hidden_size=hidden, num_hidden_layers=1, num_attention_heads=heads,
        intermediate_size=hidden * 2, conv_kernel_size=3, subsampling_factor=8,
        subsampling_conv_channels=4, num_mel_bins=8, subsampling_conv_kernel_size=3,
        subsampling_conv_stride=2, dropout=0.0, layerdrop=0.0, activation_dropout=0.0,
        attention_dropout=0.0, max_position_embeddings=500, sliding_window=71,
        default_num_lookahead_tokens=13,
    )
    cfg._attn_implementation = impl
    return cfg


def make_parakeet(impl, seed=0):
    torch.manual_seed(seed)
    cfg = ParakeetEncoderConfig(
        hidden_size=16, num_hidden_layers=1, num_attention_heads=2, intermediate_size=32,
        conv_kernel_size=3, subsampling_factor=8, subsampling_conv_channels=4,
        num_mel_bins=8, subsampling_conv_kernel_size=3, subsampling_conv_stride=2,
        dropout=0.0, layerdrop=0.0, activation_dropout=0.0, attention_dropout=0.0,
        max_position_embeddings=500,
    )
    cfg._attn_implementation = impl
    return cfg


def mask_report(cfg, T, lookahead=None):
    h = torch.randn(1, T, cfg.hidden_size, dtype=torch.float64)
    kw = {}
    if lookahead is not None:
        kw["and_mask_function"] = chunked_limited_mask_function(69, lookahead)
    m = create_bidirectional_mask(
        config=cfg, inputs_embeds=h, attention_mask=torch.ones(1, T, dtype=torch.long),
        cache=DynamicCache(config=cfg), position_ids=torch.arange(T).unsqueeze(0), **kw,
    )
    return m


if __name__ == "__main__":
    print("--- what dtype does the mask builder hand to attention? ---")
    for impl in ["eager", "sdpa"]:
        cfg = make_cfg(impl)
        m = mask_report(cfg, 7, lookahead=13)
        print(f"  {impl:5s} mask dtype={m.dtype} unique={torch.unique(m).tolist()[:4]} "
              f"allowed_fraction={(m == 0).float().mean().item():.3f}")
        # logical_not inverts: fraction of entries the model will mask
        masked = m.logical_not()
        print(f"        after logical_not -> masked fraction={masked.float().mean().item():.3f} "
              f"(should be {(m < 0).float().mean().item():.3f})")
        assert masked.float().mean().item() == (1.0 if impl == "eager" else 0.0)

    print("\n--- end-to-end encoder output ---")
    for impl in ["eager", "sdpa"]:
        for seed in [0, 1]:
            cfg = make_cfg(impl, seed)
            m = NemotronAsrStreamingEncoder(cfg).eval().double()
            for T in [49, 105]:
                x = torch.randn(1, T, 8, dtype=torch.float64)
                out = m(x, attention_mask=torch.ones(1, T, dtype=torch.long), use_cache=False,
                        num_lookahead_tokens=13)
                h = out.last_hidden_state
                print(f"  seed={seed} impl={impl:5s} T={T}: frames={h.shape[1]} "
                      f"nan_frames={torch.isnan(h).any(-1).sum().item()} "
                      f"all_nan={bool(torch.isnan(h).all())}")
                assert bool(torch.isnan(h).all()) == (impl == "eager")
                assert impl == "eager" or not torch.isnan(h).any()

    print("\n--- sibling parakeet encoder (same logical_not pattern, line 324) ---")
    for impl in ["eager", "sdpa"]:
        cfg = make_parakeet(impl)
        try:
            m = ParakeetEncoder(cfg).eval().double()
            x = torch.randn(1, 49, 8, dtype=torch.float64)
            out = m(x, attention_mask=torch.ones(1, 49, dtype=torch.long))
            h = out.last_hidden_state
            print(f"  parakeet impl={impl:5s}: frames={h.shape[1]} "
                  f"nan_frames={torch.isnan(h).any(-1).sum().item()} all_nan={bool(torch.isnan(h).all())}")
        except Exception as exc:  # noqa: BLE001
            print(f"  parakeet impl={impl:5s}: ERROR {type(exc).__name__}: {exc}")

    print("\n--- backward: does the NaN also destroy gradients? ---")
    for impl in ["eager", "sdpa"]:
        cfg = make_cfg(impl)
        m = NemotronAsrStreamingEncoder(cfg).double()
        x = torch.randn(1, 49, 8, dtype=torch.float64, requires_grad=True)
        out = m(x, attention_mask=torch.ones(1, 49, dtype=torch.long), use_cache=False,
                num_lookahead_tokens=13)
        out.last_hidden_state.sum().backward()
        g = x.grad
        print(f"  impl={impl:5s} grad nan_frac={(torch.isnan(g).float().mean().item()):.3f} "
              f"grad_norm={g.norm().item():.3e}")
