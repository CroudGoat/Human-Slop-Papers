from verify import compute_grpo_outcome_advantage, get_seqlen_balanced_partitions, ceildiv, compute_policy_loss
import json
from pathlib import Path
import torch

lengths = ([8000]*4+[256]*4)*8
mask = torch.arange(8000)[None,:] < torch.tensor(lengths)[:,None]
rewards = torch.zeros(64,8000)
rewards[torch.arange(64)%8<4,-1] = 1
adv, _ = compute_grpo_outcome_advantage(rewards, mask, torch.arange(64).div(8,rounding_mode='floor').tolist())
x = torch.tensor(0., requires_grad=True)
slopes = torch.where(adv > 0, 1., 10.)
slopes[:,0] = 0
slopes *= (torch.tensor(lengths)/(torch.tensor(lengths)-1))[:,None]
logp = torch.nn.functional.logsigmoid(2*x*slopes)
old = logp.detach()
all_lengths = [v+100 for v in lengths]
rows = []
for budget in [16384,32768]:
    parts = get_seqlen_balanced_partitions(all_lengths,ceildiv(sum(all_lengths),budget),False)
    loss = sum(compute_policy_loss(old[p],logp[p],adv[p],mask[p],0.2)[0] * len(p)/64 for p in parts)
    grad = torch.autograd.grad(loss,x,retain_graph=True)[0].item()
    by_hand = sum(len(p)/64 * sum((-1 if lengths[i]==8000 else 10)*lengths[i] for i in p) / sum(lengths[i] for i in p) for p in parts) * adv[0,0].item()
    assert abs(grad-by_hand)<1e-5
    print(budget,len(parts),grad,by_hand,max(sum(all_lengths[i] for i in p) for p in parts))
    rows.append(dict(token_budget=budget,gradient=grad,analytic=by_hand,partitions=parts))
assert rows[0]['gradient'] > 0 > rows[1]['gradient']
Path('partition.json').write_text(json.dumps(rows,indent=2))
