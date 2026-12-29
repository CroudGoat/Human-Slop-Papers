"""Minimal repro for PEFT OFT/PSoft Cayley-Neumann off-by-one truncation (peft@ffbece50)."""
import torch

torch.manual_seed(0)
H = 8
I = torch.eye(H, dtype=torch.float64)
M = torch.randn(H, H, dtype=torch.float64) * 0.1
Q = M - M.T

def peft_cayley(Q, t):
    # Mirrors peft/tuners/oft/layer.py:145-158 and psoft/layer.py:137-155
    R = I.clone()
    if t > 1:
        R = R + 2.0 * Q
        if t > 2:
            Q_pow = Q @ Q
            R = R + 2.0 * Q_pow
            for _ in range(3, t - 1):
                Q_pow = Q_pow @ Q
                R = R + 2.0 * Q_pow
            Q_pow = Q_pow @ Q
            R = R + Q_pow
    return R

def exact_neumann(Q, t):
    # (I + Q) * sum_{k=0}^{t-1} Q^k = I + 2Q + ... + 2Q^{t-1} + Q^t
    S = I.clone()
    P = I.clone()
    for _ in range(1, t):
        P = P @ Q
        S = S + P
    return (I + Q) @ S

R3, R4, R5 = peft_cayley(Q, 3), peft_cayley(Q, 4), peft_cayley(Q, 5)
R5_ok = exact_neumann(Q, 5)
R_exact = (I + Q) @ torch.linalg.inv(I - Q)

print(f"t=3 == t=4 exact: {torch.equal(R3, R4)}")
print(f"t=5 code == exact 4-term: {torch.allclose(R5, exact_neumann(Q, 4), atol=1e-12)}")
print(f"orthogonality err |R^T R - I| (t=5 code):  {(R5.T @ R5 - I).abs().max().item():.6e}")
print(f"orthogonality err |R^T R - I| (t=5 exact): {(R5_ok.T @ R5_ok - I).abs().max().item():.6e}")
print(f"orthogonality err |R^T R - I| (exact inv) < 1e-12: {(R_exact.T @ R_exact - I).abs().max().item() < 1e-12}")

def orth_err(R):
    return (R.T @ R - I).abs().max().item()

ratio = orth_err(R5) / orth_err(R5_ok)
print(f"orthogonality err ratio (t=5 code / t=5 exact): {ratio:.2f}x")
assert torch.equal(R3, R4)
assert torch.allclose(R5, exact_neumann(Q, 4), atol=1e-12)
assert ratio > 10 and orth_err(R_exact) < 1e-12
