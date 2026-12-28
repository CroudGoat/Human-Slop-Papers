import Std

/- # AdamW Low-Precision Weight Decay Rounding Threshold (arXiv:1711.05101)
Verdict: NUMERIC BOUNDARY MODEL (updates smaller than half-ULP round back to `w`). -/

namespace AdamWDecay

/-- Abstract round-to-nearest-value rule parameterized by half-ULP `h`. -/
def roundsToSelf (w updated halfUlp : Rat) : Prop :=
  updated ≤ w + halfUlp ∧ w - halfUlp ≤ updated

def DecayAlwaysChangesWeight : Prop :=
  ∀ w lr wd halfUlp : Rat, 0 < w → 0 < lr → 0 < wd → 0 < halfUlp →
    ¬ roundsToSelf w (w * (1 - lr * wd)) halfUlp

theorem small_decay_rounds_to_zero_change : ¬ DecayAlwaysChangesWeight := by
  intro h
  -- lr=1e-4, wd=0.1 -> step = 1e-5 * w; BF16 half-ULP near 1.0 is 1/512 > 1e-5.
  have h1 := h 1 (1/10000) (1/10) (1/512) (by grind) (by grind) (by grind) (by grind)
  exact h1 (by simp only [roundsToSelf]; grind)

/-- Corrected theorem: whenever `w * lr * wd > halfUlp`, weight decay moves strictly past half-ULP. -/
theorem decay_exceeding_half_ulp_changes (w lr wd halfUlp : Rat)
    (hstep : halfUlp < w * lr * wd) :
    ¬ roundsToSelf w (w * (1 - lr * wd)) halfUlp := by
  intro ⟨_, hlo⟩
  have heq : w * (1 - lr * wd) = w - w * lr * wd := by grind
  rw [heq] at hlo
  grind

#print axioms small_decay_rounds_to_zero_change
#print axioms decay_exceeding_half_ulp_changes

end AdamWDecay
