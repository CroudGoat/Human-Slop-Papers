import cmath
import math


def main() -> None:
    c = 10000.0
    d = 128  # LLaMA-7B head dim (4096 / 32 = 128)
    n_dim = d // 2
    theta = [c ** (-2.0 * j / d) for j in range(n_dim)]

    s1, s2 = 0.0, 1.0
    s = 0.5
    h = [cmath.exp(-1j * s * t) for t in theta]
    assert all(abs(abs(hj) - 1.0) < 1e-12 for hj in h)

    def a(x: float) -> float:
        return sum((h[j] * cmath.exp(1j * x * theta[j])).real for j in range(n_dim))

    a_s1, a_s, a_s2 = a(s1), a(s), a(s2)
    lam = (s - s1) / (s2 - s1)
    a_linear = (1.0 - lam) * a_s1 + lam * a_s2
    lhs = abs(a_s - a_linear)
    bound = d * 1.0 * (s - s1) * (s2 - s) / (8.0 * math.log(c))

    print("=== PART 1: Theorem 3.1 (Interpolation bound) counterexample (d=128, c=10000) ===")
    print(f"  s1={s1:.0f}, s2={s2:.0f}, s={s}, max_j |h_j| = 1.0")
    print(f"  a(0) = {a_s1:.9f}, a(0.5) = {a_s:.9f}, a(1) = {a_s2:.9f}, a_linear(0.5) = {a_linear:.9f}")
    print(f"  LHS |a(s) - a_linear(s)|               = {lhs:.9f}")
    print(f"  RHS d * max|h| * (s-s1)*(s2-s)/(8lnc)  = {bound:.9f}")
    print(f"  VIOLATION (LHS > RHS): {lhs > bound}  (ratio = {lhs / bound:.4f})")
    assert lhs > bound

    closed = sum(1.0 - math.cos(t / 2.0) for t in theta)
    assert abs(closed - lhs) < 1e-9

    print()
    print("=== PART 2: Appendix A reversed inequality & matched corrected bound ===")
    x = -4.0 / d
    cx = c ** x
    lin_cx = 1.0 + x * math.log(c)
    g1 = 1.0 / (1.0 - cx)
    g2 = d / (4.0 * math.log(c))
    corr_bound = (s - s1) * (s2 - s) / (2.0 * (1.0 - cx))
    print(f"  Appendix A claims c^(-4/d) <= 1 - (4/d) ln c: {cx:.6f} <= {lin_cx:.6f} -> {cx <= lin_cx}")
    print(f"  Appendix A claims 1/(1-c^(-4/d)) <= d/(4 ln c): {g1:.4f} <= {g2:.4f} -> {g1 <= g2}")
    print(f"  Matched Control (un-approximated geometric bound): (s-s1)(s2-s)/(2*(1-c^(-4/d))) = {corr_bound:.9f} >= LHS {lhs:.9f} ({corr_bound >= lhs})")
    assert cx > lin_cx and g1 > g2 and corr_bound >= lhs

    print()
    print("=== PART 3: Violation across head dimensions (c=10000, midpoint s=0.5) ===")
    for dd in (32, 64, 128, 256):
        th = [c ** (-2.0 * j / dd) for j in range(dd // 2)]
        err = sum(1.0 - math.cos(t / 2.0) for t in th)
        b_dd = dd * 0.25 / (8.0 * math.log(c))
        c_dd = 0.25 / (2.0 * (1.0 - c ** (-4.0 / dd)))
        print(f"  d={dd:4d}: LHS={err:.6f} > paper_RHS={b_dd:.6f} (x{err / b_dd:.3f}); corrected_RHS={c_dd:.6f} ({c_dd >= err})")
        assert err > b_dd and c_dd >= err

    print()
    print("=== Data Integrity Check: Real q, k realizability ===")
    q = [0.0] * d
    k = [0.0] * d
    for j in range(n_dim):
        zq = cmath.exp(-1j * s * theta[j])
        q[2 * j], q[2 * j + 1] = zq.real, zq.imag
        k[2 * j], k[2 * j + 1] = 1.0, 0.0

    def rope_score(m: float, n: float) -> float:
        tot = 0.0
        for j in range(n_dim):
            qc = complex(q[2 * j], q[2 * j + 1]) * cmath.exp(1j * m * theta[j])
            kc = complex(k[2 * j], k[2 * j + 1]) * cmath.exp(1j * n * theta[j])
            tot += (qc * kc.conjugate()).real
        return tot

    max_diff = max(
        abs(rope_score(0.0, 0.0) - a_s1),
        abs(rope_score(s, 0.0) - a_s),
        abs(rope_score(1.0, 0.0) - a_s2),
    )
    assert abs(closed - lhs) < 1e-12
    assert max_diff < 1e-12
    print("  closed-form diff < 1e-12: PASS, real RoPE score diff < 1e-12: PASS")


if __name__ == "__main__":
    main()
