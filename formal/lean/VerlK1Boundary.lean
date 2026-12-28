import Std

/- # verl rollout_rs K1 Rejection Sampling Boundary Inversion
Verdict: IMPLEMENTATION MISMATCH (comparing `-log_ratio` against `[log(lo), log(hi)]` inverts acceptance to `[1/hi, 1/lo]`). -/

namespace VerlK1Boundary

/-- Expected acceptance: `lo <= rho <= hi`. -/
def expectedAccept (lo hi rho : Rat) : Prop := lo ≤ rho ∧ rho ≤ hi

/-- Buggy acceptance from comparing `-log(rho)` in `[log(lo), log(hi)]` (i.e. `lo <= 1/rho <= hi`, or `1/hi <= rho <= 1/lo`). -/
def buggyAccept (lo hi rho : Rat) : Prop := (1 / hi) ≤ rho ∧ rho ≤ (1 / lo)

def BuggyMatchesExpected : Prop :=
  ∀ lo hi rho : Rat, 0 < lo → lo < hi → 0 < rho →
    (buggyAccept lo hi rho ↔ expectedAccept lo hi rho)

/-- Witness: lo=0.6, hi=1.6, rho=0.61 is inside [0.6, 1.6] yet outside [0.625, 1.6667]. -/
theorem k1_boundary_inverted : ¬ BuggyMatchesExpected := by
  intro h
  have hiff := h (6/10) (16/10) (61/100) (by grind) (by grind) (by grind)
  have hexp : expectedAccept (6/10) (16/10) (61/100) := by simp only [expectedAccept]; grind
  have hbug := hiff.mpr hexp
  simp only [buggyAccept] at hbug
  grind

/-- Corrected theorem: symmetric bounds `lo * hi = 1` make `[1/hi, 1/lo] = [lo, hi]`. -/
theorem reciprocal_bounds_agree (lo hi rho : Rat) (hlo : 0 < lo) (hhi : 0 < hi) (hsym : lo * hi = 1) :
    buggyAccept lo hi rho ↔ expectedAccept lo hi rho := by
  have h1 : 1 / hi = lo := by
    rw [Rat.div_def, Rat.one_mul]
    have hhi0 : hi ≠ 0 := by grind
    have : lo = lo * (hi * hi⁻¹) := by rw [Rat.mul_inv_cancel _ hhi0, Rat.mul_one]
    rw [this, ← Rat.mul_assoc, hsym, Rat.one_mul]
  have h2 : 1 / lo = hi := by
    rw [Rat.div_def, Rat.one_mul]
    have hlo0 : lo ≠ 0 := by grind
    have : hi = (lo⁻¹ * lo) * hi := by rw [Rat.inv_mul_cancel _ hlo0, Rat.one_mul]
    rw [this, Rat.mul_assoc, hsym, Rat.mul_one]
  simp only [buggyAccept, expectedAccept, h1, h2]

#print axioms k1_boundary_inverted
#print axioms reciprocal_bounds_agree

end VerlK1Boundary
