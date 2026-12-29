"""MDLM v1 CTMC Rate Matrix Counterexample (arXiv:2406.07524v1 Sec 6 vs v2).

v1 claims rate matrix R_t = alpha'_t (1 m^T - I) for forward process
q(z_t | x) = Cat(alpha_t x + (1 - alpha_t) m). For decreasing alpha(t) = 1 - t:
  - Off-diagonal token->mask rate is alpha'_t = -1 < 0 (invalid CTMC generator).
  - Implied masking hazard -alpha'_t = 1 differs from true hazard -alpha'_t / alpha_t = 1/(1-t),
    giving P(masked at t=0.9) = 1 - exp(-0.9) = 0.5934 vs true 0.9000.
  - v2 silently fixes this to R_t = (alpha'_t / alpha_t)(I - 1 m^T).

Pure stdlib, deterministic.
"""
from fractions import Fraction
import math


def alpha(t: float) -> float:
    return 1.0 - t


def dalpha(t: float) -> float:
    return -1.0


def step_matrix(t: float, dt: float) -> list[list[float]]:
    a_ts = alpha(t + dt) / alpha(t)
    return [[a_ts, 0.0], [1.0 - a_ts, 1.0]]


def matvec(q: list[list[float]], p: list[float]) -> list[float]:
    return [q[0][0] * p[0] + q[0][1] * p[1], q[1][0] * p[0] + q[1][1] * p[1]]


def masked_prob_discrete(t: float, m_steps: int) -> float:
    dt = t / m_steps
    p = [1.0, 0.0]
    tt = 0.0
    for _ in range(m_steps):
        p = matvec(step_matrix(tt, dt), p)
        tt += dt
    return p[1]


def masked_prob_v1_claim(t: float, m_steps: int) -> float:
    dt = t / m_steps
    p = [1.0, 0.0]
    for k in range(m_steps):
        tt = (k + 0.5) * dt
        a = dalpha(tt)
        r_tt = -a
        r_mt = a
        p0, p1 = p
        p = [p0 + r_tt * p0 * dt, p1 + r_mt * p0 * dt]
    return p[1]


def masked_prob_true_generator(t: float, m_steps: int) -> float:
    dt = t / m_steps
    p = [1.0, 0.0]
    for k in range(m_steps):
        tt = (k + 0.5) * dt
        r = -dalpha(tt) / alpha(tt)
        p0, p1 = p
        p = [p0 - r * p0 * dt, p1 + r * p0 * dt]
    return p[1]


def main() -> None:
    print("MDLM v1 rate-matrix counterexample (arXiv:2406.07524v1, alpha(t) = 1 - t)")
    print("-" * 78)

    t = 0.5
    truth = 1.0 - alpha(t)
    print(f"Paper forward process Eq.(2), P(masked at t={t}): ground truth = {truth:.6f}")
    for m_steps in (100, 1000, 10000):
        val = masked_prob_discrete(t, m_steps)
        assert abs(val - truth) < 1e-12
        print(f"  discrete Eq.(2) chain, M={m_steps:5d} steps: {val:.6f} (PASS (< 1e-12))")

    print(f"\nv1 claimed rate matrix R_t = alpha'(1 m^T - I) (alpha' = -1):")
    print(f"  token->mask rate = alpha'(t) = {dalpha(t):.1f} (NEGATIVE: invalid CTMC generator)")
    for m_steps in (100, 1000, 10000):
        print(f"  Euler chain under v1 R, M={m_steps:5d} steps: {masked_prob_v1_claim(t, m_steps):.6f}")
    v1_closed_05 = 1.0 - math.exp(-t)
    print(f"  closed form under v1 hazard: 1 - exp(-{t}) = {v1_closed_05:.6f} vs true {truth:.6f}")
    assert abs(v1_closed_05 - 0.3934693402873666) < 1e-12

    print(f"\nMatched control: v2 corrected rate matrix R_t = (alpha'/alpha)(I - 1 m^T):")
    for m_steps in (100, 1000, 10000):
        val_v2 = masked_prob_true_generator(t, m_steps)
        print(f"  Euler chain under true R, M={m_steps:5d} steps: {val_v2:.6f}")
    assert abs(masked_prob_true_generator(t, 10000) - truth) < 1e-4
    print(f"  closed form: 1 - alpha(t) = {truth:.6f}")

    print("\n" + "=" * 78)
    print("Exact rational hazard & t=0.9 discrepancy:")
    print("  true hazard r(t) = -alpha'/alpha = 1/(1-t); at t=1/2, r(1/2) = 2")
    print("  v1 claimed hazard = -alpha' = 1; ratio v1/true = alpha_t = 1/2 at t=1/2")
    assert Fraction(1, 1) / Fraction(2, 1) == Fraction(1, 2)

    t_ext = 0.9
    p_true_09 = 1.0 - alpha(t_ext)
    p_v1_09 = 1.0 - math.exp(-t_ext)
    err_09 = abs(p_true_09 - p_v1_09)
    print(
        f"  at t={t_ext}: true P(masked) = {p_true_09:.4f}; "
        f"v1-claimed P(masked) = {p_v1_09:.4f} (abs error = {err_09:.4f})"
    )
    assert err_09 > 0.30

    print("\nClosed-form check over t in {0.25, 0.50, 0.75}:")
    for tv in (0.25, 0.5, 0.75):
        v1_p = 1.0 - math.exp(-tv)
        print(f"  t={tv:.2f}: v1={v1_p:.6f} vs true={tv:.6f} (diff={abs(tv - v1_p):.6f})")

    print(
        "\nVERDICT: v1 rate matrix alpha'(1 m^T - I) has negative off-diagonal rates and "
        "wrong hazard magnitude; true generator is (alpha'/alpha)(I - 1 m^T) (v2 fix)."
    )


if __name__ == "__main__":
    main()
