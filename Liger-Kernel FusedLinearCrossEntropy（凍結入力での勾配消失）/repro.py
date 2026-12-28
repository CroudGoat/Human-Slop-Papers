"""Pure-Python mirror of Liger-Kernel FusedLinearCrossEntropy gradient gating (b8acbbef, #1644)."""
import math

# 2 input features -> 3 classes, 2 tokens, mean reduction.
X = [[1.0, 2.0], [-1.0, 0.5]]
W = [[0.5, -0.25], [0.0, 0.75], [-0.5, 0.25]]
BIAS = [0.1, 0.0, -0.1]
TARGET = [0, 2]

def forward(w, bias):
    loss, grad_logits = 0.0, []
    for x, t in zip(X, TARGET):
        logits = [sum(wi * xi for wi, xi in zip(row, x)) + b for row, b in zip(w, bias)]
        top = max(logits)
        lse = top + math.log(sum(math.exp(z - top) for z in logits))
        loss += (lse - logits[t]) / len(X)
        grad_logits.append([(math.exp(z - lse) - (v == t)) / len(X) for v, z in enumerate(logits)])
    return loss, grad_logits

def project(grad_logits):
    grad_weight = [[sum(g[v] * x[h] for g, x in zip(grad_logits, X)) for h in range(2)] for v in range(3)]
    grad_bias = [sum(g[v] for g in grad_logits) for v in range(3)]
    return grad_weight, grad_bias

def fused(input_requires_grad, weight_requires_grad):
    # Mirrors src/liger_kernel/ops/fused_linear_cross_entropy.py:89-90, 114-124
    loss, grad_logits = forward(W, BIAS)
    if input_requires_grad:
        grad_weight, grad_bias = project(grad_logits)
        if not weight_requires_grad:
            grad_weight = None
    else:
        grad_weight = grad_bias = None
    return loss, grad_weight, grad_bias

def fmt(value):
    if value is None:
        return "None"
    if isinstance(value, list):
        return "[" + ", ".join(fmt(v) for v in value) + "]"
    return f"{value:+.8f}"

def central_difference(v, h, step=1e-6):
    losses = []
    for sign in (1, -1):
        w = [row[:] for row in W]
        w[v][h] += sign * step
        losses.append(forward(w, BIAS)[0])
    return (losses[0] - losses[1]) / (2 * step)

loss, grad_logits = forward(W, BIAS)
ref_weight, ref_bias = project(grad_logits)
assert math.isfinite(loss)
assert all(abs(ref_weight[v][h] - central_difference(v, h)) < 1e-8 for v in range(3) for h in range(2))
assert max(abs(g) for row in ref_weight for g in row) > 0.1

print(f"reference loss        : {loss:.8f}")
print(f"reference grad_weight : {fmt(ref_weight)}")
print(f"reference grad_bias   : {fmt(ref_bias)}")
for label, ig, wg in [
    ("frozen input, trainable head", False, True),
    ("normal input, trainable head", True, True),
    ("trainable input, frozen head", True, False),
]:
    fused_loss, gw, gb = fused(ig, wg)
    print(f"{label}: loss={fused_loss:.8f}")
    print(f"  grad_weight={fmt(gw)}")
    print(f"  grad_bias  ={fmt(gb)}")

assert fused(False, True) == (loss, None, None)
assert fused(True, True) == (loss, ref_weight, ref_bias)
assert fused(True, False) == (loss, None, ref_bias)
