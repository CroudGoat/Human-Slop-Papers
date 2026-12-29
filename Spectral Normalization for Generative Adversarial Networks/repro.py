"""Spectral Normalization for GANs (arXiv:1802.05957v1) - Eq. (1), (4), (5) & fn. 3.

Counterexample to 1-Lipschitzness of convolutional layers under reshaped-matrix
spectral normalization:
  Reshaping a 3x3 single-channel kernel W to a 1x9 matrix gives sigma(reshape W) = 3
  for the all-ones kernel, whereas the true padded-Toeplitz operator norm is
  sigma(T) = 9 (circular) / 8.290859 (zero-padded N=8). Normalizing W by sigma(reshape W)
  leaves layer Lipschitz constant >= 3 > 1, falsifying Eq. (5) and footnote 3's
  "predefined K" claim (ratio ranges from 1.0000 to 3.0000 across 3x3 kernels).

Pure stdlib, deterministic.
"""
from fractions import Fraction
import math


def conv(h: list[float], w: list[float], ci: int, co: int, n: int, k: int, mode: str) -> list[float]:
    p = k // 2
    out = [0.0] * (co * n * n)
    for o in range(co):
        for i in range(n):
            for j in range(n):
                s = 0.0
                for c in range(ci):
                    for a in range(k):
                        ii = i + a - p
                        for b in range(k):
                            jj = j + b - p
                            if mode == "circ":
                                ii %= n
                                jj %= n
                            elif ii < 0 or ii >= n or jj < 0 or jj >= n:
                                continue
                            s += w[(o * ci + c) * k * k + a * k + b] * h[c * n * n + ii * n + jj]
                out[o * n * n + i * n + j] = s
    return out


def conv_adj(y: list[float], w: list[float], ci: int, co: int, n: int, k: int, mode: str) -> list[float]:
    p = k // 2
    out = [0.0] * (ci * n * n)
    for c in range(ci):
        for u in range(n):
            for v in range(n):
                s = 0.0
                for o in range(co):
                    for a in range(k):
                        for b in range(k):
                            ii = u - a + p
                            jj = v - b + p
                            if mode == "circ":
                                ii %= n
                                jj %= n
                            elif ii < 0 or ii >= n or jj < 0 or jj >= n:
                                continue
                            s += w[(o * ci + c) * k * k + a * k + b] * y[o * n * n + ii * n + jj]
                out[c * n * n + u * n + v] = s
    return out


def norm(v: list[float]) -> float:
    return math.sqrt(math.fsum(t * t for t in v))


def start_vec(length: int) -> list[float]:
    x, v = 987654321, []
    for _ in range(length):
        x = (1103515245 * x + 12345) % (1 << 31)
        v.append(x / (1 << 31) - 0.5)
    return v


def sigma_T(w: list[float], ci: int, co: int, n: int, k: int, mode: str, iters: int = 300) -> float:
    v = start_vec(ci * n * n)
    nv = norm(v)
    v = [t / nv for t in v]
    nz = 0.0
    for _ in range(iters):
        z = conv_adj(conv(v, w, ci, co, n, k, mode), w, ci, co, n, k, mode)
        nz = norm(z)
        v = [t / nz for t in z]
    return math.sqrt(nz)


def report(ci: int, co: int, n: int, k: int, mode: str, label: str) -> float:
    w = [1.0] * (co * ci * k * k)
    ones = [1.0] * (ci * n * n)
    sw = math.sqrt(co * ci * k * k)
    st = sigma_T(w, ci, co, n, k, mode)
    amp = norm(conv(ones, w, ci, co, n, k, mode)) / norm(ones)
    ratio = st / sw
    print(f"  {label}: d_in={ci} d_out={co} k={k} N={n} all-ones kernel")
    print(f"    sigma(reshape W)           = {sw:.6f}")
    print(f"    sigma(T) (power iteration) = {st:.6f}")
    print(f"    witness ||T*1||/||1||      = {amp:.6f}")
    print(f"    sigma(T)/sigma(reshape W)  = {ratio:.6f} (predicted k={k})")
    print(f"    after Eq.(4): layer Lip    = {ratio:.6f} vs claimed bound 1.000000")
    assert ratio > 2.5
    return ratio


