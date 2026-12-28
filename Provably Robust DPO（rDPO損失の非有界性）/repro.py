"""rDPO (Chowdhury et al. 2024) unbiased estimator is unbounded below on finite samples."""
import math

def sigmoid(x):
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)

def neg_logsigmoid(x):
    if x >= 0:
        return math.log1p(math.exp(-x))
    return -x + math.log1p(math.exp(x))

def rdpo(delta, beta=0.1, eps=0.1):
    x = beta * delta
    clean = (1.0 - eps) * neg_logsigmoid(x)
    flipped = eps * neg_logsigmoid(-x)
    return (clean - flipped) / (1.0 - 2.0 * eps)

def cdpo(delta, beta=0.1, eps=0.1):
    x = beta * delta
    return (1.0 - eps) * neg_logsigmoid(x) + eps * neg_logsigmoid(-x)

print("delta   rDPO       cDPO       d(rDPO)/d(delta)")
for d in (0.0, 5.0, 10.0, 20.0, 40.0, 80.0):
    x = 0.1 * d
    grad = 0.1 * (-(1.0 - 0.1) * sigmoid(-x) - 0.1 * sigmoid(x)) / (1.0 - 0.2)
    print(f"{d:5.1f}  {rdpo(d):+9.4f}  {cdpo(d):+9.4f}  {grad:+12.6f}")

# Sanity: unbiasedness holds in expectation under symmetric flip noise eps
p_clean = 0.1
r_clean = neg_logsigmoid(0.1 * 40.0)
e_rdpo = (1 - p_clean) * rdpo(40.0, eps=p_clean) + p_clean * rdpo(-40.0, eps=p_clean)
assert abs(e_rdpo - r_clean) < 1e-12
print(f"\nExpectation check at delta=40, eps=0.1: E[rDPO]={e_rdpo:.6f} == clean={r_clean:.6f}")
print("Note: unbiased in expectation, yet pointwise negative and unbounded below as delta -> +inf.")
assert rdpo(80.0) < rdpo(40.0) < rdpo(20.0) < 0
assert all(cdpo(d) > 0 for d in (0.0, 5.0, 10.0, 20.0, 40.0, 80.0))
