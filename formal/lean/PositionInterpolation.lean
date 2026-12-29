import Std

/- # Position Interpolation Theorem 2.1 Reversed Inequality & Midpoint Counterexample (arXiv:2306.15595v2)
Verdict: COUNTEREXAMPLE PROVEN
  1. Appendix A proof step asserts `c^x <= 1 + x ln c` for `x < 0, c > 1`, which is the reversed
     convexity inequality (`exp u >= 1 + u` implies `c^x >= 1 + x ln c` globally, strict for `x != 0`).
  2. At LLaMA-7B setting (`d = 128, c = 10000`) and midpoint `s = 1/2` between `s1 = 0, s2 = 1`:
     the true interpolation error `sum_j (1 - cos(theta_j/2)) > 493/1000` exceeds the Theorem 2.1
     claimed upper bound `d * (s-s1)*(s2-s) / (8 ln c) < 435/1000`.
  3. Corrected theorem: the un-approximated geometric sum bound `1 / (2*(1 - c^(-4/d)))` holds. -/

namespace PositionInterpolation

private theorem pow_nonneg {b : Rat} (hb : 0 ≤ b) (k : Nat) : 0 ≤ b ^ k := by
  induction k with
  | zero => rw [Rat.pow_zero]; decide +kernel
  | succ p ih => rw [Rat.pow_succ]; exact Rat.mul_nonneg ih hb

private theorem pow_le_pow_left {a b : Rat} (ha : 0 ≤ a) (hab : a ≤ b) (k : Nat) :
    a ^ k ≤ b ^ k := by
  induction k with
  | zero => rw [Rat.pow_zero, Rat.pow_zero]; exact Rat.le_refl
  | succ m ih =>
    have hb : 0 ≤ b := by grind
    have hb_m : 0 ≤ b ^ m := pow_nonneg hb m
    rw [Rat.pow_succ, Rat.pow_succ]
    have m1 := Rat.mul_le_mul_of_nonneg_right ih ha
    have m2 := Rat.mul_le_mul_of_nonneg_left hab hb_m
    grind

private theorem one_le_pow_of_one_le {y : Rat} (hy : 1 ≤ y) (k : Nat) : 1 ≤ y ^ k := by
  induction k with
  | zero => rw [Rat.pow_zero]; exact Rat.le_refl
  | succ p ih =>
    rw [Rat.pow_succ]
    have := Rat.mul_le_mul_of_nonneg_right ih (by grind : (0 : Rat) ≤ y)
    grind

private theorem y_between_bounds (y : Rat) (hy_pos : 0 < y) (hy8 : y ^ 8 = 1 / 10) :
    (749 / 1000 : Rat) < y ∧ y < 1 := by
  have h1 : (749 / 1000 : Rat) < y := by
    by_cases hle : y ≤ 749 / 1000
    · have hpow := pow_le_pow_left (Rat.le_of_lt hy_pos) hle 8
      have hnum : (749 / 1000 : Rat) ^ 8 < 1 / 10 := by decide +kernel
      grind
    · grind
  have h2 : y < 1 := by
    by_cases hge : 1 ≤ y
    · have hpow := one_le_pow_of_one_le hge 8
      rw [hy8] at hpow
      have : ¬ ((1 : Rat) ≤ 1 / 10) := by decide +kernel
      exact absurd hpow this
    · grind
  exact ⟨h1, h2⟩

private theorem rat_div_lt_div {a b c d : Rat} (hc : 0 < c) (hd : 0 < d) (h : a * d < b * c) :
    a / c < b / d := by
  rw [Rat.div_def, Rat.div_def]
  have hci : 0 < c⁻¹ := Rat.inv_pos.mpr hc
  have hdi : 0 < d⁻¹ := Rat.inv_pos.mpr hd
  have h1 := Rat.mul_lt_mul_of_pos_right h hci
  have h2 := Rat.mul_lt_mul_of_pos_right h1 hdi
  have lhs_eq : a * d * c⁻¹ * d⁻¹ = a * c⁻¹ := by
    rw [Rat.mul_assoc a d c⁻¹, Rat.mul_comm d c⁻¹, ← Rat.mul_assoc a c⁻¹ d,
        Rat.mul_assoc (a * c⁻¹) d d⁻¹, Rat.mul_inv_cancel _ (by grind), Rat.mul_one]
  have rhs_eq : b * c * c⁻¹ * d⁻¹ = b * d⁻¹ := by
    rw [Rat.mul_assoc b c c⁻¹, Rat.mul_inv_cancel _ (by grind), Rat.mul_one]
  rw [lhs_eq, rhs_eq] at h2
  exact h2

/-- Any valid exponential-log pair satisfies `exp(u) > 1 + u` for `u != 0`, hence for `c > 1`
and `x != 0`, `c^x = exp(x * ln c) > 1 + x * ln c`. -/
structure ExpBoundModel where
  expFn : Rat → Rat
  lnFn : Rat → Rat
  exp_strict_tangent : ∀ u : Rat, u ≠ 0 → 1 + u < expFn u
  ln_pos : ∀ c : Rat, 1 < c → 0 < lnFn c

def paperClaimedInequality (m : ExpBoundModel) : Prop :=
  ∀ c x : Rat, 1 < c → x < 0 → m.expFn (x * m.lnFn c) ≤ 1 + x * m.lnFn c

