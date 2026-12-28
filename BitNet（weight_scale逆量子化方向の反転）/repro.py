"""Minimal repro for inverted BitNet weight_scale direction (transformers@34e382a5, BitNet@0b341e58)."""
import torch
import torch.nn.functional as F

w_ternary = torch.tensor([[1.0, 0.0, -1.0], [0.0, 1.0, 1.0]], dtype=torch.float64)
s = 2.0
x = torch.tensor([[1.0, -2.0, 0.5]], dtype=torch.float64)
x_scale = 127.0 / x.abs().max()
x_q = torch.round(x * x_scale).clamp(-128, 127)

y_int = F.linear(x_q, w_ternary)
# AutoBitLinear / GPU kernel convention: multiply by weight_scale
y_true = (y_int / x_scale) * s
# Legacy BitLinear (transformers/integrations/bitnet.py:182) divides by weight_scale
y_legacy = y_int / (x_scale * s)

ratio = (y_legacy / y_true).squeeze(0).tolist()
print(f"true/AutoBitLinear: {y_true.squeeze(0).tolist()}")
print(f"legacy BitLinear:   {y_legacy.squeeze(0).tolist()}")
print(f"legacy/true ratio:  {ratio} (expected 1/s^2 = {1.0/(s*s)})")

w_true = w_ternary * s
w_gguf = w_ternary / s
nz = w_true != 0
print(f"GGUF converter/true ratio on nonzero entries: {(w_gguf[nz] / w_true[nz]).tolist()}")
assert torch.allclose(y_legacy / y_true, torch.full_like(y_true, 1.0 / (s * s)))
