"""Minimal gating repro for Liger-Kernel FusedLinearCrossEntropy frozen-input bug (b8acbbef, #1644)."""
def liger_flce_backward_gate(input_requires_grad: bool, weight_requires_grad: bool):
    # Mirrors src/liger_kernel/ops/fused_linear_cross_entropy.py:89-90, 114-124
    if input_requires_grad:
        grad_weight = "computed" if weight_requires_grad else None
        grad_bias = "computed" if weight_requires_grad else None
    else:
        grad_weight = None
        grad_bias = None
    return grad_weight, grad_bias

cases = [
    ("frozen input, trainable head", False, True),
    ("normal input, trainable head", True, True),
    ("trainable input, frozen head", True, False),
]
for label, ig, wg in cases:
    gw, gb = liger_flce_backward_gate(ig, wg)
    print(f"{label:30s}: grad_weight={gw!s:8s} grad_bias={gb!s:8s}")
assert liger_flce_backward_gate(False, True) == (None, None)
assert liger_flce_backward_gate(True, True) == ("computed", "computed")
