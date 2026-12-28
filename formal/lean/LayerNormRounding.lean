import Std

/- # LayerNorm BF16 Rounding Residual Gradient (arXiv:1607.06450)
Verdict: NUMERIC BOUNDARY MODEL (rounding error in saved mean creates nonzero residual grad). -/

namespace LayerNormRounding

/-- Exact analytic residual prediction formula from LayerNorm backward pass. -/
def residualGrad (delta invStd : Rat) : Rat :=
  -2 * (delta * delta) * (invStd * invStd * invStd)

theorem zero_mean_error_gives_zero_residual (invStd : Rat) :
    residualGrad 0 invStd = 0 := by
  simp only [residualGrad]; grind

def RoundingAlwaysKeepsZeroGrad : Prop :=
  ∀ delta invStd : Rat, 0 < invStd → residualGrad delta invStd = 0

/-- Witness matches LayerNorm w=128 BF16: delta=1/256, invStd=199 -> -240.4968... != 0. -/
theorem bf16_mean_rounding_leaves_nonzero_grad : ¬ RoundingAlwaysKeepsZeroGrad := by
  intro h
  have h1 := h (1/256) 199 (by grind)
  simp only [residualGrad] at h1
  grind

theorem residual_strictly_negative (delta invStd : Rat) (hd : delta ≠ 0) (hi : 0 < invStd) :
    residualGrad delta invStd < 0 := by
  simp only [residualGrad]
  have hd2 : 0 < delta * delta := by
    by_cases h : 0 < delta
    · exact Rat.mul_pos h h
    · have hn : 0 < -delta := by grind
      have heq : delta * delta = (-delta) * (-delta) := by grind
      rw [heq]; exact Rat.mul_pos hn hn
  have hi3 : 0 < invStd * invStd * invStd := Rat.mul_pos (Rat.mul_pos hi hi) hi
  have hprod : 0 < (delta * delta) * (invStd * invStd * invStd) := Rat.mul_pos hd2 hi3
  grind

#print axioms zero_mean_error_gives_zero_residual
#print axioms bf16_mean_rounding_leaves_nonzero_grad
#print axioms residual_strictly_negative

end LayerNormRounding
