"""Gemma4: inputs_embeds path uses UNSCALED pad embedding for PLE reverse lookup.
Nonzero pad row -> reverse lookup fails (crash w/ misleading msg) or wrong token attribution."""
import torch
from transformers import Gemma4TextConfig, Gemma4VisionConfig, Gemma4Config, Gemma4Model

torch.manual_seed(0)
cfg = Gemma4TextConfig(
    vocab_size=64, hidden_size=32, intermediate_size=64, num_hidden_layers=2,
    num_attention_heads=4, num_key_value_heads=1, head_dim=8,
    hidden_size_per_layer_input=8, pad_token_id=0, image_token_id=60,
    _attn_implementation="eager",
)
vcfg = Gemma4VisionConfig(hidden_size=32, intermediate_size=64, num_hidden_layers=1,
                           num_attention_heads=4, image_size=32, patch_size=16, num_channels=3)
model = Gemma4Model(Gemma4Config(text_config=cfg, vision_config=vcfg, image_token_id=60, video_token_id=61, audio_token_id=62)).eval()
# non-zero pad embedding row (as in real checkpoints)
with torch.no_grad():
    model.language_model.embed_tokens.weight[0].normal_()

ids = torch.randint(1, 64, (1, 6))
ids[0, 2] = 60  # image placeholder id

failed = None
with torch.no_grad():
    _ = model(input_ids=ids)  # input_ids path works
    emb = model.get_input_embeddings()(ids)  # scaled embeddings incl. scaled pad row at pos 2
    try:
        out = model(inputs_embeds=emb)  # documented inputs_embeds path
        print("inputs_embeds path: OK")
    except Exception as e:
        print(f"inputs_embeds path FAILED: {type(e).__name__}: {str(e)[:180]}")
        failed = type(e).__name__

assert failed == "RuntimeError"

# control: zero pad row (unscaled == scaled pad row) -> reverse lookup works
control_ok = False
with torch.no_grad():
    model.language_model.embed_tokens.weight[0].zero_()
    emb = model.get_input_embeddings()(ids)
    try:
        out = model(inputs_embeds=emb)
        print("control (zero pad row): inputs_embeds path OK")
        control_ok = True
    except Exception as e:
        print(f"control FAILED: {type(e).__name__}: {str(e)[:120]}")
assert control_ok
