"""Rectified Flow Theorem 3.4 Proof Identity Missing Squares (arXiv:2209.03003v1 Sec 3, Eq. `diff`).

Printed Eq. `diff` states:
    E[ ||X_1 - X_0|| ] - E[ ||Z_1 - Z_0|| ] = S(Z) + V((X_0, X_1))
omitting squares on the LHS norms. For 1D iid X_0, X_1 ~ N(0, 1):
  - Exact trajectory is Z(t) = Z_0 * sqrt(2t^2 - 2t + 1), so Z_1 = Z_0 and E||Z_1 - Z_0||^2 = 0.
  - S(Z) = 2 - pi/2, V(X_0, X_1) = pi/2, so S + V = 2.000000 = E[(X_1 - X_0)^2] - E[(Z_1 - Z_0)^2].
  - Printed unsquared LHS = E|X_1 - X_0| - E|Z_1 - Z_0| = 2/sqrt(pi) = 1.128379 != 2.000000 (ratio 1/sqrt(pi)).

Pure stdlib, deterministic.
"""
from fractions import Fraction
import math
import random


def weight_w(t: float) -> float:
    return 2.0 * t * t - 2.0 * t + 1.0


def velocity_v(x: float, t: float) -> float:
    return (2.0 * t - 1.0) * x / weight_w(t)


def integrate_flow(z0: float, n: int = 4000) -> float:
    dt = 1.0 / n
    x = z0
    t = 0.0
    for _ in range(n):
        k1 = velocity_v(x, t)
        k2 = velocity_v(x + 0.5 * dt * k1, t + 0.5 * dt)
        k3 = velocity_v(x + 0.5 * dt * k2, t + 0.5 * dt)
        k4 = velocity_v(x + dt * k3, t + dt)
        x = x + dt * (k1 + 2.0 * k2 + 2.0 * k3 + k4) / 6.0
        t += dt
    return x


def trapz(fn, n: int = 100000) -> float:
    h = 1.0 / n
    s = 0.5 * (fn(0.0) + fn(1.0))
    for i in range(1, n):
        s += fn(i * h)
    return s * h


def main() -> None:
    random.seed(20240607)

    s_exact = 2.0 - math.pi / 2.0
    v_exact = math.pi / 2.0
    e_d2 = 2.0
    e_d_abs = 2.0 / math.sqrt(math.pi)

    maxerr = 0.0
    for _ in range(200):
        z0 = random.gauss(0.0, 1.0)
        z1 = integrate_flow(z0)
        maxerr = max(maxerr, abs(z1 - z0))
    assert maxerr < 1e-12
    print("1) Rectified-flow check: max |Z_1 - Z_0| over 200 RK4 trajectories (n=4000): PASS (< 1e-12)")
    print("   -> Z_1 = Z_0 analytically via Z(t) = Z_0 * sqrt(W_t), so E||Z_1 - Z_0||^2 = 0.")

    s2 = 0.0
    sa = 0.0
    m_mc = 200000
    for _ in range(m_mc):
        x0 = random.gauss(0.0, 1.0)
        x1 = random.gauss(0.0, 1.0)
        d = x1 - x0
        s2 += d * d
        sa += abs(d)
    mc_d2 = s2 / m_mc
    mc_dabs = sa / m_mc
    print(f"\n2) Monte Carlo (M={m_mc}): E[(X1-X0)^2] = {mc_d2:.4f} (exact 2.0000)")
    print(f"   E|X1-X0| = {mc_dabs:.4f} (exact 2/sqrt(pi) = {e_d_abs:.4f})")
    assert abs(mc_d2 - e_d2) < 0.02 and abs(mc_dabs - e_d_abs) < 0.01

    s_num = trapz(lambda t: (2.0 * t - 1.0) ** 2 / weight_w(t))
    v_num = trapz(lambda t: 2.0 - (2.0 * t - 1.0) ** 2 / weight_w(t))
    assert abs(s_num - s_exact) < 1e-9 and abs(v_num - v_exact) < 1e-9
    print(f"\n3) S(Z) by quadrature     = {s_num:.6f}  (exact 2 - pi/2 = {s_exact:.6f})")
    print(f"   V((X0,X1)) quadrature  = {v_num:.6f}  (exact pi/2     = {v_exact:.6f})")

    lhs_squared = e_d2 - 0.0
    lhs_printed = e_d_abs - 0.0
    rhs = s_exact + v_exact
    assert abs(lhs_squared - rhs) < 1e-12
    assert abs(lhs_printed - rhs) > 0.87
    ratio = lhs_printed / rhs

    print("\n4) Eq. `diff` comparison (1D iid N(0,1)):")
    print(f"   CONTROL (squared LHS): E||X1-X0||^2 - E||Z1-Z0||^2 = {lhs_squared:.6f} vs S+V = {rhs:.6f} -> PASS (< 1e-12)")
    print(f"   PRINTED (unsquared):   E||X1-X0||   - E||Z1-Z0||   = {lhs_printed:.6f} vs S+V = {rhs:.6f} -> FALSIFIED")
    print(f"   Ratio printed-LHS / (S+V) = {ratio:.6f} (= 1/sqrt(pi) != 1)")

    # Data integrity: exact rational Rademacher witness (X0, X1 uniform in {-1, 1}, Z1=Z0)
    diffs = [Fraction(x1 - x0) for x0 in (-1, 1) for x1 in (-1, 1)]
    rad_unsquared = sum(abs(d) for d in diffs) / len(diffs)
    rad_squared = sum(d * d for d in diffs) / len(diffs)
    assert rad_unsquared == Fraction(1, 1) and rad_squared == Fraction(2, 1)
    print(f"\n5) Data integrity (exact Rademacher coupling): unsquared LHS = {rad_unsquared} != squared LHS = {rad_squared}")
    print("VERDICT: Eq. `diff` as printed omits squares on the LHS norms and fails both in N(0,1) and discrete couplings.")


if __name__ == "__main__":
    main()
