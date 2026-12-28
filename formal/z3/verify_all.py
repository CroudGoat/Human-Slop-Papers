#!/usr/bin/env python3
"""Independent Z3 SMT cross-check for counterexamples (SAT) and corrected theorems (UNSAT)."""

from __future__ import annotations

import sys

try:
    import z3
except ImportError:
    print("z3-solver not installed; install with: pip install z3-solver", file=sys.stderr)
    raise SystemExit(2)


SAT_CHECKS = 0
VALID_CHECKS = 0


def _solve(*constraints):
    s = z3.Solver()
    s.set("timeout", 60_000)
    s.add(*constraints)
    return s.check()


def check_sat(name: str, constraints: list, witness: list) -> None:
    """Find a counterexample over free variables, then confirm the documented witness is one."""
    global SAT_CHECKS
    for label, extra in (("free search", []), ("documented witness", witness)):
        res = _solve(*constraints, *extra)
        if res != z3.sat:
            raise AssertionError(f"[FAIL] {name} ({label}): expected sat, got {res}")
    SAT_CHECKS += 1
    print(f"[SAT/COUNTEREXAMPLE] {name}")


def check_valid(name: str, assumptions: list, conclusion) -> None:
    """Prove assumptions => conclusion by showing assumptions && !conclusion is unsat."""
    global VALID_CHECKS
    # Contradictory assumptions would make the UNSAT result vacuous.
    if assumptions and _solve(*assumptions) != z3.sat:
        raise AssertionError(f"[FAIL] {name}: assumptions are not satisfiable")
    res = _solve(*assumptions, z3.Not(conclusion))
    if res != z3.unsat:
        raise AssertionError(f"[FAIL] {name}: expected unsat (valid), got {res}")
    VALID_CHECKS += 1
    print(f"[UNSAT/PROVEN]       {name}")


