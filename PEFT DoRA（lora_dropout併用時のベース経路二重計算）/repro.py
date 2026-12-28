"""Minimal repro for PEFT DoRA + lora_dropout training path mismatch (peft@ffbece50)."""
import torch
import torch.nn.functional as F

torch.manual_seed(0)
x = torch.randn(2, 4, dtype=torch.float64)
W = torch.randn(3, 4, dtype=torch.float64)
bias = torch.randn(3, dtype=torch.float64)
A = torch.randn(2, 4, dtype=torch.float64) * 0.2
B = torch.randn(3, 2, dtype=torch.float64) * 0.2
scaling = 1.0
mag = (W + scaling * (B @ A)).norm(dim=1) * 1.5
weight_norm = (W + scaling * (B @ A)).norm(dim=1).detach()
scale = (mag / weight_norm).view(1, -1)

# Fixed dropout mask matching p=0.5 scaling
drop_mask = torch.tensor([[2.0, 0.0, 2.0, 0.0], [0.0, 2.0, 0.0, 2.0]], dtype=torch.float64)
x_drop = x * drop_mask

def compare(x_in, x_d):
    base_orig = F.linear(x_in, W, bias)
    base_drop_nobias = F.linear(x_d, W, None)
    lora_out = F.linear(x_d, B @ A)
    # Mirrors peft/tuners/lora/variants.py:241-247 + dora.py:155-165 (base_result=None when dropout active)
    actual = base_orig + (scale - 1.0) * base_drop_nobias + scale * scaling * lora_out
    # Correct DoRA with dropout applied only to the LoRA branch
    correct = scale * F.linear(x_in, W, None) + scale * scaling * lora_out + bias
    return (actual - correct).abs().max().item()

diff_drop = compare(x, x_drop)
diff_nodrop = compare(x, x)
print(f"dropout active (p=0.5): max |actual - correct| = {diff_drop:.6f}")
print(f"no dropout control:     max |actual - correct| = {diff_nodrop:.3e}")
assert diff_drop > 0.1 and diff_nodrop < 1e-12