def main() -> None:
    n = 8
    k = 3
    print("=" * 78)
    print("Spectral Normalization (arXiv:1802.05957v1, Sec 2.1 Eq.(4)-(5) & Sec 4.1 fn.3)")
    print("=" * 78)

    # Data integrity: adjoint sanity check
    w_chk = [1.0] * (k * k)
    h_chk = [((i * 7) % 13) / 13.0 - 0.5 for i in range(n * n)]
    y_chk = [((i * 5) % 11) / 11.0 - 0.4 for i in range(n * n)]
    lhs = math.fsum(a * b for a, b in zip(conv(h_chk, w_chk, 1, 1, n, k, "zero"), y_chk))
    rhs = math.fsum(a * b for a, b in zip(h_chk, conv_adj(y_chk, w_chk, 1, 1, n, k, "zero")))
    assert abs(lhs - rhs) < 1e-12
    print("Adjoint check (<Th, y> vs <h, T^T y>): PASS (< 1e-12)")

    print()
    r_circ = report(1, 1, n, k, "circ", "circular padding (exact eigenvector 1)")
    exact_t1 = conv([1.0] * (n * n), [1.0] * (k * k), 1, 1, n, k, "circ")[0]
    assert exact_t1 == 9.0
    assert Fraction(int(exact_t1), k) == Fraction(3, 1)
    print(f"    exact rational check: (T*1)_00 = {int(exact_t1)}, sigma(reshape W) = {k}, ratio = {Fraction(int(exact_t1), k)}")

    print()
    r_zero = report(1, 1, n, k, "zero", "zero padding 'same' (paper setting)")

    print()
    report(2, 2, n, k, "circ", "multi-channel circular")

    print("\nZero padding, all-ones 3x3 kernel vs feature-map size N:")
    for nn in (8, 16, 32):
        st = sigma_T([1.0] * (k * k), 1, 1, nn, k, "zero", iters=400)
        print(f"  N={nn:2d}: sigma(T)={st:8.6f}  ratio sigma(T)/sigma(W)={st / 3.0:8.6f}")

    print("\nViolation factor vs kernel size k (circular padding, 1 channel, all-ones):")
    one1 = [1.0] * (n * n)
    for kk in range(2, 7):
        ww = [1.0] * (kk * kk)
        amp = norm(conv(one1, ww, 1, 1, n, kk, "circ")) / norm(one1)
        sw_k = math.sqrt(kk * kk)
        print(f"  k={kk}: sigma(T)={amp:7.4f}  sigma(reshape W)={sw_k:7.4f}  ratio={amp / sw_k:6.4f}")
        assert abs(amp / sw_k - kk) < 1e-12

    print("\nFootnote 3 test ('only differ by some predefined K', k=3 circular):")
    sweep = {
        "all-ones": [1.0] * 9,
        "centre delta": [0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0],
        "horizontal edge": [-1.0, -2.0, -1.0, 0.0, 0.0, 0.0, 1.0, 2.0, 1.0],
        "vertical edge": [-1.0, 0.0, 1.0, -2.0, 0.0, 2.0, -1.0, 0.0, 1.0],
        "checkerboard": [1.0, -1.0, 1.0, -1.0, 1.0, -1.0, 1.0, -1.0, 1.0],
        "uniform noise": [0.3, -0.7, 1.1, -0.2, 0.9, -1.3, 0.5, 0.4, -0.8],
    }
    ratios = {}
    for label, ww in sweep.items():
        sw = math.sqrt(math.fsum(t * t for t in ww))
        st = sigma_T(ww, 1, 1, n, k, "circ", iters=400)
        ratios[label] = st / sw
        print(f"  {label:16s}: sigma(W)={sw:7.4f}  sigma(T)={st:7.4f}  ratio={st / sw:6.4f}")
    assert abs(ratios["centre delta"] - 1.0) < 1e-12
    assert abs(ratios["all-ones"] - 3.0) < 1e-12

    print("\nMatched Control (normalize by true Toeplitz operator norm sigma(T)):")
    w_true_norm = [1.0 / 9.0] * 9
    st_ctrl = sigma_T(w_true_norm, 1, 1, n, k, "circ", iters=400)
    assert abs(st_ctrl - 1.0) < 1e-12
    print(f"  all-ones / sigma(T): sigma(T_norm) = {st_ctrl:.6f} (1-Lipschitz PASS (< 1e-12))")
    print(f"  centre delta (k=3):  sigma(T)/sigma(W) = {ratios['centre delta']:.6f} (exact match PASS (< 1e-12))")

    print(
        f"\nVERDICT: SN-normalized 3x3 all-ones conv layer violates 1-Lipschitz bound by "
        f"{r_circ:.3f}x (circular) / {r_zero:.3f}x (zero pad); ratio varies 1.0000..3.0000 across kernels."
    )


if __name__ == "__main__":
    main()
