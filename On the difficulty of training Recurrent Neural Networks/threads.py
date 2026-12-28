import json
from pathlib import Path
import torch

default = torch.get_num_threads()
rows = []
for threads in sorted({1,2,4,8,default}):
    torch.set_num_threads(threads)
    for groups in [1,4]:
        ps=[torch.nn.Parameter(torch.zeros(2**20//groups,dtype=torch.float16)) for _ in range(groups)]
        for p in ps:
            p.grad=torch.full_like(p,63.875)
        norms=[p.grad.double().norm() for p in ps]
        exact=torch.stack(norms).norm().item()
        norm=torch.nn.utils.clip_grad_norm_(ps,1.0)
        nonzero=sum(p.grad.count_nonzero().item() for p in ps)
        rows.append(dict(threads=threads, groups=groups, reported=str(norm.item()), nonzero=nonzero, double_norm=exact))
print(default,rows)
Path('threads.json').write_text(json.dumps(dict(default_threads=default,rows=rows),indent=2))
