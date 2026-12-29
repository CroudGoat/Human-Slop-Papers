import math


def main() -> None:
    theta_base = 10000.0
    d = 128  # LLaMA2-7B head dim
    n = 4096
    s = 8.0
    beta = theta_base ** (2.0 / d)

    print("=== PART 1: Eq. (2) omits beta^i frequency factor vs PI / Eq. (3) ===")
    print(f"  LLaMA2-7B (d={d}, theta_base={theta_base:.0f}, beta={beta:.6f}, n={n}, s={s:.0f})")
    for i in (0, 2, 32, 63):
        th_i = beta ** (-i)
        pi_angle = (n * th_i) / s
        eq2_angle = n / ((s * beta) ** i)
        eq2_no_beta = n / (s ** i)
        print(
            f"  dim i={i:2d}: theta_i={th_i:.6f}  "
            f"PI (Eq.3)={pi_angle:.6f} rad  "
            f"Eq.(2) literal n/(s*beta)^i={eq2_angle:.6e} rad  "
            f"n/s^i={eq2_no_beta:.6e} rad"
        )
    assert abs((n / ((s * beta) ** 0)) - n) < 1e-12
    assert abs((n / s) - 512.0) < 1e-12
    print("  at i=0: Eq.(2) gives n/(lambda*beta)^0 = 4096 rad (no interpolation), contradicting PI n/s = 512 rad (factor 8x)")

    print()
    print("=== PART 2: Claimed NTK 'lambda = s^i' vs true NTK-aware s^(2i/(d-2)) ===")
    for i in (0, 1, 32, 63):
        lr_lam = s ** i
        ntk_lam = s ** (2.0 * i / (d - 2))
        print(
            f"  dim i={i:2d}: LongRoPE lambda=s^i={lr_lam:.4e}  "
            f"true NTK-aware s^(2i/(d-2))={ntk_lam:.4f}  "
            f"ratio={lr_lam / ntk_lam:.3e}"
        )
    lr_63 = s ** 63
    ntk_63 = s ** (2.0 * 63 / (d - 2))
    search_cap = 1.25 * s
    print(f"  worst case (i=63): LongRoPE s^63 = {lr_63:.4e} vs true NTK = {ntk_63:.1f} and search cap 1.25*s = {search_cap:.1f}")
    assert abs(ntk_63 - 8.0) < 1e-12 and lr_63 > 1e56 and ntk_63 <= search_cap

    print()
    print("=== Matched Control: Paper's own Eq. (3) formulation n/(lambda_i * beta^i) ===")
    for i in (0, 32, 63):
        corr_pi = n / (s * (beta ** i))
        true_pi = (n * (beta ** (-i))) / s
        assert abs(corr_pi - true_pi) < 1e-12
    ntk_angle_63 = n / (ntk_63 * (beta ** 63))
    lr_angle_63 = n / (lr_63 * (beta ** 63))
    print(f"  dim i=63 at n=4096: true NTK-aware angle = {ntk_angle_63:.6f} rad vs LongRoPE s^i angle = {lr_angle_63:.3e} rad")

    print()
    print("=== Data Integrity Check ===")
    # Verify exact factor s^(i-1) ratio between Eq.(3) PI and literal Eq.(2) n/(s*beta)^i for all i>=1
    max_rel = 0.0
    for i in range(1, d // 2):
        pi_a = n / (s * (beta ** i))
        eq2_a = n / ((s * beta) ** i)
        expected_ratio = s ** (i - 1)
        rel = abs((pi_a / eq2_a) - expected_ratio) / expected_ratio
        max_rel = max(max_rel, rel)
    print(f"  across i=1..63, max relative error from (PI / Eq.2) == s^(i-1) is {max_rel:.2e}")
    assert max_rel < 1e-12


if __name__ == "__main__":
    main()
