import torch
from transformers.integrations import sdpa_attention as sdpa
from pathlib import Path
original = sdpa.create_position_bias_mask
def safe_mask(position_bias,attention_mask,is_causal,query,key):
    mask = original(position_bias,attention_mask,is_causal,query,key)
    return mask.masked_fill(mask.eq(torch.finfo(mask.dtype).min).all(-1,keepdim=True),float('-inf'))
sdpa.create_position_bias_mask = safe_mask
exec(Path('pretrained.py').read_text().replace("['eager','sdpa']","['sdpa']"))
