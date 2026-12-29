import math


def run_reddi_adam(T: int, C: float, sched: str, b2: float = 0.1) -> tuple[float, float]:
    """Run bias-corrected Adam (Algorithm 1) on Reddi et al. counterexample."""
    b1 = 0.0
    x, m, v, R = 0.0, 0.0, 0.0, 0.0
    for t in range(1, T + 1):
        big = (t % 3 == 1)
        g = C if big else -1.0
        m = b1 * m + (1.0 - b1) * g
        v = b2 * v + (1.0 - b2) * g * g
        mhat = m / (1.0 - b1 ** t)
        vhat = v / (1.0 - b2 ** t)
        if sched == "sqrt":
            alpha = 1.0 / math.sqrt(t)
        elif sched == "inv":
            alpha = 1.0 / t
        elif sched == "const":
            alpha = 1.0
        else:
            raise ValueError(sched)
        x -= alpha * mhat / math.sqrt(vhat)
        x = max(-1.0, min(1.0, x))
        fx = C * x if big else -x
        fstar = -C if big else 1.0
        R += fx - fstar
    return R / T, x


def run_reddi_amsgrad(T: int, C: float, b2: float = 0.1) -> tuple[float, float]:
    """Matched control: AMSGrad (max vhat_t) on the identical Reddi et al. sequence."""
    b1 = 0.0
    x, m, v, vmax, R = 0.0, 0.0, 0.0, 0.0, 0.0
    for t in range(1, T + 1):
        big = (t % 3 == 1)
        g = C if big else -1.0
        m = b1 * m + (1.0 - b1) * g
        v = b2 * v + (1.0 - b2) * g * g
        mhat = m / (1.0 - b1 ** t)
        vhat = v / (1.0 - b2 ** t)
        vmax = max(vmax, vhat)
        alpha = 1.0 / math.sqrt(t)
        x -= alpha * mhat / math.sqrt(vmax)
        x = max(-1.0, min(1.0, x))
        fx = C * x if big else -x
        fstar = -C if big else 1.0
        R += fx - fstar
    return R / T, x


def main() -> None:
    print("=== PART 1: Theorem 4.1 / Corollary falsified (Reddi et al. C=3, beta1=0, beta2=0.1) ===")
    print("hypotheses: |g_t| <= 3, F = [-1, 1] (D = 2), beta1 = 0 < 1, beta2 = 0.1 < 1")
    for sched, label in (
        ("sqrt", "alpha_t = 1/sqrt(t)  (v9 Theorem 4.1 schedule)"),
        ("inv", "alpha_t = 1/t        (v1 gamma_t = 1/t schedule)"),
    ):
        for T in (10000, 100000):
            r, x = run_reddi_adam(T, 3.0, sched)
            print(f"  Adam {label}: T={T:6d}  R(T)/T={r:.4f}  x_T={x:+.4f}")
            assert r > 0.64 and x > 0.98

    predicted_limit = 2.0 * (3.0 - 2.0) / 3.0
    print(f"  predicted limit 2*(C-2)/3 = {predicted_limit:.6f} (paper claims lim R(T)/T = 0 -> FALSIFIED)")

    print()
    print("=== Matched Control: AMSGrad (monotone vhat_max) on same C=3, beta2=0.1 sequence ===")
    for T in (10000, 100000):
        r_ams, x_ams = run_reddi_amsgrad(T, 3.0)
        print(f"  AMSGrad (alpha_t = 1/sqrt(t)): T={T:6d}  R(T)/T={r_ams:.4f}  x_T={x_ams:+.4f}")
        assert r_ams < 0.02 and x_ams < -0.99

    print()
    print("=== PART 2: Lemma 10.4 ('Kingma-Ba bound') falsified with g_t = 1/sqrt(t) ===")
    print("  (a) beta1, beta2 -> 0 limit: bound reduces to H_T <= 2*sqrt(H_T), i.e. H_T <= 4")
    for T in (30, 31, 100):
        H = sum(1.0 / t for t in range(1, T + 1))
        rhs = 2.0 * math.sqrt(H)
        violated = H > rhs
        print(f"      T={T:4d}  H_T={H:.6f}  2*sqrt(H_T)={rhs:.6f}  violated={violated}")
        if T == 30:
            assert not violated
        else:
            assert violated

    b1 = b2 = 0.1
    lam = 1.0 - 1e-8
    gamma = (b1 * b1) / math.sqrt(b2)
    m = v = s = g2 = 0.0
    cross = None
    bound = 0.0
    for t in range(1, 201):
        g = 1.0 / math.sqrt(t)
        lamt = lam ** (t - 1)
        m = b1 * lamt * m + (1.0 - b1 * lamt) * g
        v = b2 * v + (1.0 - b2) * g * g
        mhat = m / (1.0 - b1 ** t)
        vhat = v / (1.0 - b2 ** t)
        s += (mhat * mhat) / math.sqrt(t * vhat)
        g2 += g * g
        bound = (2.0 / (1.0 - gamma)) / math.sqrt(1.0 - b2) * math.sqrt(g2)
        if cross is None and s > bound:
            cross = t
    print(f"  (b) full recurrence (beta1=beta2=0.1, lambda=1-1e-8): gamma={gamma:.6f} < 1")
    print(f"      s_t first exceeds Kingma-Ba bound at t={cross}; at t=200: s_200={s:.6f} > bound={bound:.6f}")
    assert cross == 59 and s > bound

    print()
    print("=== Data Integrity Check ===")
    # Verify exact Gamma_3 = 3*v_3 - 2*v_2 < 0 at C=3, beta2=1/10
    v1 = 0.9 * 9.0
    v2 = 0.1 * v1 + 0.9 * 1.0
    v3 = 0.1 * v2 + 0.9 * 1.0
    gamma3 = 3.0 * v3 - 2.0 * v2
    print(f"  exact Gamma_3 = 3*v_3 - 2*v_2 = {gamma3:.6f} < 0 (v_2={v2:.3f}, v_3={v3:.3f})")
    assert abs(gamma3 - (-0.207)) < 1e-12


if __name__ == "__main__":
    main()