def main() -> int:
    q = z3.Q

    # 1. Switch Transformers
    fA, pA = z3.Reals("fA pA")
    L = 2 * (fA * pA + (1 - fA) * (1 - pA))
    unit = [0 <= fA, fA <= 1, 0 < pA, pA < 1]
    check_valid("Switch identity", [], L == 1 + 4 * (fA - q(1, 2)) * (pA - q(1, 2)))
    check_sat("Switch L < 1", [*unit, L < 1], [fA == q(3, 4), pA == q(77, 200)])
    check_valid("Switch corrected (fA == pA => L >= 1)", [fA == pA], L >= 1)

    # 2. DeepSeek-V3
    p0, p1, bias = z3.Reals("p0 p1 bias")
    dispA = z3.If(1 - p0 < p0 + bias, 1, 0) + z3.If(1 - p1 < p1 + bias, 1, 0)
    auxA = z3.If(1 - p0 < p0, 1, 0) + z3.If(1 - p1 < p1, 1, 0)
    check_sat(
        "DeepSeek-V3 bias skew",
        [0 <= p0, p0 <= 1, 0 <= p1, p1 <= 1, bias > 0, auxA == 1, dispA == 2],
        [p0 == q(51, 100), p1 == q(49, 100), bias == q(3, 100)],
    )
    check_valid("DeepSeek-V3 corrected (bias == 0 => disp == aux)", [bias == 0], dispA == auxA)

    # 3. Auxiliary-Loss-Free
    s0, s1, u = z3.Reals("s0 s1 u")
    a0 = z3.If(1 - s0 < s0, 1, 0) + z3.If(1 - s1 < s1, 1, 0)
    b1 = z3.If(a0 > 1, -u, z3.If(a0 < 1, u, 0))
    a1 = z3.If(1 - s0 < s0 + 2 * b1, 1, 0) + z3.If(1 - s1 < s1 + 2 * b1, 1, 0)
    check_sat(
        "AuxLossFree oscillation",
        [0 <= s0, s0 <= 1, 0 <= s1, s1 <= 1, u > 0, a0 + a1 == 2, a0 != 1],
        [s0 == q(51, 100), s1 == q(51, 100), u == q(2, 100), a0 == 2, a1 == 0],
    )
    check_valid(
        "AuxLossFree corrected (balanced scores keep load 1 and bias 0 for every u)",
        [1 - s0 < s0, s1 <= 1 - s1],
        z3.And(a0 == 1, a1 == 1, b1 == 0),
    )

    # 4. RMSNorm
    x, c, eps = z3.Reals("x c eps")
    sq_out = (x * x) / (x * x + eps)
    sq_scaled = ((c * x) * (c * x)) / ((c * x) * (c * x) + eps)
    check_sat(
        "RMSNorm fixed eps breaks invariance",
        [x > 0, c > 0, eps > 0, sq_scaled != sq_out],
        [x == q(1, 1000), c == 2, eps == q(1, 1000000)],
    )
    check_valid("RMSNorm eps == 0 invariant", [x > 0, c > 0, eps == 0], sq_scaled == sq_out)

    # 5. DeepScaleR
    sA, sB, lA, lB = z3.Reals("sA sB lA lB")
    joint = (sA + sB) / (lA + lB)
    split_eq = (sA / lA + sB / lB) / 2
    split_wt = (lA / (lA + lB)) * (sA / lA) + (lB / (lA + lB)) * (sB / lB)
    check_sat(
        "DeepScaleR sign flip",
        [lA > 0, lB > 0, joint < 0, split_eq > 0],
        [sA == -4, lA == 4, sB == 2, lB == 1],
    )
    check_valid("DeepScaleR token-weighted invariant", [lA > 0, lB > 0], split_wt == joint)

    # 6. ORPO
    pA_o, pB_o, padA, padB, pad = z3.Reals("pA_o pB_o padA padB pad")
    probs = [z3.And(0 < p, p < 1) for p in (pA_o, pB_o, padA, padB)]
    check_sat(
        "ORPO right-pad reversal",
        [*probs, pB_o < pA_o, pA_o * padA < pB_o * padB],
        [pA_o == q(495, 1000), pB_o == q(315, 1000), padA == q(1, 1000), padB == q(9, 10)],
    )
    check_valid("ORPO equal pad preserves order", [pad > 0, pB_o < pA_o], pB_o * pad < pA_o * pad)

    # 7. Qwen Cache: five keys, query position i, unnormalized weights w, values v
    keys = range(5)
    w, w2 = z3.Reals("w0 w1 w2 w3 w4"), z3.Reals("w0' w1' w2' w3' w4'")
    v, v2 = z3.Reals("v0 v1 v2 v3 v4"), z3.Reals("v0' v1' v2' v3' v4'")
    i = z3.Int("i")

    def attend(weights, values):
        return z3.Sum([a * b for a, b in zip(weights, values)]) / z3.Sum(list(weights))

    def causal(weights):
        return [z3.If(j <= i, weights[j], 0) for j in keys]

    ones = [z3.RealVal(1)] * 5
    check_sat(
        "Qwen future leak",
        [i == 3, attend(ones, v) != attend(causal(ones), v)],
        [*(v[j] == j + 1 for j in range(4)), v[4] == 105, attend(ones, v) == 23,
         attend(causal(ones), v) == q(5, 2)],
    )
    same_past = [z3.Implies(j <= i, z3.And(w[j] == w2[j], v[j] == v2[j])) for j in keys]
    check_valid(
        "Qwen corrected (causal output ignores every future key and value)",
        [0 <= i, i < 5, *(a > 0 for a in (*w, *w2)), *same_past],
        attend(causal(w), v) == attend(causal(w2), v2),
    )

    # 8. LayerNorm rounding residual
    delta, inv = z3.Reals("delta inv")
    res_grad = -2 * delta * delta * inv * inv * inv
    check_sat(
        "LayerNorm BF16 residual",
        [inv > 0, res_grad != 0],
        [delta == q(1, 256), inv == 199, res_grad < -240],
    )
    check_valid("LayerNorm zero mean err -> zero grad", [delta == 0], res_grad == 0)

    # 9. AdamW decay rounding threshold
    wt, lr, wd, hu = z3.Reals("wt lr wd hu")
    decayed = wt * (1 - lr * wd)
    pos = [wt > 0, lr > 0, wd > 0, hu > 0]
    check_sat(
        "AdamW decay rounded away",
        [*pos, wt - hu <= decayed, decayed <= wt + hu],
        [wt == 1, lr == q(1, 10000), wd == q(1, 10), hu == q(1, 512)],
    )
    check_valid("AdamW decay past half-ULP moves", [*pos, hu < wt * lr * wd], decayed < wt - hu)

    # 10. Adam Gamma_t >= 0 bug: a zero gradient decays v_t to beta * v_t
    vt, vt1, t, beta = z3.Reals("vt vt1 t beta")
    check_sat(
        "Adam Gamma_t < 0 after a zero gradient",
        [t >= 1, 0 < beta, beta < 1, vt > 0, vt1 == beta * vt, (t + 1) * vt1 < t * vt],
        [t == 10, beta == q(9, 10), vt == z3.RealVal(10) * q(9, 10) ** 9],
    )
    check_valid("Adam monotone v_t => Gamma_t >= 0", [t >= 0, vt1 >= 0, vt <= vt1], t * vt <= (t + 1) * vt1)

    # 11. Gradient Clipping: m^2 equal entries c have norm m * c and sum of squares (m * c)^2
    m, c_g, k = z3.Reals("m c_g k")
    check_sat(
        "GradClip finite norm with sum-of-squares above FP16 max",
        [m >= 1, c_g > 0, m * c_g <= 65504, m * m * c_g * c_g > 65504],
        [m == 4096, c_g == q(1596875, 100000), m * c_g == 65408],
    )
    check_valid(
        "GradClip corrected (k equal chunks divide the sum of squares by k)",
        [k >= 1, m > 0],
        (m / k) * (c_g * c_g) == (m * c_g * c_g) / k,
    )
    g, r, M, norm = z3.Reals("g r M norm")
    scaled = z3.And(g == r * M, -M <= g, g <= M)
    check_valid("GradClip corrected (max-abs scaled squares are <= 1)", [M > 0, scaled], r * r <= 1)
    sq = z3.Reals("sq0 sq1 sq2 sq3")
    check_valid(
        "GradClip corrected (4-entry norm M * sqrt(sum sq) <= 2 * M)",
        [M > 0, norm >= 0, *(z3.And(0 <= a, a <= 1) for a in sq), norm * norm == M * M * z3.Sum(sq)],
        norm <= 2 * M,
    )

    # 12. T5 all-masked row: three keys, positive exp(logit) weights e, mask bits b
    e = z3.Reals("e0 e1 e2")
    y, y2 = z3.Reals("y0 y1 y2"), z3.Reals("y0' y1' y2'")
    b = z3.Bools("b0 b1 b2")
    floor_w = z3.Real("floor_w")
    check_sat(
        "T5 finite-min leak",
        [floor_w > 0, attend([floor_w] * 3, y) != attend([floor_w] * 3, y2)],
        [y[0] == 1, y[1] == 2, y[2] == 3, y2[0] == 1, y2[1] == 9, y2[2] == 12],
    )
    check_valid("T5 finite floor gives each key weight 1/3", [floor_w > 0], floor_w / (3 * floor_w) == q(1, 3))
    zeroed = [z3.If(b[j], 0, e[j]) for j in range(3)]
    total = z3.Sum(zeroed)
    weights = [z3.If(total == 0, 0, z / total) for z in zeroed]
    check_valid(
        "T5 corrected (zero-weight mask ignores masked values, all-masked rows included)",
        [*(a > 0 for a in e), *(z3.Or(b[j], y[j] == y2[j]) for j in range(3))],
        z3.Sum([weights[j] * y[j] for j in range(3)]) == z3.Sum([weights[j] * y2[j] for j in range(3)]),
    )

    # 13. Whisper mask offset
    qlen, klen, qi, kj = z3.Ints("qlen klen qi kj")
    idx = [0 <= qi, qi < qlen, 0 <= kj, kj < klen, qlen <= klen]
    top_left, offset = kj <= qi, kj <= (klen - qlen) + qi
    check_sat(
        "Whisper mask offset mismatch",
        [*idx, top_left != offset],
        [qlen == 2, klen == 5, qi == 0, kj == 2],
    )
    check_valid("Whisper equal length agrees", [*idx, qlen == klen], top_left == offset)

    total_checks = SAT_CHECKS + VALID_CHECKS
    print(
        f"[PASS] z3: all {total_checks} SMT checks passed "
        f"({SAT_CHECKS} counterexamples SAT, {VALID_CHECKS} corrected theorems UNSAT)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
