"""Batch Normalization (arXiv:1502.03167v3) - Section 3.1 identity claim vs Algorithm 1.

Paper claims setting gamma = sqrt(Var[x]) and beta = E[x] recovers the identity y = x.
Because Algorithm 1 divides by sqrt(Var[x] + eps) with eps = 1e-5 > 0, this choice
yields y_i = mu + (x_i - mu) * sqrt(Var / (Var + eps)) != x_i. At Var = 1.25e-8,
eps = 1e-5, signal gain is 1/sqrt(801) = 0.035333 (96.47% loss). Exact identity requires
gamma = sqrt(Var[x] + eps).

Pure stdlib, deterministic.
"""
from fractions import Fraction
import math

EPS = 1e-5


def bn(x: list[float], gamma: float, beta: float, eps: float = EPS) -> tuple[float, float, list[float], list[float]]:
    m = len(x)
    mu = math.fsum(x) / m
    var = math.fsum((t - mu) ** 2 for t in x) / m
    xhat = [(t - mu) / math.sqrt(var + eps) for t in x]
    y = [gamma * h + beta for h in xhat]
    return mu, var, xhat, y


def run_case(x: list[float], label: str, expect_ratio: float | None = None) -> None:
    mu = math.fsum(x) / len(x)
    var = math.fsum((t - mu) ** 2 for t in x) / len(x)
    g_paper = math.sqrt(var)
    _, _, xhat, y = bn(x, g_paper, mu)
    err = max(abs(a - b) for a, b in zip(y, x))
    rel = max(abs(a - b) / max(abs(b), 1e-300) for a, b in zip(y, x))
    gain = math.sqrt(var / (var + EPS))
    pred_gain = g_paper / math.sqrt(var + EPS)
    assert abs(pred_gain - gain) < 1e-12
    vhat = math.fsum(t * t for t in xhat) / len(xhat)

    g_ok = math.sqrt(var + EPS)
    _, _, _, y_ok = bn(x, g_ok, mu)
    ctrl_err = max(abs(a - b) for a, b in zip(y_ok, x))
    assert ctrl_err < 1e-12

    print(f"\n{label}")
    print(f"  E[x] (batch mean)        = {mu:.6e}")
    print(f"  Var[x] (batch)           = {var:.6e}")
    print(f"  paper gamma=sqrt(Var)    = {g_paper:.6e}, beta = {mu:.6e}")
    print(f"  max |y - x|              = {err:.6e}  (max rel err = {rel * 100:.4f}%)")
    print(f"  gain sqrt(Var/(Var+eps)) = {gain:.6f}  (gain check: PASS (< 1e-12))")
    print(f"  (1/m) sum xhat^2         = {vhat:.6e}  (paper claims 1.0)")
    print(f"  control gamma=sqrt(Var+eps) = {g_ok:.6e}: identity check PASS (< 1e-12)")
    if expect_ratio is not None:
        assert abs(gain - expect_ratio) < 1e-6


def main() -> None:
    print("=" * 78)
    print("Batch Normalization (arXiv:1502.03167v3, Sec 3.1 & Algorithm 1, eps=1e-5)")
    print("=" * 78)

    run_case(
        [-1.5e-4, -0.5e-4, 0.5e-4, 1.5e-4],
        "Case A: near-constant feature (Var = 1.25e-8)",
        expect_ratio=1.0 / math.sqrt(801.0),
    )
    run_case(
        [1.0, 1.0 + 2e-5, 1.0 - 2e-5, 1.0 + 1e-5],
        "Case B: offset feature (Var = 2.5e-10)",
    )
    run_case(
        [-1.5, -0.5, 0.5, 1.5],
        "Case C (control regime): Var = 1.25 >> eps (claim nearly holds)",
    )

    print("\n" + "=" * 78)
    print("Attenuation 1 - sqrt(Var/(Var+eps)) vs Var (eps = 1e-5):")
    for var in (1e-2, 1e-3, 1e-4, 1e-5, 1e-6, 1e-8, 1e-10, 1.25e-8):
        gain = math.sqrt(var / (var + EPS))
        print(
            f"  Var={var:9.2e}: gain={gain:.6f}  "
            f"signal_lost={100.0 * (1.0 - gain):6.2f}%  "
            f"norm_var={var / (var + EPS):.6e} (claimed 1)"
        )

    # Data integrity: exact rational identity for Case A
    x_exact = [Fraction(-3, 20000), Fraction(-1, 20000), Fraction(1, 20000), Fraction(3, 20000)]
    mu_ex = sum(x_exact) / len(x_exact)
    var_ex = sum((t - mu_ex) ** 2 for t in x_exact) / len(x_exact)
    eps_ex = Fraction(1, 100000)
    ratio_ex = var_ex / (var_ex + eps_ex)
    assert mu_ex == 0 and var_ex == Fraction(1, 80_000_000) and ratio_ex == Fraction(1, 801)
    print(f"\nData integrity (exact rational Case A): Var={var_ex}, Var/(Var+eps)={ratio_ex} (< 1)")
    print("VERDICT: paper's gamma=sqrt(Var) fails identity whenever Var > 0 and eps > 0; exact identity needs gamma=sqrt(Var+eps).")


if __name__ == "__main__":
    main()
