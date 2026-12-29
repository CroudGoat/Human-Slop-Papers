import Std

/- # Lightning Attention-2 (arXiv:2401.04658v2): contradictory Lambda and a wrong backward exponent
Verdict: COUNTEREXAMPLE PROVEN (Eq.(9) prints `Lambda = diag{1, ..., lambda^{B-1}}` while
Algorithm 1 uses `diag{lambda, ..., lambda^B}`; only the latter matches the paper's own
Eq.(7). With the printed Lambda the forward output at `lambda = 1/2, B = 2, q = k = v = 1`
is `[1, 3/2, 5/2, 9/4]` instead of Eq.(3)'s `[1, 3/2, 7/4, 15/8]` — `5/2` vs `7/4` at
position 3. In the backward pass, Eq.(16) line 2's split with the exponent
`lambda^{tB+r-s}` yields `9/8` while the paper's own line 1 yields `15/8`; Eq.(18) for
`dV` carries the same wrong exponent.) -/

namespace LightningAttention2

def lam : Rat := 1 / 2

/-- KV state, and Eq.(3)'s outputs with `q = k = v = 1`:
`kv_t = sum_{s<=t} lam^(t-s)`, i.e. `kv_0 = 1`, `kv_{t+1} = lam * kv_t + 1`. -/
def kv : Nat → Rat
  | 0 => 1
  | t + 1 => lam * kv t + 1

/-- Intra-block part of Eq.(7)/(8) at position `t` (0-based), block size `B = 2`:
`sum_{s in block(t), s <= t} lam^(t-s)`, at most two terms. -/
def intra7 (t : Nat) : Rat :=
  (if t / 2 * 2 ≤ t then lam ^ (t - t / 2 * 2) else 0)
    + (if t / 2 * 2 + 1 ≤ t then lam ^ (t - (t / 2 * 2 + 1)) else 0)

/-- Eq.(7): `o_t = intra + lam^r * KV_{block boundary}` with `r = t % 2 + 1` and the
inter-block state `kv (t/2*2 - 1)`. -/
def o7 (t : Nat) : Rat :=
  intra7 t + if t / 2 = 0 then 0 else lam ^ (t % 2 + 1) * kv (t / 2 * 2 - 1)

/-- Eq.(8) with Eq.(9)'s printed `Lambda = diag{1, ..., lambda^{B-1}}`: the inter-block
factor is `lam^(r-1)`, one power of `lam` short of Eq.(7). -/
def o8Printed (t : Nat) : Rat :=
  intra7 t + if t / 2 = 0 then 0 else lam ^ (t % 2 + 1 - 1) * kv (t / 2 * 2 - 1)

/-- Eq.(8) with Algorithm 1's `Lambda = diag{lambda, ..., lambda^B}`. -/
def o8Alg1 (t : Nat) : Rat :=
  intra7 t + if t / 2 = 0 then 0 else lam ^ (t % 2 + 1) * kv (t / 2 * 2 - 1)

/-- The two printed Lambda definitions disagree at every diagonal entry; at `B = 2`
the entry is `lam^1 = 1/2` (Eq.(9)) vs `lam^2 = 1/4` (Algorithm 1). -/
theorem lambda_contradiction : lam ^ (2 - 1) ≠ lam ^ 2 := by simp only [lam]; grind

/-- Control: Eq.(7) and the Algorithm-1 Lambda both reproduce Eq.(3) at all four
positions `t = 0..3`. -/
theorem forward_correct :
    o7 0 = kv 0 ∧ o7 1 = kv 1 ∧ o7 2 = kv 2 ∧ o7 3 = kv 3
      ∧ o8Alg1 0 = kv 0 ∧ o8Alg1 1 = kv 1 ∧ o8Alg1 2 = kv 2 ∧ o8Alg1 3 = kv 3 := by
  simp only [o7, o8Alg1, intra7, kv, lam]; grind

/-- Counterexample: with the printed Eq.(9) Lambda the output is `[1, 3/2, 5/2, 9/4]`,
not Eq.(3)'s `[1, 3/2, 7/4, 15/8]`. -/
theorem forward_printed_wrong :
    o8Printed 2 = 5 / 2 ∧ kv 2 = 7 / 4 ∧ o8Printed 2 ≠ kv 2
      ∧ o8Printed 3 = 9 / 4 ∧ kv 3 = 15 / 8 ∧ o8Printed 3 ≠ kv 3 := by
  simp only [o8Printed, intra7, kv, lam]; grind

/-- Eq.(16) line 1 at `dk_1`: the full geometric sum `sum_{s=1}^{4} lam^(s-1)`. -/
def dk1Line1 : Rat := (lam ^ 0 + lam ^ 1) + (lam ^ 2 + lam ^ 3)

/-- Inter-block gradient state `dKV_1 = sum_{s=3}^{4} lam^(s-2)` (`B = 2`, `n = 4`). -/
def dkv1 : Rat := lam ^ 1 + lam ^ 2

/-- Eq.(16) line 2's printed split: intra `sum_{s=1}^{2} lam^(B+1-s)` plus
`lam^(B-1) * dKV_1` — the exponent `lam^(tB+r-s)` as printed. -/
def dk1Line2 : Rat := (lam ^ 2 + lam ^ 1) + lam ^ (2 - 1) * dkv1

/-- Line 2 of Eq.(16) does not follow from line 1: the printed split gives `9/8`
while line 1 gives `15/8` (the correct exponent is `lam^(s-(t-1)B-r)`). -/
theorem backward_contradiction :
    dk1Line1 = 15 / 8 ∧ dk1Line2 = 9 / 8 ∧ dk1Line2 ≠ dk1Line1 := by
  simp only [dk1Line1, dk1Line2, dkv1, lam]; grind

/-- Line 1 agrees with the paper's own forward recurrence: `dk_1 = kv 3 = 15/8`. -/
theorem backward_line1_is_kv3 : dk1Line1 = kv 3 := by
  simp only [dk1Line1, kv, lam]; grind

#print axioms lambda_contradiction
#print axioms forward_correct
#print axioms forward_printed_wrong
#print axioms backward_contradiction
#print axioms backward_line1_is_kv3

end LightningAttention2
