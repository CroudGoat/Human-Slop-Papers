"""arXiv:1310.4546v1 Eq.(5): the subsampling discard probability leaves [0, 1].

The paper defines the probability of DISCARDING a word w_i as
    P(w_i) = 1 - sqrt(t / f(w_i))
with t ~ 1e-5 and f a corpus frequency (count / total tokens). But for every
word with f(w_i) < t the square root exceeds 1, so Eq.(5) yields a NEGATIVE
"probability", and its complement 1 - P (the retained share) exceeds 1.
"""
import math

t = 1.0e-5  # paper: "t is a chosen threshold, typically around 10^-5"


def p_discard(f):
    """Eq.(5): P(w_i) = 1 - sqrt(t / f(w_i))."""
    return 1.0 - math.sqrt(t / f)


print("=== word2vec Eq.(5): P(w_i) = 1 - sqrt(t/f(w_i)), t = 1e-5 ===")
print("f is a corpus frequency (count/total); a probability must lie in [0, 1].\n")
print(f"{'f(w_i)':>12} {'f/t':>10} {'P(discard) Eq.5':>18} {'1-P retained':>15} {'f*(1-P)':>12}")
for ft in (0.01, 0.1, 0.25, 0.5, 1.0, 2.0, 10.0, 100.0, 1000.0):
    f = ft * t
    p = p_discard(f)
    print(f"{f:>12.3e} {ft:>10.2f} {p:>18.9f} {1 - p:>15.9f} {f * (1 - p):>12.3e}")

assert p_discard(0.25 * t) == -1.0                 # exact: sqrt(4) = 2
assert p_discard(0.01 * t) == -9.0                 # exact: sqrt(100) = 10
assert all(p_discard(ft * t) < 0 for ft in (0.01, 0.1, 0.25, 0.5))
assert p_discard(4 * t) == 0.5                     # control: f >= t stays in [0, 1]
assert all(0 <= p_discard(ft * t) < 1 for ft in (1.0, 2.0, 10.0, 100.0, 1000.0))

print("\n--- Where Eq.(5) leaves [0, 1] ---")
print("P(w_i) < 0 exactly when f(w_i) < t (since sqrt(t/f) > 1),")
print("and 1 - P(w_i) > 1 exactly when f(w_i) < t.")
lo, hi = 0.0, t
for _ in range(200):
    mid = (lo + hi) / 2
    if p_discard(mid) < 0.0:
        lo = mid
    else:
        hi = mid
print(f"bisection on P(f) = 0 -> f* = {lo:.17e}  (t = {t:.0e})")
assert abs(lo - t) < 1e-20

print("\n--- How much of a Zipf vocabulary falls in f < t ? ---")


def zipf_counts(N, V, s):
    w = [r ** (-s) for r in range(1, V + 1)]
    Z = sum(w)
    return [N * x / Z for x in w]


for N, V, s in [(1e9, 50000, 1.0), (1e9, 100000, 1.0), (1e9, 50000, 1.2), (1e8, 30000, 1.0)]:
    counts = zipf_counts(N, V, s)
    freqs = [c / N for c in counts]
    bad = [f for f in freqs if f < t]
    bad_tokens = sum(c for c, f in zip(counts, freqs) if f < t)
    print(f"N={N:.0e} V={V} s={s}: types with f<t = {len(bad):>6}/{V} "
          f"({100 * len(bad) / V:5.2f}% of types), "
          f"{100 * bad_tokens / N:5.2f}% of tokens")

print("\n--- Why Eq.(5) leaves [0, 1] without reversing ranking or boosting rare words ---")
print("Paper: subsampling 'aggressively subsamples words whose frequency is")
print("greater than t while preserving the ranking of the frequencies.'")
f1, f2 = 1.0e-7, 1.0e-6
print(f"\nf = 1e-6 < t: discard probability Eq.(5) = {p_discard(f2):.6f}  <- not in [0, 1]")
print(f"               algebraic 1-P            = {1 - p_discard(f2):.6f}  <- > 1")
print("               In sampling, P < 0 simply means NEVER discarded (effective keep = 1),")
print("               so it does NOT boost rare words; moreover sqrt(t*f) is strictly")
print(f"               monotone in f (sqrt(t*1e-7)={math.sqrt(t*f1):.3e} < sqrt(t*1e-6)={math.sqrt(t*f2):.3e}),")
print("               so frequency ranking is never reversed.")
assert math.sqrt(t * f1) < math.sqrt(t * f2)

# Reference C implementation (word2vec.c): keep probability (sqrt(f/t) + 1) * (t/f) = sqrt(t/f) + t/f
def p_keep_c(f):
    return math.sqrt(t / f) + t / f

print(f"\nword2vec.c keep probability P_keep = sqrt(t/f) + t/f:")
print(f"  at f=1e-6 (< t): P_keep = {p_keep_c(f2):.6f} > 1 (never discarded)")
print(f"  at f=4t   (> t): P_keep = {p_keep_c(4 * t):.6f} in (0, 1)")
assert p_keep_c(f2) > 1.0 and 0.0 < p_keep_c(4 * t) < 1.0
print("control: for f >= t Eq.(5) is a valid [0,1) discard probability,")
print(f"e.g. f = 4t -> P = {p_discard(4 * t):.1f}, f = 100t -> P = {p_discard(100 * t):.3f}.")
