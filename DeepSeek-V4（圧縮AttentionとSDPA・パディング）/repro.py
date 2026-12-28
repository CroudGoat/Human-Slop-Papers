"""DeepSeek-V4: compressed attention silent no-op under SDPA + pad/position blindness."""
import warnings
warnings.filterwarnings("ignore")
import torch
from transformers import AutoConfig, AutoModelForCausalLM

torch.set_grad_enabled(False)

def make_v4(lt, cr, n=1, sw=64, **kw):
    d = dict(
        vocab_size=128, hidden_size=32, intermediate_size=32, moe_intermediate_size=16,
        num_hidden_layers=n, num_attention_heads=2, num_key_value_heads=2,
        q_lora_rank=16, kv_lora_rank=16, qk_nope_head_dim=8, qk_rope_head_dim=8, v_head_dim=8,
        head_dim=8, n_routed_experts=4, num_experts_per_tok=2, first_k_dense_replace=0,
        index_topk=3, index_n_heads=2, index_head_dim=16, max_position_embeddings=512,
        sliding_window=sw, layer_types=[lt] * n,
        compress_rates={"compressed_sparse_attention": cr, "heavily_compressed_attention": cr},
    )
    d.update(kw)
    cfg = AutoConfig.for_model("deepseek_v4", **d)
    torch.manual_seed(0)
    return AutoModelForCausalLM.from_config(cfg).eval().float()

def run_out(m, impl, **kw):
    m.config._attn_implementation = impl
    return m(use_cache=False, **kw).logits

print("=== SDPA compressed attention no-op ===")
for lt, label in [("compressed_sparse_attention", "CSA"), ("heavily_compressed_attention", "HCA")]:
    m = make_v4(lt, 4, n=1)
    ids = torch.randint(0, 128, (1, 12), generator=torch.Generator().manual_seed(51))
    ms = torch.ones(1, 12, dtype=torch.long)
    e = run_out(m, "eager", input_ids=ids, attention_mask=ms)
    s = run_out(m, "sdpa", input_ids=ids, attention_mask=ms)
    att = m.model.layers[0].self_attn
    sv = att.compressor
    att.compressor = None
    en = run_out(m, "eager", input_ids=ids, attention_mask=ms)
    sn = run_out(m, "sdpa", input_ids=ids, attention_mask=ms)
    att.compressor = sv
    print(f"{label}: eager(with vs without)={(e-en).abs().max():.3e}  sdpa(with vs without)={(s-sn).abs().max():.3e}  eager_vs_sdpa={(e-s).abs().max():.3e}")
    assert (e-en).abs().max() > 1e-2 and (s-sn).abs().max() < 1e-6

print("\n=== Compressor ignores attention_mask and position_ids ===")
for lt, label in [("compressed_sparse_attention", "CSA"), ("heavily_compressed_attention", "HCA")]:
    m = make_v4(lt, 4, n=1)
    real = torch.randint(1, 128, (1, 6), generator=torch.Generator().manual_seed(21))
    msk = torch.cat([torch.zeros(1, 2, dtype=torch.long), torch.ones(1, 6, dtype=torch.long)], 1)
    la = run_out(m, "eager", input_ids=torch.cat([torch.full((1, 2), 0), real], 1), attention_mask=msk)
    lb = run_out(m, "eager", input_ids=torch.cat([torch.full((1, 2), 99), real], 1), attention_mask=msk)
    ii = torch.randint(0, 128, (1, 10), generator=torch.Generator().manual_seed(41))
    p0 = torch.arange(0, 10).unsqueeze(0)
    a = run_out(m, "eager", input_ids=ii, position_ids=p0)
    b = run_out(m, "eager", input_ids=ii, position_ids=p0 + 100)
    print(f"{label}: pad_content_leak={(la[:,2:]-lb[:,2:]).abs().max():.3e}  position_offset_leak={(a-b).abs().max():.3e}")
    assert (la[:,2:]-lb[:,2:]).abs().max() > 1e-2 and (a-b).abs().max() > 1e-2
