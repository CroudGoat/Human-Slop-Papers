"""Lightning Attention-2 (arXiv:2401.04658v2): forward Lambda contradiction and
backward exponent defect.  Exact Fractions, lambda = 1/2, B = 2, n = 4, q = k = v = 1.

Eq.(3) ground truth:  o_t = q_t * sum_{s<=t} lambda^{t-s} k_s v_s.
Eq.(7) scalar tiling: o_{tB+r} = intra + lambda^r * q * KV_{(t-1)B}  (consistent with Eq.(3)).
Eq.(9) prints        Lambda = diag{1, ..., lambda^{B-1}},  Algorithm 1 uses
                     Lambda = diag{lambda, ..., lambda^B}  -- only the latter matches.
Backward Eq.(16)/(18): the printed split uses exponent lambda^{tB+r-s}; the correct
exponent from Eq.(16) line 1 is lambda^{s-(t-1)B-r}.
"""
from fractions import Fraction as F

lam, B, n = F(1, 2), 2, 4

# ground truth Eq.(3): o_t = sum_{s<=t} lambda^{t-s}
o_true = [sum(lam ** (t_ - s) for s in range(t_ + 1)) for t_ in range(n)]
kv = [F(0)] * n
for t_ in range(n):
    kv[t_] = lam * (kv[t_ - 1] if t_ else F(0)) + F(1)
assert o_true == [F(1), F(3, 2), F(7, 4), F(15, 8)]
print(f"Settings: lambda=1/2, block size B={B}, d=1, n={n}, q=k=v=1 (exact Fractions)")
print(f"Eq.(3) ground truth:        o = {[str(x) for x in o_true]}")

# Eq.(7): o_{tB+r} = intra + lambda^r * q * kv_{tB}, 1 <= r <= B
o7 = []
for t_ in range(n):
    blk, rr = t_ // B, (t_ % B) + 1
    intra = sum(lam ** (t_ - s) for s in range(blk * B, t_ + 1))
    inter = lam ** rr * kv[blk * B - 1] if blk >= 1 else F(0)
    o7.append(intra + inter)
assert o7 == o_true
print(f"Eq.(7) scalar tiling:       o = {[str(x) for x in o7]}   == Eq.(3): True")

# Eq.(8) with the printed Lambda = diag{1, ..., lambda^{B-1}}
o8 = []
for t_ in range(n):
    blk, rr = t_ // B, (t_ % B) + 1
    intra = sum(lam ** (rr - tt) for tt in range(1, rr + 1))
    Lam = lam ** (rr - 1)
    inter = Lam * kv[blk * B - 1] if blk >= 1 else F(0)
    o8.append(intra + inter)
assert o8 == [F(1), F(3, 2), F(5, 2), F(9, 4)]
print(f"Eq.(8) with printed Lambda: o = {[str(x) for x in o8]}   == Eq.(3): False")
for t_ in range(n):
    if o8[t_] != o_true[t_]:
        print(f"   position {t_+1}: Eq.(8) gives {o8[t_]}, Eq.(7)/(3) require {o_true[t_]}")

# with the Algorithm-1 Lambda = diag{lambda, ..., lambda^B}
o8b = []
for t_ in range(n):
    blk, rr = t_ // B, (t_ % B) + 1
    intra = sum(lam ** (rr - tt) for tt in range(1, rr + 1))
    inter = lam ** rr * kv[blk * B - 1] if blk >= 1 else F(0)
    o8b.append(intra + inter)
assert o8b == o_true
print(f"Eq.(8) with Alg.1 Lambda={{lambda..lambda^{B}}}: o = {[str(x) for x in o8b]}"
      f"   == Eq.(3): True")
assert lam ** (B - 1) != lam ** B
print("-> the paper prints TWO contradictory Lambda definitions: Eq.(9) says")
print("   diag{1,...,lambda^{B-1}}; Algorithm 1 says diag{lambda,...,lambda^B}.")
print("   Only Algorithm 1's is consistent with the paper's own Eq.(7).")

# backward pass: Eq.(16) second line contradicts its own first line
print("\nBackward pass, dk at position 1 (t=1, r=1, block 1):")
dkv1 = sum(lam ** (s - B) for s in range(B + 1, n + 1))
dk_true = sum(lam ** (s - 1) for s in range(1, n + 1))
intra_printed = sum(lam ** (B + 1 - s) for s in range(1, B + 1))
inter_printed = lam ** (B - 1) * dkv1
assert dk_true == F(15, 8) and intra_printed + inter_printed == F(9, 8)
print(f"   Eq.(16) line 1 (correct gradient):      dk_1 = {dk_true}")
print(f"   Eq.(16) line 2 (printed split):         intra {intra_printed} + inter {inter_printed}"
      f" = {intra_printed + inter_printed}")
print("   -> line 2 does not follow from line 1 (exponent lambda^{tB+r-s} should be")
print("      lambda^{s-(t-1)B-r}); the same defect is in Eq.(18) for dV.")
