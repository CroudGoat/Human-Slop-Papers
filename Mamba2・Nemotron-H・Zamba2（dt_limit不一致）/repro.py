"""Finding F1: mamba2 / nemotron_h / zamba2 single-token decode ignores `dt_limit`.

Pinned: modeling_mamba2.py:275 clamps dt (chunk path); modeling_mamba2.py:196
`mamba2_selective_state_update` has no dt_limit arg; mixer passes dt_limit only to the
chunk path (modeling_mamba2.py:590) and never to the single-token path (:565).
nemotron_h/modeling_nemotron_h.py:415 and zamba2/modeling_zamba2.py:670 set
time_step_limit = (config.time_step_min, inf) -> a finite LOWER bound that binds in practice.
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from harness import *  # noqa
from transformers import Mamba2Config, Mamba2ForCausalLM

ids = torch.randint(0, 20, (1, 14))


def build(limit, **kw):
    cfg = Mamba2Config(
        vocab_size=20, hidden_size=32, num_hidden_layers=2, intermediate_size=32,
        num_heads=8, head_dim=8, n_groups=2, ssm_state_size=8, conv_kernel=4,
        chunk_size=4, max_position_embeddings=64, time_step_limit=limit, **kw,
    )
    torch.manual_seed(0)
    return Mamba2ForCausalLM(cfg).eval()


for limit in [(0.0, float("inf")), (0.001, float("inf")), (0.5, float("inf"))]:
    m = build(limit)
    ref = logits_full(m, ids)
    got = logits_cached(m, ids, prefill_len=13)  # 13 prefill + 1 decode
    print(f"\n== time_step_limit={limit} : 13 prefill + 1 decode ==")
    gap = report("  prefill+decode vs full", got, ref)
    print("  per-pos:", per_pos(got, ref)[-4:])
    assert gap > 1e-2 if limit[0] == 0.5 else gap < 1e-5
