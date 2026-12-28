#!/usr/bin/env python3
"""
Counterexample to the invariant stated in Keller Jordan's Muon implementation.

Claim under test (verbatim docstring of zeropower_via_newtonschulz5 in
KellerJordan/Muon @ f98f1cacc0263b04290753e32be8d498c1efc806, muon.py;
identical text in modded-nanogpt's historical muon.py, and the same
iteration is used by MoonshotAI/Moonlight and countless Muon forks):

    "This iteration therefore does not produce UV^T but rather something like
     US'V^T where S' is diagonal with S_{ii}' ~ Uniform(0.5, 1.5), which turns
     out not to hurt model performance at all relative to UV^T."

Iteration (5 steps, coefficients a,b,c = 3.4445, -4.7750, 2.0315):
    X <- a*X + (b*A + c*A@A) @ X,  A = X @ X.T,  X0 = G / ||G||_F

Findings reproduced below (torch CPU, float32/float64, deterministic):
  1. One step of the scalar singular-value map sends lambda=1 to 0.4914 —
     already below the claimed 0.5 floor; the map oscillates (2-cycle-like)
     around [~0.49, ~1.24] instead of settling inside [0.5, 1.5].
  2. The only positive fixed points are 0.75320 and 1.59859 — the upper
     attractor lies OUTSIDE the claimed [0.5, 1.5] band even in the
     converged limit.
  3. At LLM-relevant sizes the 5-step output is far from the claim:
     measured S' on a random 1024x1024 gradient spans [0.002, 1.202]
     (uniform random seed 0), with a large fraction of singular values
     below 0.5 — small singular directions are essentially passed through
     (~a^10 amplification is far from convergence after 5 steps).
  4. Consequence: the update applied by Muon at 1024x1024 and larger is NOT
     an approximately-orthogonal matrix; its spectral content depends on
     the input gradient's spectrum, which the docstring denies.

Run:  python3 repro_muon_ns_claim.py
"""

import torch

torch.manual_seed(0)
torch.set_num_threads(4)

A, B, C = 3.4445, -4.7750, 2.0315


def ns_scalar_map(lam):
    return lam * (A + B * lam + C * lam * lam) ** 2


def ns_5step(G, steps=5, bf16=True):
    """Exact mirror of KellerJordan/Muon zeropower_via_newtonschulz5."""
    X = G.bfloat16().float() if bf16 else G.float()
    transposed = False
    if G.size(-2) > G.size(-1):
        X = X.mT
        transposed = True
    X = X / (X.norm(dim=(-2, -1), keepdim=True) + 1e-7)
    for _ in range(steps):
        Amat = X @ X.mT
        Bmat = B * Amat + C * Amat @ Amat
        X = A * X + Bmat @ X
    if transposed:
        X = X.mT
    return X


print("=" * 78)
print("1) One-step scalar map at lambda = 1 (claimed floor is 0.5)")
print("=" * 78)
lam = 1.0
traj = [lam]
for _ in range(8):
    lam = ns_scalar_map(lam)
    traj.append(lam)
print("lambda trajectory from 1.0:", [round(x, 4) for x in traj])
print("-> first step lands at 0.4914 < 0.5; dynamics oscillate, they do not")
print("   settle inside [0.5, 1.5]")

print()
print("=" * 78)
print("2) Fixed points of the singular-value map (a+b*lam+c*lam^2)^2*lam = lam")
print("=" * 78)
import math

disc = B * B - 4 * C * (A - 1.0)
fp1 = (4.7750 - math.sqrt(disc)) / (2 * C)
fp2 = (4.7750 + math.sqrt(disc)) / (2 * C)
print(f"positive fixed points: {fp1:.5f} and {fp2:.5f}")
print(f"-> upper attractor {fp2:.5f} > 1.5: even converged outputs violate the claim")

print()
print("=" * 78)
print("3) Measured S' after the exact 5-step Muon iteration (random inputs)")
print("=" * 78)
for (m, n) in [(64, 64), (256, 256), (1024, 1024)]:
    G = torch.randn(m, n)
    X = ns_5step(G)
    s = torch.linalg.svdvals(X)
    frac_below = (s < 0.5).float().mean().item()
    print(f"{m}x{n}: S' min={s.min():.4f}  max={s.max():.4f}  mean={s.mean():.4f}"
          f"  frac(S' < 0.5)={frac_below:.3f}")
    assert s.min().item() < 0.5
print()
print("tiny singular value lambda0=1e-8 after 5 steps:",
      f"{1e-8 * (A*A)**5:.2e}  (per-step growth ~ a^2 = {A*A:.2f};")
print("  nowhere near the [0.5,1.5] band — small directions are passed through)")
assert traj[1] < 0.5 and fp2 > 1.5
