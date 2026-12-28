#!/usr/bin/env python3
"""Independent Z3 SMT cross-check for counterexamples (SAT) and corrected theorems (UNSAT)."""

from __future__ import annotations

import sys

try:
    import z3
except ImportError:
    print("z3-solver not installed; install with: pip install z3-solver", file=sys.stderr)
    raise SystemExit(2)


CHECKS = 0


def check_sat(name: str, constraints: list) -> None:
    global CHECKS
    s = z3.Solver()
    s.add(*constraints)
    res = s.check()
    if res != z3.sat:
        raise AssertionError(f"[FAIL] {name}: expected sat, got {res}")
    CHECKS += 1
    print(f"[SAT/COUNTEREXAMPLE] {name}")


def check_valid(name: str, assumptions: list, conclusion) -> None:
    """Prove assumptions => conclusion by showing assumptions && !conclusion is unsat."""
    global CHECKS
    s = z3.Solver()
    s.add(*assumptions, z3.Not(conclusion))
    res = s.check()
    if res != z3.unsat:
        raise AssertionError(f"[FAIL] {name}: expected unsat (valid), got {res}")
    CHECKS += 1
    print(f"[UNSAT/PROVEN]       {name}")


def main() -> int:
    # 1. Switch Transformers
    fA, pA = z3.Reals("fA pA")
    L = 2 * (fA * pA + (1 - fA) * (1 - pA))
    check_valid("Switch identity", [], L == 1 + 4 * (fA - z3.Q(1, 2)) * (pA - z3.Q(1, 2)))
    check_sat("Switch L < 1", [fA == z3.Q(3, 4), pA == z3.Q(77, 200), L < 1])
    check_valid("Switch corrected (fA == pA => L >= 1)", [fA == pA], L >= 1)

    # 2. DeepSeek-V3
    p0, p1, bias = z3.Reals("p0 p1 bias")
    dispA = z3.If(1 - p0 < p0 + bias, 1, 0) + z3.If(1 - p1 < p1 + bias, 1, 0)
    auxA = z3.If(1 - p0 < p0, 1, 0) + z3.If(1 - p1 < p1, 1, 0)
    check_sat(
        "DeepSeek-V3 bias skew",
        [p0 == z3.Q(51, 100), p1 == z3.Q(49, 100), bias == z3.Q(3, 100), auxA == 1, dispA == 2],
    )
    check_valid("DeepSeek-V3 corrected (bias == 0 => disp == aux)", [bias == 0], dispA == auxA)

    # 3. Auxiliary-Loss-Free
    u = z3.Real("u")
    s0, s1 = z3.Q(51, 100), z3.Q(51, 100)
    a0 = z3.If(1 - s0 < s0, 1, 0) + z3.If(1 - s1 < s1, 1, 0)
    b1 = z3.If(a0 > 1, -u, z3.If(a0 < 1, u, 0))
    a1 = z3.If(1 - s0 < s0 + 2 * b1, 1, 0) + z3.If(1 - s1 < s1 + 2 * b1, 1, 0)
    check_sat("AuxLossFree oscillation", [u == z3.Q(2, 100), a0 + a1 == 2, a0 == 2, a1 == 0])

    # 4. RMSNorm
    x, c, eps = z3.Reals("x c eps")
    sq_out = (x * x) / (x * x + eps)
    sq_scaled = ((c * x) * (c * x)) / ((c * x) * (c * x) + eps)
    check_sat("RMSNorm fixed eps breaks invariance", [x == z3.Q(1, 1000), c == 2, eps == z3.Q(1, 1000000), sq_scaled != sq_out])
    check_valid("RMSNorm eps == 0 invariant", [x > 0, c > 0, eps == 0], sq_scaled == sq_out)

    # 5. DeepScaleR
    sA, sB, lA, lB = z3.Reals("sA sB lA lB")
    joint = (sA + sB) / (lA + lB)
    split_eq = (sA / lA + sB / lB) / 2
    split_wt = (lA / (lA + lB)) * (sA / lA) + (lB / (lA + lB)) * (sB / lB)
    check_sat("DeepScaleR sign flip", [sA == -4, lA == 4, sB == 2, lB == 1, joint < 0, split_eq > 0])
    check_valid("DeepScaleR token-weighted invariant", [lA > 0, lB > 0], split_wt == joint)

    # 6. ORPO
    pA_o, pB_o, padA, padB, pad = z3.Reals("pA_o pB_o padA padB pad")
    check_sat(
        "ORPO right-pad reversal",
        [pA_o == z3.Q(495, 1000), pB_o == z3.Q(315, 1000), padA == z3.Q(1, 1000), padB == z3.Q(9, 10), pB_o < pA_o, pA_o * padA < pB_o * padB],
    )
    check_valid("ORPO equal pad preserves order", [pad > 0, pB_o < pA_o], pB_o * pad < pA_o * pad)

    # 7. Qwen Cache
    v0, v1, v2, v3, v4 = z3.Reals("v0 v1 v2 v3 v4")
    check_sat("Qwen future leak", [v0 == 1, v1 == 2, v2 == 3, v3 == 4, v4 == 105, (v0 + v1 + v2 + v3 + v4) / 5 != (v0 + v1 + v2 + v3) / 4])

    # 8. LayerNorm rounding residual
    delta, inv = z3.Reals("delta inv")
    res_grad = -2 * delta * delta * inv * inv * inv
    check_sat("LayerNorm BF16 residual", [delta == z3.Q(1, 256), inv == 199, res_grad < -240])
    check_valid("LayerNorm zero mean err -> zero grad", [delta == 0], res_grad == 0)

    # 9. AdamW decay rounding threshold
    w, lr, wd, hu = z3.Reals("w lr wd hu")
    check_sat("AdamW decay rounded away", [w == 1, lr == z3.Q(1, 10000), wd == z3.Q(1, 10), hu == z3.Q(1, 512), w - hu <= w * (1 - lr * wd), w * (1 - lr * wd) <= w + hu])
    check_valid("AdamW decay past half-ULP moves", [hu < w * lr * wd], z3.Not(w - hu <= w * (1 - lr * wd)))

    # 10. Adam Gamma_t >= 0 bug
    v10 = z3.RealVal(10) * (z3.Q(9, 10) ** 9)
    v11 = z3.RealVal(10) * (z3.Q(9, 10) ** 10)
    check_sat("Adam Gamma_t < 0 at t=10", [11 * v11 < 10 * v10])
    vt, vt1 = z3.Reals("vt vt1")
    t = z3.Real("t")
    check_valid("Adam monotone v_t => Gamma_t >= 0", [t >= 0, vt1 >= 0, vt <= vt1], t * vt <= (t + 1) * vt1)

    # 11. Gradient Clipping intermediate FP16 overflow
    m, c_g = z3.Reals("m c_g")
    check_sat("GradClip FP16 sum-of-squares overflow", [m == 4096, c_g == z3.Q(1596875, 100000), m * c_g <= 65504, m * m * c_g * c_g > 65504])

    # 12. T5 all-masked row
    a, b, d, a2, b2, d2 = z3.Reals("a b d a2 b2 d2")
    check_sat("T5 finite-min leak", [a == 1, b == 2, d == 3, a2 == 1, b2 == 9, d2 == 12, (a + b + d) / 3 != (a2 + b2 + d2) / 3])

    # 13. Whisper mask offset
    qlen, klen, qi, kj = z3.Ints("qlen klen qi kj")
    check_sat("Whisper mask offset mismatch", [qlen == 2, klen == 5, qi == 0, kj == 2, (kj <= qi) != (kj <= (klen - qlen) + qi)])
    check_valid("Whisper equal length agrees", [qlen == klen], (kj <= qi) == (kj <= (klen - qlen) + qi))

    print(f"[PASS] z3: all {CHECKS} SMT checks passed (counterexamples SAT, corrected theorems UNSAT)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