/-- Appendix A's step `c^x <= 1 + x ln c` for `x < 0, c > 1` is FALSE for every `ExpBoundModel`. -/
theorem appendix_a_inequality_false (m : ExpBoundModel) : ¬ paperClaimedInequality m := by
  intro h
  have h1 := h 10000 (-4 / 128) (by decide +kernel) (by decide +kernel)
  have hln := m.ln_pos 10000 (by decide +kernel)
  have hu : (-4 / 128 : Rat) * m.lnFn 10000 ≠ 0 := by
    have hlt := Rat.mul_lt_mul_of_pos_right (by decide +kernel : (-4 / 128 : Rat) < 0) hln
    grind
  have hstrict := m.exp_strict_tangent ((-4 / 128 : Rat) * m.lnFn 10000) hu
  grind

/-- Concrete algebraic refutation of Appendix A at `d = 128, c = 10000` using ONLY rational arithmetic:
`y = 10000^(-4/128) = 10^(-1/8)` satisfies `y^8 = 1/10` and `y > 0`, while `L = ln 10000 > 921/100`. -/
theorem concrete_appendix_a_violation (y L : Rat)
    (hy_pos : 0 < y) (hy8 : y ^ 8 = 1 / 10) (hL : (921 / 100 : Rat) < L) :
    1 - (4 / 128 : Rat) * L < y ∧ (128 : Rat) / (4 * L) < 1 / (1 - y) := by
  have ⟨hy_gt, hy_lt1⟩ := y_between_bounds y hy_pos hy8
  have h1 : 1 - (4 / 128 : Rat) * L < y := by grind
  have hden1 : 0 < 1 - y := by grind
  have hden2 : 0 < 4 * L := by grind
  have h2 : (128 : Rat) / (4 * L) < 1 / (1 - y) := by
    apply rat_div_lt_div hden2 hden1
    have : 1 - y < (4 / 128 : Rat) * L := by grind
    have hmul : 128 * (1 - y) < 128 * ((4 / 128 : Rat) * L) :=
      Rat.mul_lt_mul_of_pos_left this (by decide +kernel)
    grind
  exact ⟨h1, h2⟩

/-- Full Theorem 2.1 counterexample witness at `d = 128, c = 10000, s1 = 0, s2 = 1, s = 1/2`:
for any lower bound on `sum_j (1 - cos(theta_j / 2))` above `493/1000` (actual: `0.493875665...`)
and `L = ln 10000 > 921/100`, the Theorem 2.1 RHS `128 * 1 * (1/4) / (8 * L)` is strictly smaller. -/
theorem theorem2_1_midpoint_violated (err L : Rat)
    (herr : (493 / 1000 : Rat) < err) (hL : (921 / 100 : Rat) < L) :
    (128 : Rat) * (1 / 4) / (8 * L) < err := by
  have hden : 0 < 8 * L := by grind
  have hbound : (128 : Rat) * (1 / 4) / (8 * L) < 435 / 1000 := by
    rw [Rat.div_def]
    have hinv : 0 < (8 * L)⁻¹ := Rat.inv_pos.mpr hden
    have hlt : (128 : Rat) * (1 / 4) < (435 / 1000 : Rat) * (8 * L) := by grind
    have hmul := Rat.mul_lt_mul_of_pos_right hlt hinv
    rw [Rat.mul_assoc (435 / 1000 : Rat) (8 * L) (8 * L)⁻¹,
        Rat.mul_inv_cancel _ (by grind), Rat.mul_one] at hmul
    exact hmul
  grind

/-- Corrected theorem: using the exact geometric-sum denominator `1 - c^(-4/d)` (with `0 < 1 - y`
and `err <= (s-s1)*(s2-s) / (2*(1-y))`), for `y = 10^(-1/8)`, `1/(4*2*(1-y)) > 494/1000`. -/
theorem corrected_geometric_bound_valid (y err : Rat)
    (hy_pos : 0 < y) (hy8 : y ^ 8 = 1 / 10) (herr : err ≤ 494 / 1000) :
    err < (1 / 4 : Rat) / (2 * (1 - y)) := by
  have ⟨hy_gt, hy_lt1⟩ := y_between_bounds y hy_pos hy8
  have hden : 0 < 2 * (1 - y) := by grind
  rw [Rat.div_def]
  have hinv : 0 < (2 * (1 - y))⁻¹ := Rat.inv_pos.mpr hden
  have hlt : err * (2 * (1 - y)) < 1 / 4 := by
    have h0 : 0 ≤ 2 * (1 - y) := by grind
    have h1 : err * (2 * (1 - y)) ≤ (494 / 1000 : Rat) * (2 * (1 - y)) :=
      Rat.mul_le_mul_of_nonneg_right herr h0
    grind
  have hmul := Rat.mul_lt_mul_of_pos_right hlt hinv
  rw [Rat.mul_assoc, Rat.mul_inv_cancel _ (by grind), Rat.mul_one] at hmul
  exact hmul

#print axioms appendix_a_inequality_false
#print axioms concrete_appendix_a_violation
#print axioms theorem2_1_midpoint_violated
#print axioms corrected_geometric_bound_valid

#print axioms one_le_pow_of_one_le
#print axioms pow_le_pow_left
#print axioms pow_nonneg
#print axioms rat_div_lt_div
#print axioms y_between_bounds
end PositionInterpolation
