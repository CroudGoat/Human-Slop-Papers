"""STANDALONE REPRO — Finding 1 (silent, high severity)

torch 2.15.0 CPU: nn.RMSNorm / F.rms_norm / torch.rms_norm silently returns 0.0
and produces 0.0 gradients for rows whose squared sum overflows fp32
(|x| >~ sqrt(3.4e38 / C)). LayerNorm on the same input stays finite and exact.
No NaN, no warning, no error: fp32 |x| = 1.8e19 (and bf16 up to 3.4e38) -> out = 0, grad = 0.

Exact observed outputs (torch 2.15.0+cu132, python 3.14.10, CPU, C=16):
  fp32 rms_norm x=1.0e+17 : out_absmax = 1.000e+00   (correct, exact math = 1.0)
  fp32 rms_norm x=1.0e+18 : out_absmax = 1.000e+00   (correct)
  fp32 rms_norm x=1.8e+19 : out_absmax = 0.000e+00   (WRONG, exact math = 1.0)
  fp32 rms_norm x=2.0e+19 : out_absmax = 0.000e+00   (WRONG)
  bf16 rms_norm x=1.8e+19 : out_absmax = 0.000e+00   (WRONG)
  fp16 rms_norm x=1000    : out_absmax = 1.000e+00   (fp16 internally protected)
  fp32 layer_norm x=1.0e19: finite=True              (sibling op correct)
  backward at x=1e19 fp32 : grad_absmax = 0.0        (silent zero gradient)
Mechanism: naive sum-of-squares reduction overflows to +inf; rsqrt(inf) = 0; x * 0 = 0.
fp16 is protected by an internal upcast, fp32/bf16 are not. eps-independent
(reproduces with module default eps=None and explicit eps=1e-6).

Novelty: same bug class was found and fixed in third-party torch-compatible kernels
(FlagGems PR #13068/#13079, flash-linear-attention issues #2344/#2348); no fix or
issue found for torch core's own CPU rms_norm as of this audit.
"""
import torch
import torch.nn as nn

C = 16
rn32 = nn.RMSNorm(C, eps=1e-6, dtype=torch.float32)

for x in [1e17, 1e18, 1.8e19, 2e19]:
    xb = torch.full((1, C), x, dtype=torch.float32)
    out = torch.rms_norm(xb, (C,), None, 1e-6)
    exact = xb.double() * torch.rsqrt(xb.double().pow(2).mean(-1, keepdim=True) + 1e-6)
    print(f'fp32 rms_norm x={x:.3e}: out_absmax={out.abs().max().item():.6e} '
          f'exact={exact.abs().max().item():.1f} SILENT_ZERO={out.abs().max().item() == 0.0}')
    got = out.abs().max().item()
    assert got == 0.0 if x > 1e18 else abs(got - 1.0) < 1e-5

p = torch.full((1, C), 1e19, dtype=torch.float32, requires_grad=True)
rn32(p).sum().backward()
print('fp32 x=1e19 backward: grad_absmax =', p.grad.abs().max().item(), '(0.0 = silently dead row)')

ln = nn.LayerNorm(C, dtype=torch.float32)
print('fp32 layer_norm x=1e19 finite:', bool(torch.isfinite(ln(torch.full((1, C), 1e19))).all()))
assert p.grad.abs().max().item() == 0.0
assert torch.isfinite(ln(torch.full((1, C), 1e19))).all()
