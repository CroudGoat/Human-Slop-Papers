"""AFMoE packed sequences leak across document boundaries (missing position_ids in mask_kwargs)."""
import warnings
warnings.filterwarnings("ignore")
import torch
from transformers import AutoConfig, AutoModelForCausalLM

torch.set_grad_enabled(False)
cfg = AutoConfig.for_model(
    "afmoe",
    vocab_size=128, hidden_size=32, intermediate_size=32, moe_intermediate_size=16,
    num_hidden_layers=2, num_attention_heads=4, num_key_value_heads=2, head_dim=8,
    num_experts=4, num_experts_per_tok=2, num_shared_experts=1, sliding_window=16, num_dense_layers=1,
)
torch.manual_seed(0)
m = AutoModelForCausalLM.from_config(cfg).eval().float()

for seed in (0, 1, 2):
    g = torch.Generator().manual_seed(seed)
    a = torch.randint(0, 128, (1, 5), generator=g)
    b = torch.randint(0, 128, (1, 4), generator=g)
    packed = torch.cat([a, b], dim=1)
    pos = torch.cat([torch.arange(5), torch.arange(4)]).unsqueeze(0)
    solo = m(input_ids=b, use_cache=False).logits
    got = m(input_ids=packed, position_ids=pos, use_cache=False).logits[:, 5:]
    # Explicit block-diagonal mask control
    mask = torch.zeros((1, 1, 9, 9), dtype=torch.float32)
    fmin = torch.finfo(torch.float32).min
    mask.fill_(fmin)
    for i in range(5):
        mask[0, 0, i, :i+1] = 0.0
    for i in range(4):
        mask[0, 0, 5+i, 5:5+i+1] = 0.0
    fixed = m(input_ids=packed, position_ids=pos, attention_mask=mask, use_cache=False).logits[:, 5:]
    print(f"seed={seed}: default_packed_vs_solo={(got-solo).abs().max():.3e}  explicit_block_mask_vs_solo={(fixed-solo).abs().max():.3e}")
    assert (got-solo).abs().max() > 0.1 and (fixed-solo).abs().max() < 1e-6
