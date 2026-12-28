"""Transformers SDPA backend silently drops s_aux attention sinks."""
import warnings
warnings.filterwarnings("ignore")
import torch
from transformers import AutoConfig, AutoModelForCausalLM

torch.set_grad_enabled(False)
cfg = AutoConfig.for_model(
    "deepseek_v4",
    vocab_size=128, hidden_size=32, intermediate_size=32, moe_intermediate_size=16,
    num_hidden_layers=1, num_attention_heads=2, num_key_value_heads=2,
    q_lora_rank=16, kv_lora_rank=16, qk_nope_head_dim=8, qk_rope_head_dim=8, v_head_dim=8,
    head_dim=8, n_routed_experts=4, num_experts_per_tok=2, first_k_dense_replace=0,
    index_topk=3, index_n_heads=2, index_head_dim=16, max_position_embeddings=512,
    sliding_window=64, layer_types=["sliding_attention"],
    compress_rates={"compressed_sparse_attention": 4, "heavily_compressed_attention": 4},
)
torch.manual_seed(0)
m = AutoModelForCausalLM.from_config(cfg).eval().float()
ids = torch.randint(0, 128, (1, 16), generator=torch.Generator().manual_seed(51))
ms = torch.ones(1, 16, dtype=torch.long)

def run(impl):
    m.config._attn_implementation = impl
    return m(input_ids=ids, attention_mask=ms, use_cache=False).logits

base = {k: run(k) for k in ("eager", "sdpa")}
print(f"sinks=0.0 (init): eager_vs_sdpa={(base['eager']-base['sdpa']).abs().max():.3e}")
assert (base['eager']-base['sdpa']).abs().max() > 1e-2
for v in (2.0, -3.0):
    for layer in m.model.layers:
        layer.self_attn.sinks.data.fill_(v)
    cur = {k: run(k) for k in ("eager", "sdpa")}
    print(f"sinks={v:+.1f}: eager_delta={(cur['eager']-base['eager']).abs().max():.3e}  sdpa_delta={(cur['sdpa']-base['sdpa']).abs().max():.3e}")
    assert (cur['eager']-base['eager']).abs().max() > 1e-2 and (cur['sdpa']-base['sdpa']).abs().max() < 1e-6
