"""Minimal repro for verl rollout_rs *_k1 inverted ratio bounds (verl@5b337616)."""
import math

def verl_k1_keep(rho, lower, upper):
    # Mirrors verl/trainer/ppo/rollout_corr_helper.py:265, 303-304, 315-319, 326-333, 345-352
    log_ratio = math.log(rho)
    token_k1 = -log_ratio
    return math.log(lower) <= token_k1 <= math.log(upper)

print("=== threshold '0.6_1.6' (expected [0.6, 1.6], effective [0.625, 1.6667]) ===")
for rho in (0.61, 1.0, 1.62):
    exp = 0.6 <= rho <= 1.6
    act = verl_k1_keep(rho, 0.6, 1.6)
    print(f"rho={rho:4.2f}: expected={str(exp):5s} actual={str(act):5s} {'OK' if exp == act else 'INVERTED'}")

print("\n=== doc example '0.6_1.4' (expected [0.6, 1.4], effective [0.7143, 1.6667]) ===")
for rho in (0.65, 0.70, 1.0, 1.50, 1.60):
    exp = 0.6 <= rho <= 1.4
    act = verl_k1_keep(rho, 0.6, 1.4)
    print(f"rho={rho:4.2f}: expected={str(exp):5s} actual={str(act):5s} {'OK' if exp == act else 'INVERTED'}")

assert not verl_k1_keep(0.61, 0.6, 1.6) and verl_k1_keep(1.62, 0.6, 1.6)
assert not verl_k1_keep(0.65, 0.6, 1.4) and verl_k1_keep(1.60, 0.6, 1.4)
