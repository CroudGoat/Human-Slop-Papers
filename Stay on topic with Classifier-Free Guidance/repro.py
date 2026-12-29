"""arXiv:2306.17806v1 Eq.(6): autoregressive CFG is NOT the sequence-level tilt.

The paper claims P^(w|c) proportional to p_c(w)^g / p_u(w)^(g-1) for token
sequences. In autoregressive decoding the per-step renormalisation constant
Z_i depends on the prefix w_{<i}, so the proportionality constant is
sequence-dependent. Exact rational arithmetic throughout (gamma = 2).
"""
from fractions import Fraction as F


def tilt_step(a, b, g=2):
    """Per-step CFG ratio r_i(v) = p_c(v)^g / p_u(v)^(g-1)."""
    return a ** g / b ** (g - 1)


def cfg_prob(steps, seq, g=2):
    """P^(w|c) under per-step renormalised autoregressive CFG."""
    p = F(1)
    for i, t in enumerate(seq):
        r = {v: tilt_step(a, b, g) for v, (a, b) in steps[i].items()}
        Z = sum(r.values())
        p *= r[t] / Z
    return p


def seq_tilt(steps, seq, g=2):
    """Sequence-level tilt of Eq.(6): p_c(w)^g / p_u(w)^(g-1)."""
    pc, pu = F(1), F(1)
    for i, t in enumerate(seq):
        a, b = steps[i][t]
        pc *= a
        pu *= b
    return pc ** g / pu ** (g - 1)


def build(A, B, ca, ua, cb, ub):
    """Two-token binary model: (conditional, unconditional) next-token probs."""
    return [
        {"a": (A, B), "b": (1 - A, 1 - B)},
        {"a": (ca, ua), "b": (1 - ca, 1 - ua)},   # prefix 'a'
        {"a": (cb, ub), "b": (1 - cb, 1 - ub)},   # prefix 'b'
    ]


def steps_for(cfg, seq):
    return [cfg[0], cfg[1] if seq[0] == "a" else cfg[2]]


SEQS = [("a", "a"), ("a", "b"), ("b", "a"), ("b", "b")]

print("=== Counterexample A: the proportionality constant is sequence-dependent ===\n")
cfg = build(F(4, 5), F(1, 2), F(1, 10), F(9, 10), F(1, 2), F(1, 2))
print("  step 1 : P(a|c)=4/5 P(b|c)=1/5 | P(a)=P(b)=1/2")
print("  after a: P(a|a,c)=1/10 P(b|a,c)=9/10 | P(a|a)=9/10 P(b|a)=1/10")
print("  after b: P(a|b,c)=P(b|b,c)=1/2 | P(a|b)=P(b|b)=1/2\n")
print(f"  {'w':>4} {'CFG-sampled P^(w|c)':>21} {'tilt p_c^2/p_u':>17} {'ratio':>13}")
act, til, ratio = {}, {}, {}
for s in SEQS:
    st = steps_for(cfg, s)
    act[s] = cfg_prob(st, s)
    til[s] = seq_tilt(st, s)
    ratio[s] = act[s] / til[s]
    print(f"  {''.join(s):>4} {float(act[s]):21.8f} {float(til[s]):17.8f} {float(ratio[s]):13.8f}")

assert ratio[("a", "a")] == F(225, 2482)
assert ratio[("a", "b")] == F(225, 2482)
assert ratio[("b", "a")] == F(25, 34)
assert ratio[("b", "b")] == F(25, 34)
spread = ratio[("b", "a")] / ratio[("a", "a")]
print(f"\n  Eq.(6) requires ONE constant; observed {len(set(ratio.values()))} distinct values.")
print(f"  spread max/min = {float(spread):.6f} = 73/9 (prefix-'a' renormaliser Z_2).")
assert spread == F(73, 9)
assert act[("b", "a")] / act[("a", "a")] == F(365, 16)
assert til[("b", "a")] / til[("a", "a")] == F(45, 16)
r_pred = til[("b", "a")] / til[("a", "a")]
r_true = act[("b", "a")] / act[("a", "a")]
print(f"  Eq.(6) predicts P^(ba)/P^(aa) = {float(r_pred):.6f}; actual CFG = {float(r_true):.6f}")
print(f"  Eq.(6) understates the ratio by {float(r_true / r_pred):.6f}x")
assert r_true / r_pred == F(73, 9)

print("\n=== Counterexample B: rank reversal between Eq.(6) tilt and actual CFG ===\n")
cfg2 = build(F(1, 2), F(3, 10), F(3, 10), F(3, 10), F(1, 10), F(9, 10))
print("  step 1 : P(a|c)=P(b|c)=1/2 | P(a)=3/10 P(b)=7/10")
print("  after a: P(a|a,c)=3/10 | P(a|a)=3/10   (this step has Z_i = 1)")
print("  after b: P(a|b,c)=1/10 P(b|b,c)=9/10 | P(a|b)=9/10 P(b|b)=1/10\n")
act2, til2 = {}, {}
for s in SEQS:
    st = steps_for(cfg2, s)
    act2[s] = cfg_prob(st, s)
    til2[s] = seq_tilt(st, s)
zt = sum(til2.values())
pt = {s: til2[s] / zt for s in SEQS}
print(f"  {'w':>4} {'Eq.(6) tilt (norm.)':>21} {'actual CFG P^(w|c)':>21}")
for s in SEQS:
    print(f"  {''.join(s):>4} {float(pt[s]):21.8f} {float(act2[s]):21.8f}")
print(f"\n  Eq.(6) ordering : P(bb)={float(pt[('b','b')]):.6f} > P(ab)={float(pt[('a','b')]):.6f}")
print(f"  actual CFG       : P(ab)={float(act2[('a','b')]):.6f} > P(bb)={float(act2[('b','b')]):.6f}")
assert til2[("b", "b")] > til2[("a", "b")]
assert act2[("a", "b")] > act2[("b", "b")]
assert til2[("b", "b")] == F(81, 28)
assert til2[("a", "b")] == F(7, 12)
assert act2[("a", "b")] == F(49, 100)
assert act2[("b", "b")] == F(2187, 7300)
print("  -> ordering FLIPS: Eq.(6) ranks bb above ab, sampling ranks ab above bb.")

print("\n=== Control: at gamma=1 and gamma=0 the identity is exact (Z_i = 1) ===\n")
print(f"  {'gamma':>7} {'max |cfg - tilt|':>20}  verdict")
for g in (0, 1):
    worst = F(0)
    for c in (cfg, cfg2):
        for s in SEQS:
            st = steps_for(c, s)
            worst = max(worst, abs(cfg_prob(st, s, g) - seq_tilt(st, s, g)))
    verdict = "EXACT" if worst == 0 else "VIOLATED"
    print(f"  {g:>7} {float(worst):>20.10f}  {verdict}")
    assert worst == 0
print("\n  => the sequence-level identity holds only at the endpoints gamma in {0,1};")
print("     for the recommended guidance strengths (gamma=2) Eq.(6) fails because")
print("     the per-step renormaliser Z_i(w_{<i}) is prefix-dependent.")
