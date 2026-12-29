#!/usr/bin/env python3
"""CPC (arXiv:1807.03748v1) Appendix A.1, final sentence:

    "Equation (12) holds because ... p(x_{t+k}|c_t) >= p(x_{t+k}) when x_{t+k}
     and c_t are sampled from their joint distribution."

The pointwise claim is FALSE. Minimal counterexample: X ~ Bernoulli(1/2) and a
noisy-copy channel C with p(c = x) = 9/10. The joint outcome (x=1, c=0) has
probability 1/20 > 0, yet p(x=1|c=0) = 1/10 < 1/2 = p(x=1). The claim fails on
an event of probability 1/10 (both flip outcomes).

Exact fractions.Fraction arithmetic only. The same sentence was silently
deleted in arXiv:1807.03748v2 (it survives as a TeX comment), while the
unproven ">= step" it justified was kept.
"""
from fractions import Fraction as F

FLIP = F(1, 10)          # p(c != x): channel noise
P_X1 = F(1, 2)           # p(x=1): X ~ Bernoulli(1/2)


def joint(x: int, c: int) -> F:
    """p(x, c) for the noisy-copy channel with p(c = x) = 1 - FLIP."""
    p_x = P_X1 if x == 1 else 1 - P_X1
    p_c_given_x = (1 - FLIP) if c == x else FLIP
    return p_x * p_c_given_x


def p_c(c: int) -> F:
    return joint(0, c) + joint(1, c)


def cond(x: int, c: int) -> F:
    return joint(x, c) / p_c(c)


def marg(x: int) -> F:
    return P_X1 if x == 1 else 1 - P_X1


def main() -> None:
    print("CPC v1 App. A.1 claim: p(x_{t+k}|c_t) >= p(x_{t+k}) for (x,c) from the joint")
    print("Counterexample: X ~ Bernoulli(1/2), noisy copy C with p(c=x)=9/10")
    print()
    cells = [(x, c) for x in (0, 1) for c in (0, 1)]
    total = sum(joint(x, c) for x, c in cells)
    print(f"joint distribution sums to 1: {total == 1}")
    for x, c in cells:
        print(f"  p(x={x}, c={c}) = {joint(x, c)}")

    print()
    print(f"p(c=0)                     = {p_c(0)}")
    print(f"p(x=1)                     = {marg(1)}")
    print(f"p(x=1|c=0)                 = {cond(1, 0)}   (= {float(cond(1, 0)):.1f})")
    print(f"joint outcome p(x=1, c=0)  = {joint(1, 0)} > 0 : {joint(1, 0) > 0}")
    print(f"CLAIM VIOLATED: p(x=1|c=0) < p(x=1) : {cond(1, 0) < marg(1)}")

    violated = [(x, c) for x, c in cells
                if joint(x, c) > 0 and cond(x, c) < marg(x)]
    event = sum(joint(x, c) for x, c in violated)
    print(f"violated outcomes: {violated}")
    print(f"P(pointwise claim fails at the sampled (x,c)) = {event} > 0 : {event > 0}")

    print()
    print("Control (perfect copy channel, p(c=x)=1):")
    for x, c in cells:
        pj = F(1, 2) * (1 if c == x else 0)
        if pj > 0:
            pc = pj / F(1, 2)
            print(f"  p(x={x}, c={c}) = {pj}: p(x|c) = {pc} >= p(x) = {marg(x)} : {pc >= marg(x)}")
    print("  all positive-probability outcomes satisfy the claim (channel noise 0).")

    print()
    print("Side note: the final InfoNCE bound I(x;c) >= log(N) - L_N^opt is still")
    print("TRUE (proven by Poole et al., arXiv:1905.06922 eq. 15); only the v1")
    print("justification sentence above is false, and v2 deleted it silently.")

    assert total == 1
    assert joint(1, 0) == F(1, 20)
    assert cond(1, 0) == F(1, 10)
    assert cond(1, 0) < marg(1)
    assert event == F(1, 10)
    print()
    print("PASS (< 1e-12)  [all assertions exact rational arithmetic]")


if __name__ == "__main__":
    main()
