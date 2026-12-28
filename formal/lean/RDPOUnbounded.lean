import Std

/- # Provably Robust DPO (rDPO) Unboundedness Below (arXiv:2305.18290 / rDPO)
Verdict: COUNTEREXAMPLE PROVEN (unbiased estimator `((1-ε)l_pos - ε l_neg)/(1-2ε)` is unbounded below). -/

namespace RDPOUnbounded

def rdpoLoss (eps lPos lNeg : Rat) : Rat :=
  ((1 - eps) * lPos - eps * lNeg) / (1 - 2 * eps)

def BoundedBelow (eps : Rat) : Prop :=
  ∃ B : Rat, ∀ lPos lNeg : Rat, 0 ≤ lPos → 0 ≤ lNeg → B ≤ rdpoLoss eps lPos lNeg

/-- For eps = 1/10, any proposed lower bound B is violated by choosing sufficiently large lNeg. -/
theorem rdpo_unbounded_below : ¬ BoundedBelow (1/10) := by
  intro ⟨B, hB⟩
  -- At lPos = 0, rdpoLoss (1/10) 0 lNeg = -(1/8) * lNeg.
  -- Choose lNeg = max 0 (-8 * B + 8).
  let m : Rat := if 0 ≤ -8 * B + 8 then -8 * B + 8 else 0
  have hm0 : 0 ≤ m := by simp only [m]; split <;> grind
  have hle := hB 0 m (by grind) hm0
  simp only [rdpoLoss, m] at hle
  split at hle <;> grind

/-- Corrected theorem: at eps = 0 (standard DPO), non-negative log-loss stays >= 0. -/
theorem clean_dpo_nonneg (lPos lNeg : Rat) (hp : 0 ≤ lPos) :
    0 ≤ rdpoLoss 0 lPos lNeg := by
  simp only [rdpoLoss]; grind

#print axioms rdpo_unbounded_below
#print axioms clean_dpo_nonneg

end RDPOUnbounded
