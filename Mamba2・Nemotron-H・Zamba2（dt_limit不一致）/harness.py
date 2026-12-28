"""Shared helpers: full-sequence vs cached-decode equivalence probes for SSM / linear-attn models.

NOTE on the API: in transformers 5.24.1 these models take `cache=`, NOT `past_key_values=`.
`Mamba2ForCausalLM.forward` (and siblings) have no `deprecate_kwarg` for the old name, so
`past_key_values=` lands in `**kwargs` and is silently dropped -> stateless, wrong generations.
"""
import torch

torch.manual_seed(0)
from transformers import DynamicCache  # noqa: E402


def fresh(seed=0):
    torch.manual_seed(seed)


def make_cache(model):
    """Cache with correctly typed linear-attention layers (needs config)."""
    return DynamicCache(config=model.config)


@torch.no_grad()
def logits_full(model, ids):
    return model(input_ids=ids).logits.double()


@torch.no_grad()
def logits_cached(model, ids, prefill_len=None, steps=1):
    """Prefill then decode in groups of `steps` tokens. Returns float64 logits, aligned with ids."""
    if prefill_len is None:
        prefill_len = ids.shape[1]
    cache = make_cache(model)
    outs = []
    out = model(input_ids=ids[:, :prefill_len], cache=cache)
    outs.append(out.logits)
    cache = out.cache if out.cache is not None else cache
    t = prefill_len
    while t < ids.shape[1]:
        end = min(t + steps, ids.shape[1])
        out = model(input_ids=ids[:, t:end], cache=cache)
        outs.append(out.logits)
        cache = out.cache if out.cache is not None else cache
        t = end
    return torch.cat(outs, dim=1).double()


@torch.no_grad()
def logits_chunked_prefill(model, ids, chunk):
    cache = make_cache(model)
    outs = []
    pos = 0
    while pos < ids.shape[1]:
        end = min(pos + chunk, ids.shape[1])
        out = model(input_ids=ids[:, pos:end], cache=cache)
        outs.append(out.logits)
        cache = out.cache if out.cache is not None else cache
        pos = end
    return torch.cat(outs, dim=1).double()


def report(name, got, ref):
    d = (got - ref).abs()
    mx = d.max().item()
    scale = ref.abs().max().item()
    flat = d.reshape(-1)
    idx = int(flat.argmax())
    where, rem = [], idx
    for dim in reversed(d.shape):
        where.append(rem % dim)
        rem //= dim
    where = tuple(reversed(where))
    print(f"{name}: max_abs_diff={mx:.6e} (|ref|max={scale:.4e}, rel={mx / max(scale, 1e-30):.3e}) worst={where}")
    return mx


def per_pos(got, ref):
    return [round(float(v), 6) for v in (got - ref)[0].flatten(1).max(-1).values]
