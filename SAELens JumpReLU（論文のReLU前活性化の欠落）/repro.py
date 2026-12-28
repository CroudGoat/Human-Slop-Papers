"""Minimal repro for SAELens JumpReLU missing pre-ReLU vs arXiv:2407.14435v3."""
import torch

def rect(u: torch.Tensor) -> torch.Tensor:
    return (u.abs() < 0.5).to(u.dtype)

def step_threshold_grad(x, theta, bw):
    return -(1.0 / bw) * rect((x - theta) / bw)

def jumprelu_threshold_grad(x, theta, bw):
    return -(theta / bw) * rect((x - theta) / bw)

theta = torch.tensor(0.01)
bw = 0.05
raw_x = torch.tensor(-0.02)
relu_x = torch.relu(raw_x)

print(f"raw x={raw_x.item()} (SAELens):  JumpReLU_grad={jumprelu_threshold_grad(raw_x, theta, bw).item():.6f}  Step_grad={step_threshold_grad(raw_x, theta, bw).item():.6f}")
print(f"relu x={relu_x.item()} (paper):   JumpReLU_grad={jumprelu_threshold_grad(relu_x, theta, bw).item():.6f}  Step_grad={step_threshold_grad(relu_x, theta, bw).item():.6f}")
assert jumprelu_threshold_grad(raw_x, theta, bw).item() == 0.0
assert abs(jumprelu_threshold_grad(relu_x, theta, bw).item() - (-0.2)) < 1e-6
assert abs(step_threshold_grad(relu_x, theta, bw).item() - (-20.0)) < 1e-5
