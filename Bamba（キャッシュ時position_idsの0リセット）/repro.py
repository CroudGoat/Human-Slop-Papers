"""Bamba: cached forward omits + past_seen_tokens in default position_ids."""
import warnings
warnings.filterwarnings("ignore")
import torch
from transformers import BambaConfig, BambaForCausalLM
from transformers.cache_utils import DynamicCache

torch.set_grad_enabled(False)

def check(attn_indices):
    cfg = BambaConfig(
        vocab_size=128, hidden_size=32, intermediate_size=32, num_hidden_layers=4,
        num_attention_heads=2, num_key_value_heads=1, head_dim=16, mamba_n_heads=4,
        mamba_d_state=8, mamba_d_conv=4, mamba_expand=2, mamba_ngroups=1,
        attn_layer_indices=attn_indices, max_position_embeddings=512, pad_token_id=0, eos_token_id=1,
    )
    torch.manual_seed(0)
    m = BambaForCausalLM(cfg).eval().float()
    ids = torch.randint(0, 128, (1, 8), generator=torch.Generator().manual_seed(3))
    ref = m(input_ids=ids, use_cache=False).logits
    errs = {}
    for explicit in (False, True):
        cache = DynamicCache(config=m.config)
        outs = []
        for i in range(ids.shape[1]):
            kw = dict(cache_position=torch.tensor([i]))
            if explicit:
                kw["position_ids"] = torch.tensor([[i]])
            outs.append(
                m(input_ids=ids[:, i:i+1], cache=cache, use_cache=True,
                  attention_mask=torch.ones(1, i + 1, dtype=torch.long), **kw).logits[:, 0]
            )
        errs[explicit] = (ref - torch.stack(outs, 1)).abs().max().item()
    print(f"attn_layer_indices={attn_indices}: default_pos={errs[False]:.3e}  explicit_pos={errs[True]:.3e}")
    assert errs[False] > 1e-4 and errs[True] < 1e-6

for idx in ([0], [1], [0, 2]):
    check(idx)
