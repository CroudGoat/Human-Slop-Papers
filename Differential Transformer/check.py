import json, math
from pathlib import Path
import torch
from torch import nn
from torch.nn import functional as F

torch.set_num_threads(1)
RMSNorm = nn.RMSNorm

def apply_rotary_emb(x, cos, sin, interleaved):
    a, b = x[..., ::2], x[..., 1::2]
    return torch.stack((a*cos-b*sin, b*cos+a*sin), -1).flatten(-2)

def flash_attn_func(q,k,v,causal):
    q,k,v = [t.transpose(1,2) for t in (q,k,v)]
    return F.scaled_dot_product_attention(q,k,v,is_causal=causal,enable_gqa=True).transpose(1,2)

def load(name,cls,fix=False):
    s = Path(name+'.txt').read_text()
    s = s[s.index('def repeat_kv'):]
    if fix:
        old = 'k = repeat_kv(k.transpose(1, 2), self.n_rep)'
        assert s.count(old)==1
        s = s.replace(old,'k = k.reshape(bsz,src_len,self.num_kv_heads,2,self.head_dim).repeat_interleave(self.n_rep,dim=2).flatten(2,3).transpose(1,2)')
    env = globals().copy()
    exec(s,env)
    return env[cls]

naive = ('multihead_diffattn','MultiheadDiffAttn')
classes = [load(*naive),load(*naive,True),load('multihead_flashdiff_1','MultiheadFlashDiff1'),load('multihead_flashdiff_2','MultiheadFlashDiff2')]
for seed in range(3):
    for kv in (8,4,2,1):
        torch.manual_seed(seed)
        models = [c(128,2,8,kv) for c in classes]
        x = torch.randn(2,11,128)
        theta = torch.arange(11).view(1,11,1,1) * (10000.**(-torch.arange(4)/4))
        outputs,grads = [],[]
        for m in models:
            m.load_state_dict(models[0].state_dict())
            y = m(x,(theta.cos(),theta.sin()))
            y.square().sum().backward()
            outputs.append(y.detach())
            grads.append(m.k_proj.weight.grad)
        def errs(values):
            return [(a-values[-1]).abs().max().item() for a in values[:-1]]
        for group in (outputs,grads):
            assert all(torch.isfinite(t).all() for t in group)
            assert max(errs(group)[1:]) < 1e-4
            assert (errs(group)[0] > 1e-3) == (kv<8)
        print(json.dumps(dict(seed=seed,kv=kv,output=errs(outputs),gradient=errs(grads))))
