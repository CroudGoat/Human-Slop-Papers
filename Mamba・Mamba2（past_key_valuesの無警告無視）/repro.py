"""F5: uniform test of the legacy `past_key_values=` kwarg across all SSM/linear-attn LMs.

Passes the legacy name on BOTH calls (as real user code does) and compares against the correct
`cache=` usage. Also records whether any deprecation warning is emitted.
"""
import sys, os, warnings
sys.path.insert(0, os.path.dirname(__file__))
from harness import *  # noqa
import torch
import transformers as T
from transformers import DynamicCache

V = 64


def builders():
    return {
        "mamba": lambda: T.MambaForCausalLM(T.MambaConfig(
            vocab_size=V, hidden_size=32, state_size=8, num_hidden_layers=2,
            expand=2, conv_kernel=4)).eval(),
        "mamba2": lambda: T.Mamba2ForCausalLM(T.Mamba2Config(
            vocab_size=V, hidden_size=32, num_hidden_layers=2, intermediate_size=32,
            num_heads=8, head_dim=8, n_groups=2, ssm_state_size=8, conv_kernel=4,
            chunk_size=4)).eval(),
        "nemotron_h": lambda: T.NemotronHForCausalLM(T.NemotronHConfig(
            vocab_size=V, hidden_size=64, intermediate_size=64, num_hidden_layers=4,
            num_attention_heads=4, num_key_value_heads=2, attention_head_dim=16,
            mamba_num_heads=8, mamba_head_dim=8, ssm_state_size=8, n_groups=2,
            conv_kernel=4, expand=2, chunk_size=4,
            layers_block_type=["mamba", "attention", "mamba", "attention"])).eval(),
        "zamba2": lambda: T.Zamba2ForCausalLM(T.Zamba2Config(
            vocab_size=V, hidden_size=64, intermediate_size=64, num_hidden_layers=4,
            num_attention_heads=4, num_key_value_heads=2, attention_head_dim=16,
            mamba_d_state=8, mamba_d_conv=4, mamba_expand=2, mamba_ngroups=2,
            n_mamba_heads=4, chunk_size=4,
            layers_block_type=["mamba", "hybrid", "mamba", "hybrid"])).eval(),
        "qwen3_next": lambda: T.Qwen3NextForCausalLM(T.Qwen3NextConfig(
            vocab_size=V, hidden_size=64, intermediate_size=64, num_hidden_layers=4,
            num_attention_heads=4, num_key_value_heads=2, head_dim=16,
            linear_conv_kernel_dim=4, linear_key_head_dim=8, linear_value_head_dim=8,
            linear_num_key_heads=2, linear_num_value_heads=4,
            num_experts=2, num_experts_per_tok=1, moe_intermediate_size=64,
            decoder_sparse_step=1, mlp_only_layers=[])).eval(),
        "bamba": lambda: T.BambaForCausalLM(T.BambaConfig(
            vocab_size=V, hidden_size=64, intermediate_size=64, num_hidden_layers=4,
            num_attention_heads=4, num_key_value_heads=2, attention_head_dim=16,
            mamba_n_heads=8, mamba_d_head=16, mamba_d_state=8, mamba_n_groups=2,
            mamba_expand=2, mamba_d_conv=4, mamba_chunk_size=4,
            attn_layer_indices=[1])).eval(),
    }


torch.manual_seed(1)
ids = torch.randint(0, V, (1, 13))


def run(m, name):
    with torch.no_grad():
        c = DynamicCache(config=m.config)
        o = m(input_ids=ids[:, :12], **{name: c})
        c2 = o.cache if o.cache is not None else c
        o2 = m(input_ids=ids[:, 12:13], **{name: c2})
        return torch.cat([o.logits, o2.logits], 1).double()


print(f"{'model':<12} {'cache= err':>12} {'past_key_values= err':>22}  warnings")
checked = []
for name, fn in builders().items():
    try:
        m = fn()
    except Exception as e:
        print(f"{name:<12} BUILD FAILED {str(e)[:60]}"); continue
    with torch.no_grad():
        ref = logits_full(m, ids)
    d_new = (run(m, "cache") - ref).abs().max().item()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            d_old = (run(m, "past_key_values") - ref).abs().max().item()
        except Exception as e:
            print(f"{name:<12} {d_new:12.2e}  ERROR {type(e).__name__}: {str(e)[:60]}"); continue
    nw = len([x for x in w if "past_key_values" in str(x.message)])
    print(f"{name:<12} {d_new:12.2e} {d_old:22.2e}  {nw}")
    if name in ("mamba", "mamba2"):
        assert d_new < 1e-5 and d_old > 0.05 and nw == 0
    elif name != "bamba":
        assert d_new < 1e-5 and d_old < 1e-5 and nw > 0
    checked.append(name)
assert checked == list(builders())
