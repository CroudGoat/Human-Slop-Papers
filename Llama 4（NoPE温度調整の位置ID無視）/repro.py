"""llama4 NoPE temperature tuning ignores position_ids/left padding.
Batch of two rows, row B left-padded; correct position_ids + attention_mask passed.
Compare row B logits vs running row B alone."""
import torch
from transformers import Llama4ForCausalLM, Llama4TextConfig

torch.manual_seed(0)
cfg = Llama4TextConfig(
    vocab_size=128, hidden_size=32, intermediate_size=64, num_hidden_layers=2,
    num_attention_heads=4, num_key_value_heads=1, head_dim=8,
    no_rope_layers=[1, 0],
    attention_chunk_size=8,
    attn_temperature_tuning=True, floor_scale=8, attn_scale=0.5,
    max_position_embeddings=64, _attn_implementation="eager",
)
model = Llama4ForCausalLM(cfg).eval()

ids = torch.randint(0, 100, (2, 11))
ids[:, :5] = 0  # row-agnostic ids; row B has 5 left pad tokens
ids[1, 5:] = ids[0, 5:]  # row B content == row A content
attn = torch.ones(2, 11, dtype=torch.long); attn[1, :5] = 0
posA = torch.arange(11)[None, :].expand(1, -1)
posB = torch.cat([torch.zeros(5, dtype=torch.long), torch.arange(6)])
pos = torch.stack([torch.arange(11), posB])  # row B content at true positions 0..5

with torch.no_grad():
    batch = model(input_ids=ids, attention_mask=attn, position_ids=pos).logits
    alone = model(input_ids=ids[1:, 5:], position_ids=pos[1:, 5:]).logits
gap_tuned = (batch[1, 5:] - alone[0]).abs().max().item()

model.config.attn_temperature_tuning = False
for layer in model.model.layers:
    layer.self_attn.attn_temperature_tuning = False
with torch.no_grad():
    batch2 = model(input_ids=ids, attention_mask=attn, position_ids=pos).logits
    alone2 = model(input_ids=ids[1:, 5:], position_ids=pos[1:, 5:]).logits
gap_off = (batch2[1, 5:] - alone2[0]).abs().max().item()

print(f"attn_temperature_tuning=True:  padded-row vs alone max|diff| = {gap_tuned:.6e}")
print(f"attn_temperature_tuning=False: padded-row vs alone max|diff| = {gap_off:.6e}")
assert gap_tuned > 5e-5 and gap_off < 1e-6
