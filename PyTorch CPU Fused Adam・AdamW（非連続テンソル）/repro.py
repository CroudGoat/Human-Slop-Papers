"""STANDALONE REPRO — Finding 2 (silent, high severity)

torch 2.15.0 CPU: optim.Adam / optim.AdamW with fused=True silently computes WRONG
updates and clobbers parent storage when the parameter is a NON-CONTIGUOUS view
(e.g. big[::2]). The fused CPU kernel treats the strided tensor as contiguous:
  - parameter values diverge from loop/foreach results (0.495 abs error after 5 steps, fp64),
  - memory OUTSIDE the view (the interleaved odd slots of the parent buffer) is written,
  - no error or warning of any kind.
Same defect with a contiguous param + non-contiguous GRAD view (wrong update values,
grad buffer not clobbered). foreach=True and foreach=False are exact; contiguous params:
loop==foreach==fused exact.

Exact observed outputs (torch 2.15.0+cu132, python 3.14.10, CPU, fp64, 1 step, lr=0.05, wd=0.1):
  1-step loop  view: [0.0495, 0.249, 0.2485, 0.348, 0.5475, 0.547]
  1-step fused view: [0.0495, 0.149, 0.3485, 0.4, 0.5, 0.6]          <- wrong from element 1
  1-step fused parent buffer (11 slots, expect zeros in odd slots):
      [0.0495, 0.05, 0.149, -0.05, 0.3485, -0.05, 0.4, 0.0, 0.5, 0.0, 0.6]
      odd slots 1,3,5 = 0.05 / -0.05 / -0.05 are clobbered (untouchable storage).
  Adam (not AdamW) with fused=True shows the same defect (fused-loop diff 0.4995, odd slots clobbered).
"""
import torch
from torch.optim import AdamW, Adam

torch.manual_seed(101)
p0 = torch.arange(1.0, 7.0, dtype=torch.float64) * 0.1
g = torch.tensor([0.3, -0.2, 0.5, 0.1, -0.4, 0.2], dtype=torch.float64)

big = torch.zeros(11, dtype=torch.float64)
pv = big[::2]                       # stride-2 view: non-contiguous parameter
pv.requires_grad_(True)
pv.data.copy_(p0)
opt = AdamW([pv], lr=0.05, weight_decay=0.1, fused=True)
pv.grad = g.clone()
opt.step()
print('fused view after 1 step:', [round(v, 8) for v in pv.detach().tolist()])
print('fused parent buffer    :', [round(v, 8) for v in big.tolist()])
print('odd slots clobbered    :', bool((big[1::2] != 0).any()))

big2 = torch.zeros(11, dtype=torch.float64)
pv2 = big2[::2]
pv2.requires_grad_(True)
pv2.data.copy_(p0)
opt2 = AdamW([pv2], lr=0.05, weight_decay=0.1)   # foreach/loop path: correct
pv2.grad = g.clone()
opt2.step()
print('loop  view after 1 step:', [round(v, 8) for v in pv2.detach().tolist()])
print('WRONG:', not torch.equal(pv.detach(), pv2.detach()))
assert bool((big[1::2] != 0).any()) and not torch.equal(pv.detach(), pv2.detach())
assert bool((big2[1::2] == 0).all())
