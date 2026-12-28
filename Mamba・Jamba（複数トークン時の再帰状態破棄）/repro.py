"""Finding F3: transformers Mamba (v1) drops the cached recurrent state on any multi-token
forward with a cache.

modeling_mamba.py:175 `mamba_selective_scan(...)` has NO `initial_state` parameter, and its
recurrent branch hard-codes a zero initial state:
    # "Initial hidden state" is not supported by the kernel path, so use
    # the same zero initialization as the kernel
    ssm_state = torch.zeros(...)
The mixer only reads `recurrent_state` in the `seq_len == 1` branch
(modeling_mamba.py:455-470). So a cached forward of seq_len>=2 recomputes the SSM from zero,
silently discarding all context, while conv_state IS still used -> partial context.
"""
import sys, os, inspect
sys.path.insert(0, os.path.dirname(__file__))
from harness import *  # noqa
import torch
from transformers import MambaConfig, MambaForCausalLM, DynamicCache
from transformers.models.mamba.modeling_mamba import mamba_selective_scan

print("mamba_selective_scan params:", list(inspect.signature(mamba_selective_scan).parameters))
print("has 'initial_state':", "initial_state" in inspect.signature(mamba_selective_scan).parameters)
assert "initial_state" not in inspect.signature(mamba_selective_scan).parameters

V = 64
torch.manual_seed(0)
m = MambaForCausalLM(MambaConfig(
    vocab_size=V, hidden_size=32, state_size=8, num_hidden_layers=2, expand=2, conv_kernel=4)).eval()
ids = torch.randint(0, V, (1, 13))

ref = logits_full(m, ids)


@torch.no_grad()
def run(prefill, steps):
    c = make_cache(m)
    outs = []
    o = m(input_ids=ids[:, :prefill], cache=c)
    outs.append(o.logits)
    c = o.cache
    t = prefill
    while t < ids.shape[1]:
        e = min(t + steps, ids.shape[1])
        o = m(input_ids=ids[:, t:e], cache=c)
        outs.append(o.logits)
        c = o.cache
        t = e
    return torch.cat(outs, 1).double()


print("\n=== 1-token decode (works) ===")
assert report("  prefill 12 + 1 tok ", run(12, 1), ref) < 1e-5
print("\n=== multi-token forwards with a cache (state discarded) ===")
for pre, st in [(12, 2), (11, 3), (9, 2), (9, 3)]:
    got = run(pre, st)
    mx = report(f"  prefill {pre} + {st} tok", got, ref)
    print("     per-pos diff:", per_pos(got, ref)[max(0, pre - 1):])
    # 13 tokens: (12, 2) leaves a single new token, so it matches.
    assert mx < 1e-5 if pre == 12 else mx > 1e-4

# show the effect is 'context forgotten': first token of a multi-token chunk
print("\n=== the first token of a warm multi-token chunk ===")
g2 = run(9, 2)
g1 = run(9, 1)
print("  pos 9 : 1-tok decode diff   =", abs(g1[0, 9] - ref[0, 9]).max().item())
print("  pos 9 : 2-tok chunk  diff   =", abs(g2[0, 9] - ref[0, 9]).max().item())
print("  => same position, only difference is whether the chunk was 1 or 2 tokens long")
