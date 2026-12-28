import Std

/- # DeepSeek-V3 Dual Assignment (arXiv:2412.19437, eqs. 16-20)
Verdict: CONDITIONAL MISMATCH (biased dispatch diverges from unbiased aux count). -/

namespace DeepSeekV3

def dispatchA (p0 p1 bias : Rat) : Nat :=
  (if 1 - p0 < p0 + bias then 1 else 0) + (if 1 - p1 < p1 + bias then 1 else 0)

def auxCountA (p0 p1 : Rat) : Nat :=
  (if 1 - p0 < p0 then 1 else 0) + (if 1 - p1 < p1 then 1 else 0)

def auxLoss (p0 p1 : Rat) : Rat :=
  let fA : Rat := Nat.cast (auxCountA p0 p1) / 2
  let meanP : Rat := (p0 + p1) / 2
  2 * (fA * meanP + (1 - fA) * (1 - meanP))

/-- Claim: aux loss = 1 implies balanced actual dispatch (1, 1). -/
def AuxLossImpliesBalancedDispatch : Prop :=
  ∀ p0 p1 bias : Rat, 0 ≤ p0 → p0 ≤ 1 → 0 ≤ p1 → p1 ≤ 1 →
    auxLoss p0 p1 = 1 → dispatchA p0 p1 bias = 1

theorem counterexample_aux_blind_to_bias : ¬ AuxLossImpliesBalancedDispatch := by
  intro h
  have h1 := h (51/100) (49/100) (3/100) (by grind) (by grind) (by grind) (by grind) (by
    simp only [auxLoss, auxCountA]; grind)
  simp only [dispatchA] at h1
  grind

/-- Corrected theorem: when bias = 0, actual dispatch equals aux-loss count. -/
theorem dispatch_eq_aux_when_zero_bias (p0 p1 : Rat) :
    dispatchA p0 p1 0 = auxCountA p0 p1 := by
  simp only [dispatchA, auxCountA]; grind

#print axioms counterexample_aux_blind_to_bias
#print axioms dispatch_eq_aux_when_zero_bias

end DeepSeekV3
