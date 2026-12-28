import json
from pathlib import Path
import torch

torch.set_num_threads(1)
results = []
for dtype in [torch.float32, torch.bfloat16, torch.float64]:
    for foreach in [False, True]:
        for g in (1e17, 1e18, 1e19):
            p = torch.nn.Parameter(torch.zeros(512,dtype=dtype))
            q = torch.nn.Parameter(torch.zeros(1,dtype=dtype))
            p.grad = torch.full_like(p,g)
            q.grad = torch.ones_like(q)
            before = torch.cat([p.grad, q.grad]).double()
            reference = before.norm().item()
            norm = torch.nn.utils.clip_grad_norm_([p,q],max_norm=1.0,foreach=foreach)
            after = torch.cat([p.grad, q.grad]).double()
            results.append(dict(dtype=str(dtype), foreach=foreach, g=g, reference=reference, reported=str(norm.item()), post_norm=after.norm().item(), nonzero=after.count_nonzero().item(), finite_before=torch.isfinite(before).all().item()))
print(results[:3],results[6:9],results[-3:])
Path('result.json').write_text(json.dumps(dict(torch=torch.__version__, rows=results),indent=2))
