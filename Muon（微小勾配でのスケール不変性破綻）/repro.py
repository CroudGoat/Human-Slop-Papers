"""Muon Newton-Schulz normalization breaks scale invariance for small / bf16-underflow gradients.
Source: KellerJordan/Muon @ f98f1cacc0263b04290753e32be8d498c1efc806, muon.py:5-31
Also the Muon blog explicitly claims: 'This rescaling is benign because Ortho(cG) = Ortho(G)'
(Keller Jordan, 'Muon: An optimizer for hidden layers in neural networks', Dec 8 2024).
"""
import torch

def zeropower_via_newtonschulz5(G, steps=5):
    # Verbatim from muon.py:5-31
    assert G.ndim >= 2
    a, b, c = (3.4445, -4.7750, 2.0315)
    X = G.bfloat16()
    if G.size(-2) > G.size(-1):
        X = X.mT
    X = X / (X.norm(dim=(-2, -1), keepdim=True) + 1e-7)
    for _ in range(steps):
        A = X @ X.mT
        B = b * A + c * A @ A
        X = a * X + B @ X
    if G.size(-2) > G.size(-1):
        X = X.mT
    return X

outputs = {}
for scale in [1.0, 1e-3, 1e-6, 1e-7, 1e-8, 1e-12, 1e-20]:
    G = torch.eye(4, dtype=torch.float32) * scale
    X = G.bfloat16()
    norm_bf16 = X.norm(dim=(-2, -1), keepdim=True).item()
    out = zeropower_via_newtonschulz5(G)
    sv = torch.linalg.svdvals(out.float())
    print(f"scale={scale:.0e} bf16_norm={norm_bf16:.6e} out_singular_values={sv.tolist()}")
    outputs[scale] = sv[0].item()

ref = torch.linalg.svdvals(zeropower_via_newtonschulz5(torch.eye(4)).float())[0].item()
print(f"If Ortho(cG)=Ortho(G) held, all singular values would equal the scale=1 output ({ref}).")
assert outputs[1.0] == outputs[1e-3] == ref
assert all(abs(outputs[s] - ref) > 0.1 for s in (1e-6, 1e-7, 1e-8, 1e-12, 1e-20))
