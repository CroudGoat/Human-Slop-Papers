"""E2E: StaticCache sliding-window rollback crossing the window-fill boundary leaks
rolled-back (future) tokens into attention via the public forward API.
Model: tiny Gemma3 (all sliding layers), sliding_window == max_cache_len (croppable)."""
import torch
from transformers import Gemma3ForCausalLM, Gemma3TextConfig, StaticCache, DynamicCache
from transformers.cache_utils import StaticSlidingWindowLayer

torch.manual_seed(0)
W = 8
cfg = Gemma3TextConfig(
    vocab_size=128,
    hidden_size=32,
    intermediate_size=64,
    num_hidden_layers=2,
    num_attention_heads=4,
    num_key_value_heads=1,
    head_dim=8,
    max_position_embeddings=64,
    sliding_window=W,
    layer_types=["sliding_attention", "sliding_attention"],
    _attn_implementation="eager",
)
model = Gemma3ForCausalLM(cfg).eval()

ids = torch.randint(0, 100, (1, 10))
ids[:, 5:10] = torch.arange(50, 55)  # make later tokens identifiable

# Reference: full forward on first 8 tokens (state after accepting 8, no speculation)
with torch.no_grad():
    ref = model(input_ids=ids[:, :8]).logits[0, -1]

# StaticCache path: prefill 5, append 5 (draft, crosses window fill), rollback 3, verify 1
cache = StaticCache(config=cfg, max_cache_len=W)
assert all(isinstance(l, StaticSlidingWindowLayer) for l in cache.layers)
assert cache.is_croppable, "expected croppable StaticCache"

with torch.no_grad():
    out_a = model(input_ids=ids[:, :5], cache=cache, use_cache=True)
    out_b = model(input_ids=ids[:, 5:10], cache=cache, use_cache=True)  # draft: cum 5 -> 10, window filled
    cache.crop(-3)  # rollback 3 rejected draft tokens: cum 10 -> 7 (crosses fill boundary)
    layer = cache.layers[0]
    print(f"after crop: cum_int={layer.cumulative_length_int} tensor={layer.cumulative_length.item()}")
    assert (layer.cumulative_length_int, layer.cumulative_length.item()) == (7, 2)
    out_c = model(input_ids=ids[:, 7:8], cache=cache, use_cache=True)  # verify token at position 7

logit_gap = (out_c.logits[0, -1] - ref).abs().max().item()
print(f"max |logit gap| StaticCache-rollback vs full forward: {logit_gap:.6f}")

# control 1: same schedule with DynamicCache (record_past activated like generate does)
cache_dyn = DynamicCache(config=cfg)
cache_dyn.activate_past_recording()
with torch.no_grad():
    model(input_ids=ids[:, :5], cache=cache_dyn, use_cache=True)
    model(input_ids=ids[:, 5:10], cache=cache_dyn, use_cache=True)
    cache_dyn.crop(-3)
    out_d = model(input_ids=ids[:, 7:8], cache=cache_dyn, use_cache=True)
gap_dyn = (out_d.logits[0, -1] - ref).abs().max().item()
print(f"max |logit gap| DynamicCache-rollback vs full forward: {gap_dyn:.6e}")

# control 2: StaticCache without any crop (append only, no boundary crossing) then single steps
cache2 = StaticCache(config=cfg, max_cache_len=W)
with torch.no_grad():
    model(input_ids=ids[:, :8], cache=cache2, use_cache=True)
    out_e = model(input_ids=ids[:, 8:9], cache=cache2, use_cache=True)
with torch.no_grad():
    ref2 = model(input_ids=ids[:, :9]).logits[0, -1]
print(f"max |logit gap| StaticCache no-crop vs full forward: {(out_e.logits[0,-1]-ref2).abs().max().item():.6e}")
assert logit_gap > 1e-2 and gap_dyn < 1e-6
assert (out_e.logits[0, -1] - ref2).abs().max().item() < 1e-6
