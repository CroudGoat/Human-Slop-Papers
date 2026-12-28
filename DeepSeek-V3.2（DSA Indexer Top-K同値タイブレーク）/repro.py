"""DeepSeek-V3.2 DSA indexer: top-k tie-breaking makes prefix logits depend on sequence length."""
import warnings
warnings.filterwarnings("ignore")
import torch
from transformers import AutoConfig, AutoModelForCausalLM
from transformers.cache_utils import DynamicCache

torch.set_grad_enabled(False)
cfg = AutoConfig.for_model(
    "deepseek_v32",
    vocab_size=128, hidden_size=32, intermediate_size=32, moe_intermediate_size=16,
    num_hidden_layers=2, num_attention_heads=4, num_key_value_heads=4,
    n_routed_experts=4, num_experts_per_tok=2, n_shared_experts=1,
    n_group=2, topk_group=1, q_lora_rank=16, kv_lora_rank=16,
    qk_nope_head_dim=4, qk_rope_head_dim=4, v_head_dim=4, first_k_dense_replace=1,
    index_n_heads=2, index_head_dim=8, index_topk=3,
)
torch.manual_seed(0)
m = AutoModelForCausalLM.from_config(cfg).eval().float()

def causal_diff(L, seed):
    g = torch.Generator().manual_seed(seed)
    a = torch.randint(0, 128, (1, L), generator=g)
    b = a.clone()
    b[:, L // 2:] = torch.randint(0, 128, (1, L - L // 2), generator=g)
    ya = m(input_ids=a, use_cache=False).logits[:, :L // 2]
    yb = m(input_ids=b, use_cache=False).logits[:, :L // 2]
    return (ya - yb).abs().max().item()

def cache_diff(L):
    ids = torch.randint(0, 128, (1, L), generator=torch.Generator().manual_seed(0))
    full = m(input_ids=ids, use_cache=False).logits
    cache = DynamicCache(config=m.config)
    outs = [m(input_ids=ids[:, i:i+1], cache=cache, use_cache=True).logits[:, 0] for i in range(L)]
    return (full - torch.stack(outs, 1)).abs().max().item()

def chunk_diff(c, L):
    ids = torch.randint(0, 128, (1, L), generator=torch.Generator().manual_seed(0))
    full = m(input_ids=ids, use_cache=False).logits
    cache = DynamicCache(config=m.config)
    outs = [m(input_ids=ids[:, i:i+c], cache=cache, use_cache=True).logits for i in range(0, L, c)]
    return (full - torch.cat(outs, 1)).abs().max().item()

for L in (9, 16, 24):
    ds = [causal_diff(L, s) for s in range(12)]
    print(f"L={L:2d}: max={max(ds):.3e} mean={sum(ds)/12:.3e} violations(>1e-3)={sum(d>1e-3 for d in ds)}/12")
defect = (cache_diff(16), chunk_diff(2,16), chunk_diff(3,15))
print(f"cache_diff(L=16)={defect[0]:.3e}  chunk2(L=16)={defect[1]:.3e}  chunk3(L=15)={defect[2]:.3e}")

for mod in m.modules():
    if type(mod).__name__ == "DeepseekV32Indexer":
        mod.index_topk = 999
print(f"index_topk=999 control: L=16 seed=0 diff={causal_diff(16, 0):.3e}")
matched = (cache_diff(16), chunk_diff(2, 16), chunk_diff(3, 15))
print(f"index_topk=999 matched: cache_diff(L=16)={matched[0]:.3e}  chunk2(L=16)={matched[1]:.3e}  chunk3(L=15)={matched[2]:.3e}")
assert min(defect) > 1e-2 and max(matched) < 1e-6
