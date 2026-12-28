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

# Case C: full _predict_xstart_from_v formula (gaussian_diffusion.py:393-398), B == W
torch.manual_seed(0)
x_t = torch.randn(4, 4, 4, 4)
v = torch.randn(4, 4, 4, 4)

def predict_xstart_from_v(shape_of):
    return (extract_into_tensor(sqrt_alpha, t_b, shape_of) * x_t
            - extract_into_tensor(sqrt_one_minus, t_b, shape_of) * v)

full_buggy = predict_xstart_from_v(t_b.shape)
full_correct = predict_xstart_from_v(x_t.shape)
by_width = sqrt_alpha.view(1, 1, 1, 4) * x_t - sqrt_one_minus.view(1, 1, 1, 4) * v
full_diff = float((full_buggy - full_correct).abs().max())
print(f"Case C (full formula, seed 0, B=4 C=4 4x4): max_abs_diff={full_diff:.6f}")
print(f"buggy == coefficients applied along width: {torch.equal(full_buggy, by_width)}")
assert full_diff > 0.1 and torch.equal(full_buggy, by_width)
