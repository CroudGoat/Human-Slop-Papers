import math


def wavelengths(d_model: int) -> list[float]:
    return [2.0 * math.pi * (10000.0 ** (2.0 * i / d_model)) for i in range(d_model // 2)]


def pe_vec(pos: float, d_model: int) -> list[float]:
    v = []
    for i in range(d_model // 2):
        w = 1.0 / (10000.0 ** (2.0 * i / d_model))
        v.append(math.sin(pos * w))
        v.append(math.cos(pos * w))
    return v


def main() -> None:
    claimed_top = 2.0 * math.pi * 10000.0
    print("=== PART 1: Sec. 3.5 claimed wavelength range [2*pi, 10000*2*pi] ===")
    print(f"  2*pi = {2.0 * math.pi:.6f}, claimed 10000*2*pi = {claimed_top:.6f}")
    print(f"  {'d_model':>8} {'lam_min/2pi':>12} {'lam_max/2pi':>13} {'claimed':>9} {'shortfall':>10} {'octaves':>9} {'claim_oct':>10}")
    for d in (2, 4, 8, 32, 64, 128, 512, 1024, 4096):
        lam = wavelengths(d)
        r_min = lam[0] / (2.0 * math.pi)
        r_max = lam[-1] / (2.0 * math.pi)
        shortfall_pct = (1.0 - r_max / 10000.0) * 100.0
        oct_actual = math.log2(lam[-1] / lam[0])
        oct_claim = math.log2(10000.0)
        print(f"  {d:>8} {r_min:>12.4f} {r_max:>13.4f} {10000.0:>9.1f} {shortfall_pct:>9.3f}% {oct_actual:>9.4f} {oct_claim:>10.4f}")
        assert r_max < 10000.0

    d = 512
    lam_512 = wavelengths(d)
    r_512 = lam_512[-1] / (2.0 * math.pi)
    print()
    print(f"  base model d_model={d} (max index i={d // 2 - 1}):")
    print(f"    actual  lam_max = 2*pi * 10000^(510/512) = {lam_512[-1]:.6f} ({r_512:.4f} * 2*pi)")
    print(f"    claimed lam_max = 2*pi * 10000           = {claimed_top:.6f} (shortfall {claimed_top - lam_512[-1]:.6f}, {(1.0 - r_512 / 10000.0) * 100:.3f}%)")
    assert abs(r_512 - 9646.616199) < 1e-4

    print()
    print("=== Matched Control: Relative-position linear transformation M_k PE_pos == PE_(pos+k) ===")
    d_ctrl, pos, k = 8, 37.0, 5.0
    a, b = pe_vec(pos, d_ctrl), pe_vec(pos + k, d_ctrl)
    max_err = 0.0
    for i in range(d_ctrl // 2):
        w = 1.0 / (10000.0 ** (2.0 * i / d_ctrl))
        c, s = math.cos(k * w), math.sin(k * w)
        e0 = a[2 * i] * c + a[2 * i + 1] * s
        e1 = -a[2 * i] * s + a[2 * i + 1] * c
        max_err = max(max_err, abs(e0 - b[2 * i]), abs(e1 - b[2 * i + 1]))
    print(f"  d_model={d_ctrl}, pos={pos}, k={k}: max |M_k PE_pos - PE_(pos+k)| = {max_err:.3e} (exact)")
    assert max_err < 1e-14

    print()
    print("=== Data Integrity Check ===")
    # Verify exact geometric ratio step 10000^(2/d) across all adjacent pairs in d_model=512
    step = 10000.0 ** (2.0 / d)
    max_ratio_err = max(abs((lam_512[j + 1] / lam_512[j]) - step) / step for j in range(len(lam_512) - 1))
    print(f"  d_model=512: max adjacent geometric step residual = {max_ratio_err:.2e}, d=4 exact r_max = {wavelengths(4)[-1]/(2*math.pi):.1f}")
    assert max_ratio_err < 1e-14 and abs(wavelengths(4)[-1] / (2.0 * math.pi) - 100.0) < 1e-12


if __name__ == "__main__":
    main()
