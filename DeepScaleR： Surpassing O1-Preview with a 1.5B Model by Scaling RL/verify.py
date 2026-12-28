import ast, copy, heapq, json, torch
from pathlib import Path
from collections import defaultdict
from typing import List, Tuple, Callable
from types import SimpleNamespace

def load(source, names):
    tree = ast.parse(Path(source).read_text())
    tree.body = [x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name in names]
    exec(compile(tree, source, 'exec'), globals())

torch.set_num_threads(1)
load('balance.py', ['karmarkar_karp', 'get_seqlen_balanced_partitions','ceildiv'])
load('torch_functional.py', ['masked_mean'])
verl_F = SimpleNamespace(masked_mean=masked_mean)
load('core_algos.py', ['compute_grpo_outcome_advantage','compute_policy_loss'])
lengths = ([1024]*4 + [256]*4)*8
mask = torch.arange(1024)[None,:] < torch.tensor(lengths)[:,None]
rewards = torch.zeros(64,1024)
rewards[torch.arange(64)%8<4,-1] = 1
adv, _ = compute_grpo_outcome_advantage(rewards, mask, torch.arange(64).div(8,rounding_mode='floor').tolist())
x = torch.tensor(0., requires_grad=True)
slopes = torch.where(adv > 0, 1., 2.)
slopes[:,0] = 0
slopes *= (torch.tensor(lengths)/(torch.tensor(lengths)-1))[:,None]
logp = torch.nn.functional.logsigmoid(2*x*slopes)
old = logp.detach()
seq_loss = -(adv * (logp-old).exp()).sum(1).div(mask.sum(1)).mean()
seq_grad = torch.autograd.grad(seq_loss,x,retain_graph=True)[0].item()
lengths_all = [v+100 for v in lengths]
parts = get_seqlen_balanced_partitions(lengths_all, ceildiv(sum(lengths_all),32768),False)
loss = sum(compute_policy_loss(old[p],logp[p],adv[p],mask[p],0.2)[0] * len(p)/64 for p in parts)
grad = torch.autograd.grad(loss,x)[0].item()
assert seq_grad > 0 > grad
print(json.dumps(dict(seq_loss_gradient=seq_grad,official_policy_gradient=grad,partitions=parts)))
