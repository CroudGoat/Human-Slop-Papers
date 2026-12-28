"""Minimal logic repro for bitsandbytes@43bbf8b Triton 8-bit OPTIMIZER_ID mismatch."""
MOMENTUM, RMSPROP, ADAGRAD, ADAM, LION = 0, 1, 2, 3, 4

def triton_8bit_decay(p, g, lr, wd, opt_id):
    # Mirrors bitsandbytes/backends/triton/kernels_optim.py:948-953
    if wd > 0.0 and opt_id == 2:  # tagged "# LION", actually ADAGRAD
        p = p * (1.0 - lr * wd)
    elif wd > 0.0:
        g = g + p * wd
    return p, g

def cuda_ref_decay(p, g, lr, wd, opt_id):
    # Mirrors csrc/kernels.cu:1216-1225
    if wd > 0.0:
        if opt_id == LION:
            p = p * (1.0 - lr * wd)
        else:
            g = g + p * wd
    return p, g

def lion_step(p, g, m=0.0, beta1=0.9, lr=1e-3, wd=0.1, decay_fn=cuda_ref_decay):
    p, g = decay_fn(p, g, lr, wd, LION)
    u = beta1 * m + (1.0 - beta1) * g
    return p - lr * (1.0 if u > 0 else (-1.0 if u < 0 else 0.0))

p0, g0 = 0.05, -0.004
p_bug = lion_step(p0, g0, decay_fn=triton_8bit_decay)
p_ref = lion_step(p0, g0, decay_fn=cuda_ref_decay)
print(f"Lion p0={p0} g0={g0} lr=1e-3 wd=0.1:")
print(f"  triton_8bit (bug): {p_bug:.6f} (delta={p_bug - p0:+.6e})")
print(f"  cuda_ref (decoupled): {p_ref:.6f} (delta={p_ref - p0:+.6e})")
assert (p_bug - p0) * (p_ref - p0) < 0, "sign flip expected"
print("  direction flipped: True")

print("Adagrad decay mode:")
print("  triton_8bit:", "decoupled" if triton_8bit_decay(p0, g0, 1e-3, 0.1, ADAGRAD)[0] != p0 else "coupled")
print("  cuda_ref:   ", "decoupled" if cuda_ref_decay(p0, g0, 1e-3, 0.1, ADAGRAD)[0] != p0 else "coupled")
assert triton_8bit_decay(p0, g0, 1e-3, 0.1, ADAGRAD)[0] != p0
assert cuda_ref_decay(p0, g0, 1e-3, 0.1, ADAGRAD)[0] == p0
