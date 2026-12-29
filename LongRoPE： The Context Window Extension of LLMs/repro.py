def main() -> None:
    theta_base = 10000.0
    d = 128  # LLaMA2-7B head dim
    n = 4096
    s = 8.0
    beta = theta_base ** (2.0 / d)

    print("=== PART 1: Claimed NTK 'lambda = s^i' vs true NTK-aware s^(2i/(d-2)) ===")
    print(f"  LLaMA2-7B (d={d}, theta_base={theta_base:.0f}, beta={beta:.6f}, n={n}, s={s:.0f})")
    for i in (0, 1, 2, 32, 63):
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
    assert abs(ntk_63 - 8.0) < 1e-12 and lr_63 > 1e56 and ntk_63 <= search_cap and (s ** 2) > search_cap

    print()
    print("=== Matched Control: True NTK-aware scaling s^(2i/(d-2)) in [1, s] ===")
    for i in (0, 32, 63):
        ntk_lam = s ** (2.0 * i / (d - 2))
        ntk_angle = n / (ntk_lam * (beta ** i))
        lr_angle = n / ((s ** i) * (beta ** i))
        print(
            f"  dim i={i:2d} at n={n}: true NTK-aware angle = {ntk_angle:.6f} rad  "
            f"vs LongRoPE s^i angle = {lr_angle:.3e} rad"
        )
    assert abs(s ** 0 - 1.0) < 1e-12 and abs(ntk_63 - s) < 1e-12

    print()
    print("=== Data Integrity Check ===")
    max_rel = 0.0
    for i in range(d // 2):
        lr_lam = s ** i
        ntk_lam = s ** (2.0 * i / (d - 2))
        expected_ratio = s ** (i * (d - 4) / (d - 2))
        rel = abs((lr_lam / ntk_lam) - expected_ratio) / expected_ratio
        max_rel = max(max_rel, rel)
    print(f"  across i=0..63, max relative error from (s^i / s^(2i/(d-2))) == s^(i*(d-4)/(d-2)) is {max_rel:.2e}")
    assert max_rel < 1e-12


if __name__ == "__main__":
    main()
