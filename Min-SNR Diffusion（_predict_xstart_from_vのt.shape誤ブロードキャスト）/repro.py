"""Minimal repro for Min-SNR _predict_xstart_from_v t.shape broadcast bug (5189997d)."""
import torch

def extract_into_tensor(arr, timesteps, broadcast_shape):
    res = arr[timesteps].float()
    while len(res.shape) < len(broadcast_shape):
        res = res[..., None]
    return res + torch.zeros(broadcast_shape, dtype=torch.float32)

sqrt_alpha = torch.tensor([0.9995, 0.942396, 0.881602, 0.816292], dtype=torch.float32)
sqrt_one_minus = torch.sqrt(1.0 - sqrt_alpha ** 2)

# Case A: B=2, 64x64 -> RuntimeError
try:
    x_a = torch.zeros(2, 4, 64, 64)
    t_a = torch.tensor([0, 1])
    _ = extract_into_tensor(sqrt_alpha, t_a, t_a.shape) * x_a
    print("Case A: no error")
except RuntimeError as e:
    print(f"Case A (B=2, 64x64): RuntimeError: {e}")

# Case B: B=4, 4x4 -> silent wrong broadcast along width axis instead of batch axis
t_b = torch.tensor([0, 1, 2, 3])
x_b = torch.arange(4, dtype=torch.float32).view(1, 1, 1, 4).expand(4, 1, 4, 4) * 0.01
buggy = extract_into_tensor(sqrt_alpha, t_b, t_b.shape) * x_b
correct = extract_into_tensor(sqrt_alpha, t_b, x_b.shape) * x_b
print(f"Case B (B=4, 4x4): max_abs_diff={float((buggy - correct).abs().max()):.6f}")
print(f"sample 0 buggy:   {buggy[0, 0, 0].tolist()}")
print(f"sample 0 correct: {correct[0, 0, 0].tolist()}")
assert float((buggy - correct).abs().max()) > 0.005
