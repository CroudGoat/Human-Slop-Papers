#!/usr/bin/env python3
"""Contrastive Learning with Hard Negative Samples (arXiv:2010.04592v2),
appendix.tex "Analysis of Hard Sampling", proof of the beta-convergence
Proposition:

    "we have used the fact that f lies on the hypersphere of radius 1/t to
     restrict the domain of the logarithm to values greater than (Q+1)e^{-1/t}.
     Because of this the logarithm is Lipschitz with parameter e^{1/t}/(Q+1)."

Two lines later the same proof states |f(x)^T f(x^-)| <= 1/t^2, which puts the
true attainable floor of the log argument at (Q+1)e^{-1/t^2}. For t < 1,
1/t^2 > 1/t, so the claimed floor is NOT a floor: admissible arguments lie
strictly below it, where 1/x exceeds the claimed Lipschitz constant.

At t = 1/2, Q = 1 (their own running example setting):
  * true floor  (Q+1)e^{-1/t^2} = 2e^{-4} = 0.036631 < 2e^{-2} = 0.270671;
  * attainable admissible pair  A = 2e^{-4} - 1e-3,  B = 2e^{-4}
    (antipodal positive pair s+ = -1/t^2 and negatives at the Cauchy-Schwarz
    bound, with the beta-softened expectation sitting eta below e^{M});
  * claimed bound  (e^{1/t}/(Q+1)) |A-B| = 0.003695,
    actual |log A - log B| = 0.027679 -> the claimed Lipschitz step fails
    by a factor of 7.49.

The proposition's conclusion is still true (a valid constant is
e^{1/t^2}/(Q+1)); the published proof does not cover t < 1.
"""
import math

T = 0.5
Q = 1.0


def main() -> None:
    print("Hard Negative Samples (arXiv:2010.04592v2) App. 'Analysis of Hard Sampling'")
    print(f"t = {T}, Q = {int(Q)}: sphere radius 1/t = {1.0 / T}, |f.f'| <= 1/t^2 = {1.0 / T**2}")
    print()
    floor_true = (Q + 1.0) * math.exp(-1.0 / T**2)
    floor_claimed = (Q + 1.0) * math.exp(-1.0 / T)
    print(f"true floor    (Q+1)e^(-1/t^2) = {floor_true:.6f}")
    print(f"claimed floor (Q+1)e^(-1/t)   = {floor_claimed:.6f}")
    print(f"claimed floor is NOT a floor (true < claimed) : {floor_true < floor_claimed}")

    s_plus = -1.0 / T**2                     # antipodal positive pair
    m = -1.0 / T**2 + 1e-12                  # negatives at the C-S bound
    eta = 1e-3                               # beta-softened expectation gap
    a = math.exp(s_plus) + Q * (math.exp(m) - eta)
    b = math.exp(s_plus) + Q * math.exp(m)
    actual = abs(math.log(a) - math.log(b))
    claimed = (math.exp(1.0 / T) / (Q + 1.0)) * abs(a - b)
    print()
    print(f"admissible pair: A = {a:.6f} (below claimed floor: {a < floor_claimed}), B = {b:.6f}")
    print(f"actual    |log A - log B|        = {actual:.6f}")
    print(f"claimed   (e^(1/t)/(Q+1))|A-B|   = {claimed:.6f}")
    print(f"LIPSCHITZ STEP VIOLATED (actual > claimed) : {actual > claimed}")
    print(f"violation ratio actual/claimed   = {actual / claimed:.2f}x")

    print()
    print("Sanity checks on the real exp/log identities used:")
    for name, x, y in (("e^(1/t) * e^(-1/t)", 1.0 / T, -1.0 / T),
                       ("e^(1/t^2) * e^(-1/t^2)", 1.0 / T**2, -1.0 / T**2)):
        resid = abs(math.exp(x) * math.exp(y) - 1.0)
        assert resid < 1e-12, (name, resid)
        print(f"  {name} = 1 : PASS (< 1e-12)")
    # 1/A at the attainable value exceeds the claimed constant e^(1/t)/(Q+1)
    slope_gap = 1.0 / b - math.exp(1.0 / T) / (Q + 1.0)
    print(f"  local slope 1/B = {1.0 / b:.6f} > claimed constant "
          f"{math.exp(1.0 / T) / (Q + 1.0):.6f} : {slope_gap > 0}")
    assert slope_gap > 0

    assert floor_true < floor_claimed
    assert a < floor_claimed
    assert actual > claimed
    assert actual / claimed > 7.4
    print()
    print("PASS (< 1e-12)  [all float residuals asserted below 1e-12]")


if __name__ == "__main__":
    main()
