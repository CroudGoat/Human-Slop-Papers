"""VAE (arXiv:1312.6114v1) Bernoulli decoder equation: domain + sign defects.

The v1 decoder example (main text "Example" section and Appendix, unchanged
through arXiv v4) prints:

    log p(x|z) = sum_i [ x_i log y_i - (1-x_i) * log(1-y_i) ]
    where y = exp(W2 tanh(W1 z + b1) + b2)

Defect A (domain): y = exp(...) is unbounded; for pre-activation >= 0 we get
    y >= 1, so y is not a Bernoulli probability and log(1-y) is undefined
    (math.log raises ValueError). Fixed in arXiv v5: y = f_sigma(...).
Defect B (sign): even for valid y in (0,1), the "-" before (1-x_i) log(1-y_i)
    inverts the second log-pmf term; the printed "log-likelihood" can be
    POSITIVE (e.g. +log(4/3) = +0.287682 at x=0, y=1/4), impossible for the
    log of a probability <= 1. Fixed in arXiv v6: "+" sign. The latest
    version (v11, Appendix C.1 "Bernoulli MLP as decoder") carries both fixes.

Self-contained stdlib verification below (floats only where transcendental;
all tolerance asserts use < 1e-12 and print PASS (< 1e-12)).
"""
import math


def v1_formula(x: float, y: float) -> float:
    # v1-v4: x*log(y) - (1-x)*log(1-y)
    return x * math.log(y) - (1.0 - x) * math.log(1.0 - y)


def true_logpmf(x: float, y: float) -> float:
    # true Bernoulli log-pmf: x*log(y) + (1-x)*log(1-y)
    return x * math.log(y) + (1.0 - x) * math.log(1.0 - y)


def main() -> None:
    print("=== Defect A: y = exp(...) exceeds 1; log(1-y) undefined ===")
    z, W1, b1, W2, b2 = 0.5, 1.0, 0.0, 1.0, 1.0
    pre = W2 * math.tanh(W1 * z + b1) + b2
    y = math.exp(pre)
    print("ordinary parameters z=0.5, W1=1, b1=0, W2=1, b2=1:")
    print(f"  pre-activation W2*tanh(W1*z+b1)+b2 = {pre:.6f}")
    print(f"  y = exp(pre) = {y:.6f}  ->  y > 1, not a Bernoulli probability")
    assert y > 1.0
    try:
        math.log(1.0 - y)
        raise AssertionError("log(1-y) unexpectedly computed")
    except ValueError:
        print("  math.log(1-y) raises ValueError (math domain error: argument 1-y < 0)")
        print("  => the v1 log p(x|z) is UNDEFINED at this ordinary parameter point")

    print()
    print("=== Defect B: inverted sign -> positive 'log-likelihood' ===")
    x, yq = 0.0, 0.25
    v1 = v1_formula(x, yq)
    true = true_logpmf(x, yq)
    print("x=0, y=1/4:")
    print(f"  v1 formula:  -log(1-1/4) = -log(3/4) = {v1:+.6f}  (= +log(4/3) > 0)")
    print(f"  true log-pmf: +log(1-1/4) = +log(3/4) = {true:+.6f}")
    assert v1 > 0.0 and true < 0.0
    assert abs(v1 + true) < 1e-12
    print("  identity v1 = -true at x=0: PASS (< 1e-12)")
    implied = math.exp(v1)
    print(f"  exp(v1 formula) = {implied:.6f}  -> an implied 'probability' of 4/3 > 1")
    assert abs(implied - 4.0 / 3.0) < 1e-12
    print("  |exp(v1) - 4/3| < 1e-12: PASS (< 1e-12)")

    xs = [0.0, 1.0, 0.0]
    ys = [0.5, 0.75, 0.5]
    v1_total = sum(v1_formula(a, b) for a, b in zip(xs, ys))
    true_total = sum(true_logpmf(a, b) for a, b in zip(xs, ys))
    print("vector example x=(0,1,0), y=(1/2,3/4,1/2):")
    print(f"  v1 formula total  = {v1_total:+.6f}  (= +log(3) > 0)")
    print(f"  true log-pmf total = {true_total:+.6f}  (= log(3/16) < 0)")
    assert v1_total > 0.0 and true_total < 0.0
    assert abs(v1_total - math.log(3.0)) < 1e-12
    print("  |v1_total - log(3)| < 1e-12: PASS (< 1e-12)")

    print()
    print("=== Exact algebraic identity of the sign error (float residual checks) ===")
    # v1(x,y) - true(x,y) = -2*(1-x)*log(1-y) must hold to machine precision.
    worst = 0.0
    for x in (0.0, 1.0):
        for k in range(1, 21):
            y = k / 21.0  # y in (0,1), distinct from 1-y grid
            resid = abs((v1_formula(x, y) - true_logpmf(x, y))
                        - (-2.0 * (1.0 - x) * math.log(1.0 - y)))
            worst = max(worst, resid)
    assert worst < 1e-12
    print(f"  40 (x,y) grid points: max |v1 - true - (-2(1-x)log(1-y))| < 1e-12: PASS (< 1e-12)")
    # x=1: both formulas coincide; x=0: exact negation.
    worst_x1 = max(abs(v1_formula(1.0, k / 21.0) - true_logpmf(1.0, k / 21.0)) for k in range(1, 21))
    worst_x0 = max(abs(v1_formula(0.0, k / 21.0) + true_logpmf(0.0, k / 21.0)) for k in range(1, 21))
    assert worst_x1 < 1e-12 and worst_x0 < 1e-12
    print("  x=1: |v1 - true| < 1e-12 and x=0: |v1 + true| < 1e-12: PASS (< 1e-12)")

    print()
    print("=== Control: corrected v6+ equation (sigmoid y, '+' sign) is a log-pmf ===")
    yy = 1.0 / (1.0 + math.exp(-pre))
    print(f"  corrected: y = sigmoid(pre) = {yy:.6f} in (0,1); log(1-y) defined")
    assert 0.0 < yy < 1.0
    worst_pos = 0.0
    for x in (0.0, 1.0):
        for k in range(1, 21):
            y = k / 21.0
            val = true_logpmf(x, y)
            assert val <= 0.0
            worst_pos = max(worst_pos, val)
    print(f"  40 (x,y) grid points: corrected log-pmf <= 0 (max {worst_pos:.6f} at best point)")
    assert true_logpmf(0.0, yy) <= 0.0 and true_logpmf(1.0, yy) <= 0.0
    print("  corrected formula at x=0 and x=1 with sigmoid y: <= 0: PASS (< 1e-12)")
    print()
    print("ALL ASSERTIONS PASSED: v1 equation is doubly broken (domain + sign);")
    print("arXiv v5 fixed the exp domain (sigmoid), v6 fixed the sign (+).")


if __name__ == "__main__":
    main()
