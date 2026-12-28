"""gpt_oss packed-training leakage vs llama control, with the correct packed contract
(attention_mask=None, use_cache=False, restarting position_ids)."""
import torch
from transformers import GptOssConfig, GptOssForCausalLM, LlamaConfig, LlamaForCausalLM

torch.manual_seed(0)
gcfg = GptOssConfig(
    vocab_size=128, hidden_size=32, intermediate_size=64, moe_every=2,
    num_local_experts=2, num_experts_per_tok=2, num_hidden_layers=2,
    num_attention_heads=4, num_key_value_heads=1, head_dim=8,
    sliding_window=4, attention_window=[4, 4], _attn_implementation="eager",
)
gmodel = GptOssForCausalLM(gcfg).eval()
lcfg = LlamaConfig(vocab_size=128, hidden_size=32, intermediate_size=64, num_hidden_layers=2,
                   num_attention_heads=4, num_key_value_heads=1, head_dim=8, _attn_implementation="eager")
lmodel = LlamaForCausalLM(lcfg).eval()

ids = torch.randint(0, 100, (1, 12))
pos = torch.tensor([[0, 1, 2, 3, 4, 5, 0, 1, 2, 3, 4, 5]])
labels = ids.clone()

def packed_gap(model):
    with torch.no_grad():
        a = model(input_ids=ids, position_ids=pos, use_cache=False).logits[0, 6:12]
        b = model(input_ids=ids[:, 6:12], position_ids=pos[:, 6:12], use_cache=False).logits[0]
    return (a - b).abs().max().item()

print(f"gpt_oss packed doc-B vs alone:  {packed_gap(gmodel):.6f}")
print(f"llama   packed doc-B vs alone:  {packed_gap(lmodel):.6e}")

# loss impact on gpt_oss (what a packed trainer would optimize)
with torch.no_grad():
    out_a = gmodel(input_ids=ids, position_ids=pos, labels=labels, use_cache=False).loss
    # per-doc reference losses
    lA = gmodel(input_ids=ids[:, :6], position_ids=pos[:, :6], labels=ids[:, :6], use_cache=False).loss
    lB = gmodel(input_ids=ids[:, 6:], position_ids=pos[:, 6:], labels=ids[:, 6:], use_cache=False).loss
print(f"gpt_oss packed loss={out_a.item():.6f} vs mean of per-doc losses={(lA.item()+lB.item())/2:.6f}")
assert packed_gap(gmodel) > 1e-2 and packed_gap(lmodel) < 1e-6
assert abs(out_a.item() - (lA.item() + lB.item()) / 2) > 1e-3
