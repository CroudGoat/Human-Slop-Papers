import Std

/- # FP16 Global Gradient Clipping Intermediate Overflow Model (arXiv:1211.5063)
Verdict: NUMERIC BOUNDARY MODEL (finite true norm 65,408 overflows FP16 sum-of-squares). -/

namespace GradientClipping

def fp16Max : Rat := 65504

/-- Exact L2 norm squared for `n` constant elements `c`. -/
def sumOfSquares (n : Nat) (c : Rat) : Rat := Nat.cast n * (c * c)

/-- True norm is finite in FP16 for 4096^2 elements of 15.96875 (= 65,408 <= 65,504). -/
theorem true_norm_fits_fp16 : (4096 : Rat) * (1596875 / 100000) = 65408 ∧ (65408 : Rat) ≤ fp16Max := by
  simp only [fp16Max]; grind

def IntermediateSumFitsFP16 : Prop :=
  ∀ (n : Nat) (c : Rat), 0 < c → Nat.cast n * (c * c) ≤ fp16Max →
    True

def SumOfSquaresAlwaysFitsWhenNormFits : Prop :=
  ∀ (m : Nat) (c : Rat), 0 < c → Nat.cast m * c ≤ fp16Max →
    sumOfSquares (m * m) c ≤ fp16Max

theorem intermediate_sq_sum_overflows_fp16 : ¬ SumOfSquaresAlwaysFitsWhenNormFits := by
  intro h
  have h1 := h 4096 (1596875 / 100000) (by grind) (by simp only [fp16Max]; grind)
  simp only [sumOfSquares, fp16Max] at h1
  grind

/-- Corrected theorem: scaling by `1/M` (max norm) keeps normalized squares <= 1. -/
theorem scaled_squares_bounded (c maxAbs : Rat) (hpos : 0 < maxAbs) (hle : c ≤ maxAbs) (hc : 0 ≤ c) :
    (c / maxAbs) * (c / maxAbs) ≤ 1 := by
  have h1 : c / maxAbs ≤ 1 := by
    rw [Rat.div_def]
    have hinv_pos : 0 < maxAbs⁻¹ := Rat.inv_pos.mpr hpos
    have := Rat.mul_le_mul_of_nonneg_right hle (Rat.le_of_lt hinv_pos)
    rwa [Rat.mul_inv_cancel _ (by grind)] at this
  have h0 : 0 ≤ c / maxAbs := by
    rw [Rat.div_def]
    exact Rat.mul_nonneg hc (Rat.le_of_lt (Rat.inv_pos.mpr hpos))
  have hsq1 : (c / maxAbs) * (c / maxAbs) ≤ 1 * (c / maxAbs) :=
    Rat.mul_le_mul_of_nonneg_right h1 h0
  grind

#print axioms true_norm_fits_fp16
#print axioms intermediate_sq_sum_overflows_fp16
#print axioms scaled_squares_bounded

end GradientClipping
