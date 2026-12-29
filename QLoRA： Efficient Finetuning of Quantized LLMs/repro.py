import math

# Paper's printed NF4 values (Appendix E, "NormalFloat 4-bit data type")
NF4 = [
    -1.0, -0.6961928009986877, -0.5250730514526367, -0.39491748809814453,
    -0.28444138169288635, -0.18477343022823334, -0.09105003625154495, 0.0,
    0.07958029955625534, 0.16093020141124725, 0.24611230194568634,
    0.33791524171829224, 0.44070982933044434, 0.5626170039176941,
    0.7229568362236023, 1.0,
]


def Phi(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def ppf(p: float) -> float:
    if p <= 0.0:
        return float("-inf")
    if p >= 1.0:
        return float("inf")
    lo, hi = -12.0, 12.0
    for _ in range(300):
        mid = 0.5 * (lo + hi)
        if Phi(mid) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def mse(code: list[float]) -> float:
    b = [-12.0] + [0.5 * (code[i] + code[i + 1]) for i in range(len(code) - 1)] + [12.0]
    D = 1.0  # E[X^2] for N(0, 1)
    for j, c in enumerate(code):
        a, bb = b[j], b[j + 1]
        p = Phi(bb) - Phi(a)
        m1 = (math.exp(-0.5 * a * a) - math.exp(-0.5 * bb * bb)) / math.sqrt(2.0 * math.pi)
        D += -2.0 * c * m1 + c * c * p
    return D


def lloyd_max(L: int = 16, iters: int = 5000) -> list[float]:
    c = [ppf((i + 0.5) / L) for i in range(L)]
    for _ in range(iters):
        b = [-12.0] + [0.5 * (c[i] + c[i + 1]) for i in range(L - 1)] + [12.0]
        nc = []
        for j in range(L):
            a, bb = b[j], b[j + 1]
            p = Phi(bb) - Phi(a)
            m1 = (math.exp(-0.5 * a * a) - math.exp(-0.5 * bb * bb)) / math.sqrt(2.0 * math.pi)
            nc.append(m1 / p)
        c = nc
    return sorted(c)


def main() -> None:
    print("=== PART 1: Sec. 3 defining equation vs printed Appendix E NF4 table ===")
    q = [0.5 * (ppf(i / 17.0) + ppf((i + 1) / 17.0)) for i in range(16)]
    print(f"  literal q_0 = 0.5*(Q(0) + Q(1/17)) = {q[0]} (ill-defined as finite codeword)")
    asym_err = max(abs(q[j] + q[16 - j]) for j in range(1, 8))
    print(f"  finite q_1..q_15 symmetry: max |q_j + q_(16-j)| = {asym_err:.2e}")
    print(f"  printed Appendix NF4 asymmetry: NF4[1]={NF4[1]:.6f} vs NF4[14]={NF4[14]:.6f} (sum={NF4[1]+NF4[14]:+.6f})")
    assert math.isinf(q[0]) and q[0] < 0 and asym_err < 1e-14 and abs(NF4[1] + NF4[14]) > 0.02

    off = 0.9677083
    pos = [ppf(off + (0.5 - off) * i / 8) for i in range(8)]
    neg = [-ppf(off + (0.5 - off) * i / 7) for i in range(7)]
    gen = sorted(neg + [0.0] + pos)
    scale = max(abs(v) for v in gen)
    gen_norm = [v / scale for v in gen]
    repro_err = max(abs(a - b) for a, b in zip(gen_norm, NF4))
    print(f"  bitsandbytes create_normal_map(offset={off}) max abs err vs printed NF4 = {repro_err:.2e} (scale={scale:.6f})")
    assert repro_err < 2e-7

    print()
    print("=== PART 2: Unequal nearest-value bin occupancy under N(0,1) ===")
    bnd = [float("-inf")] + [0.5 * (NF4[i] + NF4[i + 1]) for i in range(15)] + [float("inf")]
    mass = [Phi(bnd[i + 1]) - Phi(bnd[i]) for i in range(16)]
    min_m, max_m = min(mass), max(mass)
    ratio = max_m / min_m
    print(f"  nearest-value bin mass: min={min_m:.5f} (bin {mass.index(min_m)}), max={max_m:.5f} (bin {mass.index(max_m)}), ratio={ratio:.2f}x")
    print(f"  paper claims equal occupancy 1/16 = {1/16:.5f} -> FALSIFIED")
    assert abs(sum(mass) - 1.0) < 1e-12 and ratio > 6.19

    print()
    print("=== PART 3: Suboptimality vs 16-level Gaussian Lloyd-Max ===")
    lm = lloyd_max()
    qt_unnorm = sorted(ppf((2 * i + 1) / 32.0) for i in range(16))
    qt_norm = [v / max(abs(qt_unnorm[0]), qt_unnorm[-1]) for v in qt_unnorm]
    nf4_unnorm = [v * scale for v in NF4]
    D_nf_norm = mse(NF4)
    D_qt_norm = mse(qt_norm)
    D_nf_scaled = mse(nf4_unnorm)
    D_qt_unnorm = mse(qt_unnorm)
    D_lm = mse(lm)
    print(f"  printed NF4 ([-1, 1]):               D = {D_nf_norm:.6f}")
    print(f"  equal-mass quantile ([-1, 1]):       D = {D_qt_norm:.6f}")
    print(f"  printed NF4 * ppf(0.9677083):        D = {D_nf_scaled:.6f}")
    print(f"  equal-mass quantile (unnormalized):  D = {D_qt_unnorm:.6f}")
    print(f"  Lloyd-Max (MSE-optimal, control):    D = {D_lm:.6f}")
    print(f"  Lloyd-Max reduces MSE by {100.0 * (1.0 - D_lm / D_nf_scaled):.1f}% vs scaled NF4 and {100.0 * (1.0 - D_lm / D_nf_norm):.1f}% vs [-1, 1] NF4")
    assert D_lm < 0.0096 and D_nf_scaled > 2.4 * D_lm and D_nf_norm > 15.0 * D_lm

    print()
    print("=== Data Integrity Check ===")
    # Verify Lloyd-Max satisfies centroid stationarity condition max |c_j - E[X|bin_j]| < 1e-12
    b_lm = [-12.0] + [0.5 * (lm[i] + lm[i + 1]) for i in range(15)] + [12.0]
    max_cent_err = 0.0
    for j, c in enumerate(lm):
        a, bb = b_lm[j], b_lm[j + 1]
        p = Phi(bb) - Phi(a)
        m1 = (math.exp(-0.5 * a * a) - math.exp(-0.5 * bb * bb)) / math.sqrt(2.0 * math.pi)
        max_cent_err = max(max_cent_err, abs(c - m1 / p))
    print(f"  sum(NF4 bin masses) = {sum(mass):.12f}, Lloyd-Max centroid residual = {max_cent_err:.2e}")
    assert max_cent_err < 1e-12


if __name__ == "__main__":
    main()
