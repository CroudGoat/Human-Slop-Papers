from pathlib import Path
from types import SimpleNamespace
import torch
from torch import nn
from torch.nn import functional as F
import json
for name,router_start,router_end,aux_start,aux_end in [('mixtral',96,111,475,544),('qwen',312,330,513,582)]:
    lines = Path(name+'.txt').read_text().splitlines(keepends=True)
    exec(''.join(lines[router_start-1:router_end]+lines[aux_start-1:aux_end]))
    weights = [1.,0.,0.002,-1.,-1.,-1.,-1.,-1.] if name=='mixtral' else [1.,0.8,0.7,0.001,0.]+[-1.]*55
    n,k,idx = (8,2,2) if name=='mixtral' else (60,4,3)
    router = (MixtralTopKRouter if name=='mixtral' else Qwen2MoeTopKRouter)(SimpleNamespace(num_experts_per_tok=k,num_local_experts=n,hidden_size=1,num_experts=n,norm_topk_prob=False)).bfloat16()
    with torch.no_grad():
        router.weight.copy_(torch.tensor(weights)[:,None])
    logits,_,actual = router(torch.ones(1,1,dtype=torch.bfloat16))
    for mask in [None,torch.ones((1,1))]:
        for dtype in [torch.bfloat16,torch.float32]:
            x = logits.detach().to(dtype).requires_grad_()
            aux = load_balancing_loss_func((x,),n,k,mask)
            aux.backward()
            selected = x.softmax(-1).topk(k).indices
            print(json.dumps(dict(name=name,torch=torch.__version__,mask=mask is not None,dtype=str(dtype),actual=actual.tolist(),selected=selected.tolist(),loss=aux.item(),grad=x.grad.tolist())))
            assert idx in actual.tolist()[0]
            assert (x.grad[0,idx]<0).item()==(dtype==torch.bfloat16)
