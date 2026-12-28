import torch, itertools
from transformers import Gemma4TextConfig, Gemma4ForCausalLM

errors = []
for n_layers, n_shared, lts in [
    (4, 2, ["full_attention", "full_attention", "full_attention", "full_attention"]),
    (4, 2, ["full_attention", "sliding_attention", "full_attention", "sliding_attention"]),
    (4, 4, None),
    (8, 4, None),
]:
    try:
        cfg = Gemma4TextConfig(
            vocab_size=64, hidden_size=32, intermediate_size=64, num_hidden_layers=n_layers,
            num_attention_heads=4, num_key_value_heads=1, head_dim=8,
            hidden_size_per_layer_input=0, num_kv_shared_layers=n_shared,
            layer_types=lts, _attn_implementation="eager")
        model = Gemma4ForCausalLM(cfg).eval()
        ids = torch.randint(0, 64, (1, 10))
        out = model(input_ids=ids, logits_to_keep=3)
        print(f"layers={n_layers} shared={n_shared} lts={lts}: OK {tuple(out.logits.shape)}")
    except Exception as e:
        print(f"layers={n_layers} shared={n_shared} lts={lts is not None}: {type(e).__name__}: {str(e)[:90]}")
        errors.append(type(e).__name__)
assert errors[:2] == ["TypeError", "TypeError"]
