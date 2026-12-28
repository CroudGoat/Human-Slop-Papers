from pathlib import Path
from typing import Optional,Tuple,List
import json
import torch
from torch import nn
from torch.nn import functional as F
SUPPORT_TORCH2=True
lines=Path('Qwen.txt').read_text().splitlines(keepends=True)
exec('class QWenAttention(nn.Module):\n'+''.join(lines[393:555]))
att=QWenAttention().eval()
att.use_flash_attn=att.use_cache_quantization=False
att.seq_length=64
att.split_size=att.num_heads=att.head_dim=1
att.c_attn=nn.Linear(1,3,bias=False)
att.c_proj=nn.Identity()
with torch.no_grad():
    att.c_attn.weight.copy_(torch.tensor([[0.],[0.],[1.]]))
    for end in (5.,105.):
        x=torch.tensor([1.,2.,3.,4.,end]).reshape(1,5,1)
        full=att(x)[0]
        cache=att(x[:,:3],use_cache=True)[1]
        for mask in [None,torch.zeros((1,1,1,5))]:
            block=att(x[:,3:],layer_past=cache,attention_mask=mask)[0]
            single=att(x[:,3:4],layer_past=cache)[0]
            print(json.dumps(dict(end=end,padding_mask=mask is not None,full=full.flatten().tolist(),block=block.flatten().tolist(),single=single.item())))
            assert full[0,3].item()==single.item()==2.5
            assert block[0,0].item()==(3 if end==5 else 23)
