"""Native Sparse Attention (arXiv:2502.11089v1), Eq.(7)/(9) compression audit.

Eq.(7) defines compression windows [i*d+1, i*d+l] for 1 <= i <= floor((t-l)/d)
while claiming d < l avoids information loss; the printed bound 1 <= i leaves the
first d tokens in no window.  Eq.(9) aggregates p^cmp_k at k = (l'/d)j + m + n
(m < l'/d, n < l/d) as the importance of selection block j; the index exceeds the
p^cmp length floor((t-l)/d), repeats windows binomially instead of counting each
overlapping window once (importance 4/3 > 1 for uniform p^cmp), and the v2
'-m-n' variant still indexes negatively for j = 0.  Exact Fractions throughout.
"""
from fractions import Fraction as F

t, l, lp, d = 16, 8, 8, 2                     # d | l and d | l' as Eq.(9) requires
N_cmp = (t - l) // d                          # floor((t-l)/d) = 4

# -- 1a: Eq.(7) v1 "1 <= i <= floor((t-l)/d)": the first d tokens are never compressed --
win = [(i * d + 1, i * d + l) for i in range(1, N_cmp + 1)]
covered = set()
for a, b in win:
    covered.update(range(a, b + 1))
missing = [p for p in range(1, t + 1) if p not in covered]
assert missing == [1, 2]
print(f"[1a] Eq.(7), t={t}, l={l}, d={d}: windows (v1, i=1..{N_cmp}) = {win}")
print(f"     tokens never covered by ANY compression window: {missing}")
print("     paper claim: 'Usually, we adopt d < l to mitigate information fragmentation.'")
print("     -> under the printed '1 <= i' bound the first d tokens are excluded from the")
print("        compressed representation regardless of d<l; the claim is false as stated.")
print("     NOTE: Eq.(7) was fixed in arXiv:2502.11089v2 (27 Feb 2025), which changed the bound to '0 <= i'.")

# -- 1b: Eq.(9) v1 references p^cmp entries that do not exist --
idx = sorted(set(m + n for m in range(lp // d) for n in range(l // d)))
print(f"\n[1b] Eq.(8) says p^cmp has length floor((t-l)/d) = {N_cmp}.")
print(f"     Eq.(9) for the first selection block (j=0) needs indices {idx}")
print(f"     (with (m,n) multiplicities). Valid indices are 0..{N_cmp-1} (0-based)")
print(f"     or 1..{N_cmp} (1-based): under the 0-based reading {sorted(set(idx) - set(range(N_cmp)))}")
print(f"     do not exist; under the 1-based reading {sorted(set(idx) - set(range(1, N_cmp + 1)))} do not exist.")
assert max(idx) >= N_cmp and min(idx) < 1

# -- 1c: Eq.(9) v1 aggregates the wrong windows with wrong multiplicities --
t2 = 32
N2 = (t2 - l) // d
true_set = [c for c in range(N2) if (c * d + 1) <= lp and (c * d + l) >= 1]
mult = {}
for m in range(lp // d):
    for n in range(l // d):
        c = (lp // d) * 0 + m + n
        mult[c] = mult.get(c, 0) + 1
print(f"\n[1c] t={t2} (p^cmp length {N2}); selection block j=0 covers positions [1,{lp}].")
print(f"     windows overlapping block 0 (each once): {true_set}")
print(f"     Eq.(9) index multiset: {sorted(mult.items())}")
pu = F(1, N2)
eq9 = sum(k * pu for k in mult.values())
true_imp = F(len(true_set), N2)
assert eq9 == F(4, 3) and true_imp == F(1, 3) and eq9 > 1
print(f"     uniform p^cmp: TRUE importance = {len(true_set)}/{N2} = {true_imp}")
print(f"                    Eq.(9) importance = {sum(mult.values())}/{N2} = {eq9}  (> total mass 1!)")
p4 = [F(0)] * N2
p4[4] = F(1)
eq9_e4 = sum(k * p4[c] for c, k in mult.items() if c < N2)
assert eq9_e4 == 3
print(f"     p^cmp = e_4 (window 4 = positions [9,16], disjoint from block 0):")
print(f"     TRUE = 0;  Eq.(9) = {eq9_e4}  (disjoint window counted with multiplicity 3)")

# -- 1d: the v2 '-m-n' fix is still not the spatial-overlap aggregation --
multv2 = {}
for m in range(lp // d):
    for n in range(l // d):
        c = (lp // d) * 1 - m - n               # j = 1
        multv2[c] = multv2.get(c, 0) + 1
true_j1 = [c for c in range(N2) if (c * d + 1) <= 2 * lp and (c * d + l) >= lp + 1]
assert min(multv2) < 0 and 0 in multv2 and multv2[0] == 3
assert set(multv2) == set(range(-2, 5))
assert set(true_j1) - set(multv2) == {5, 6, 7}
print(f"\n[1d] v2 Eq.(9) uses p^cmp[(l'/d)j - m - n]; for block j=1 (positions [9,16]):")
print(f"     windows overlapping block 1 (each once): {true_j1}")
print(f"     v2 Eq.(9) index multiset: {sorted(multv2.items())}")
print(f"     -> window 0 (positions [1,8], disjoint from [9,16]) counted {multv2[0]}x; windows 1-4 counted")
print(f"        4,3,2,1x; overlapping windows 5,6,7 never counted; indices {min(multv2)},{min(multv2)+1} invalid.")
rng_j0 = sorted(set((lp // d) * 0 - m - n for m in range(lp // d) for n in range(l // d)))
neg = [c for c in rng_j0 if c < 0]
assert len(neg) == 6
print(f"     for j=0 the index range is {rng_j0}: {len(neg)} of 7 referenced entries do not exist.")
print("\n=> Eq.(7) was fixed in arXiv:2502.11089v2 (0 <= i), while Eq.(9) remains broken in v2:")
print("   neither v1 nor v2 is the spatial-overlap aggregation or computable as printed;")
print("   the correct rule sums p^cmp_c once per overlapping window c (importance 1/3 <= 1 for uniform p^cmp, 0 for e_4).")
