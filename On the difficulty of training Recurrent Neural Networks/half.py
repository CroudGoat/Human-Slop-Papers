import json
from pathlib import Path
import torch

torch.set_num_threads(1)
rows = []
for dtype in [torch.float16,torch.float32]:
    for foreach in [False,True]:
        for group_size in [1, 4]:
            for value in [63.,63.875,64.]:
                params = [torch.nn.Parameter(torch.zeros(2**20//group_size,dtype=dtype)) for _ in range(group_size)]
                for p in params:
                    p.grad = torch.full_like(p,value)
                norm = torch.nn.utils.clip_grad_norm_(params,1.0, foreach=foreach)
                clipped = torch.cat([p.grad for p in params]).double()
                item = dict(dtype=str(dtype),foreach=foreach,groups=group_size,grad=value,true_norm=1024*value,reported=str(norm.item()),post_norm=clipped.norm().item(),nonzero=clipped.count_nonzero().item())
                rows.append(item)
                if dtype == torch.float16 and value == 63.875:
                    assert item["nonzero"] == (0 if group_size == 1 else 2**20)
print(rows[:4])
Path('half.json').write_text(json.dumps(dict(torch=torch.__version__,rows=rows),indent=2))
