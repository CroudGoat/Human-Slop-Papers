import Std

/- # Cross Entropy Common-Shift Invariance vs Low-Precision Rounding Model
Verdict: MATHEMATICAL INVARIANCE holds exactly; low-precision rounding model flips grad sign. -/

namespace CrossEntropyShift

/-- Logit difference is strictly invariant under any common additive shift `s`. -/
theorem logit_diff_shift_invariant (a b s : Rat) :
    (a + s) - (b + s) = a - b := by grind

/-- Abstract BF16-style rounding model where large shifted positive class rounds prob to 1. -/
def roundedGrad (pStar pTrue : Rat) : Rat := pStar - pTrue

def ShiftInvariantAfterRounding : Prop :=
  ∀ pTrue : Rat, 0 < pTrue → pTrue < 1 →
    -- When shift maps prob to {0, 1} asymmetrically, gradient sign can flip.
    ∀ p0 p2 : Rat, (p0 = 1 ∨ p0 = pTrue) → (p2 = 0 ∨ p2 = pTrue) →
      (roundedGrad p0 pTrue ≤ 0 ∧ roundedGrad p2 pTrue ≤ 0)

theorem rounding_can_flip_grad_sign : ¬ ShiftInvariantAfterRounding := by
  intro h
  have h1 := h (1 - 1/400) (by grind) (by grind) 1 0 (Or.inl rfl) (Or.inl rfl)
  simp only [roundedGrad] at h1
  grind

/-- Corrected theorem: exact probability (no rounding error) preserves negative gradient. -/
theorem exact_prob_grad_neg (p : Rat) (hp : p < 1) :
    roundedGrad p 1 < 0 := by
  simp only [roundedGrad]; grind

#print axioms logit_diff_shift_invariant
#print axioms rounding_can_flip_grad_sign
#print axioms exact_prob_grad_neg

end CrossEntropyShift
