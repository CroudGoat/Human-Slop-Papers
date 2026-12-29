import Std

/- # DPO (arXiv:2305.18290v3) Appendix A.4 vs Eq.(7)/(8)
Verdict: COUNTEREXAMPLE PROVEN (the appendix differentiates the preference-
inverted loss and ends with the complementary weight `sigma(r_w - r_l)`,
exactly `1 - sigma(r_l - r_w)`, the Eq.(8) main-text weight). -/

namespace DPOAppendixGrad

/-- Abstract sigmoid-like weight family: valued in (0, 1), complement-symmetric
(`s x + s y = 1` whenever `x + y = 0`), and strictly increasing. -/
structure WeightFn where
  s : Rat → Rat
  pos : ∀ x, 0 < s x ∧ s x < 1
  sym : ∀ x y, x + y = 0 → s x + s y = 1
  strict : ∀ x y, x < y → s x < s y

/-- Eq.(8) main-text gradient weight: `sigma(r_l - r_w)`. -/
def mainTextWeight (w : WeightFn) (rw rl : Rat) : Rat := w.s (rl - rw)

/-- Appendix A.4 final-line gradient weight: `sigma(r_w - r_l)`. -/
def appendixWeight (w : WeightFn) (rw rl : Rat) : Rat := w.s (rw - rl)

/-- Any complement-symmetric weight takes value 1/2 at 0. -/
theorem half_at_zero (w : WeightFn) : w.s 0 = 1/2 := by
  have h : w.s 0 + w.s 0 = 1 := w.sym 0 0 (by grind)
  grind

/-- The appendix weight is exactly the complement of the Eq.(8) weight. -/
theorem appendix_is_complement (w : WeightFn) (rw rl : Rat) :
    appendixWeight w rw rl = 1 - mainTextWeight w rw rl := by
  have h := w.sym (rw - rl) (rl - rw) (by grind)
  unfold appendixWeight mainTextWeight
  grind

/-- A complement-symmetric strictly increasing weight equals 1/2 only at 0. -/
theorem eq_half_iff_zero (w : WeightFn) (x : Rat) :
    w.s x = 1/2 ↔ x = 0 := by
  constructor
  · intro h
    by_cases hx : x < 0
    · have h1 := w.strict x 0 hx
      rw [half_at_zero] at h1
      grind
    · by_cases hx2 : 0 < x
      · have h1 := w.strict 0 x hx2
        rw [half_at_zero] at h1
        grind
      · grind
  · intro h
    rw [h, half_at_zero]

/-- For distinct rewards the two formulas prescribe different weights. -/
theorem weights_disagree (w : WeightFn) (rw rl : Rat) (h : rw ≠ rl) :
    mainTextWeight w rw rl ≠ appendixWeight w rw rl := by
  intro heq
  have hc := appendix_is_complement w rw rl
  unfold mainTextWeight appendixWeight at heq hc
  have hhalf : w.s (rl - rw) = 1/2 := by grind
  have := (eq_half_iff_zero w (rl - rw)).mp hhalf
  grind

/-- Behavioural contradiction: when the model already prefers the winner
(`rl < rw`), the Eq.(8) weight is below 1/2 (vanishing gradient) while the
appendix weight is above 1/2 (with its leading minus sign, it still pushes toward
the winner, but with the inverted complement weight approaching 1 instead of vanishing,
contradicting both Sec. 4 and its own opening loss whose gradient has a `+` sign). -/
theorem winner_margin (w : WeightFn) (rw rl : Rat) (h : rl < rw) :
    mainTextWeight w rw rl < 1/2 ∧ 1/2 < appendixWeight w rw rl := by
  have h1 := w.strict (rl - rw) 0 (by grind)
  rw [half_at_zero] at h1
  have hc := appendix_is_complement w rw rl
  unfold appendixWeight mainTextWeight at hc ⊢
  grind

/-- For every margin `m > 0` the two weights sit on opposite sides of 1/2,
so as the margin grows the Eq.(8) weight tends to 0 while the appendix
weight tends to 1. -/
theorem margin_extremes (w : WeightFn) (m : Rat) (hm : 0 < m) :
    w.s (-m) < 1/2 ∧ 1/2 < w.s m := by
  have h1 := w.strict (-m) 0 (by grind)
  have h2 := w.strict 0 m (by grind)
  rw [half_at_zero] at h1 h2
  grind

/- Satisfiability: a concrete strictly increasing complement-symmetric weight
`s x = 1/2 + x / (2 * (1 + |x|))`, a rational analogue of the sigmoid. -/

theorem abs_of_neg {x : Rat} (hx : x < 0) : x.abs = -x := by
  have h : 0 ≤ -x := by grind
  rw [← Rat.abs_neg, Rat.abs_of_nonneg h]

theorem lt_div_iff' {a c d : Rat} (hd : 0 < d) : c < a / d ↔ c * d < a := by
  have hne : d ≠ 0 := by grind
  have h1 : (c * d) / d = c := Rat.mul_div_cancel hne
  constructor
  · intro h
    have h2 : (c * d) / d < a / d := by rw [h1]; exact h
    have h3 := (Rat.div_lt_iff hd).mp h2
    rwa [Rat.div_mul_cancel hne] at h3
  · intro h
    have h2 : (c * d) / d < a / d := by
      rw [Rat.div_lt_iff hd, Rat.div_mul_cancel hne]; exact h
    rwa [h1] at h2

theorem div_lt_div {a b c d : Rat} (hb : 0 < b) (hd : 0 < d) :
    a / b < c / d ↔ a * d < c * b := by
  have hne : d ≠ 0 := by grind
  have hmul : c / d * b = c * b / d := by
    rw [Rat.div_def, Rat.div_def]; grind
  rw [Rat.div_lt_iff hb, hmul, lt_div_iff' hd]

theorem frac_lb (x : Rat) : -(1/2) < x / (2 * (1 + x.abs)) := by
  have ha := Rat.abs_nonneg (x := x)
  have hd : 0 < 2 * (1 + x.abs) := by grind
  rw [lt_div_iff' hd]
  by_cases hx : x < 0
  · rw [abs_of_neg hx]; grind
  · rw [Rat.abs_of_nonneg (by grind : 0 ≤ x)]; grind

theorem frac_ub (x : Rat) : x / (2 * (1 + x.abs)) < 1/2 := by
  have ha := Rat.abs_nonneg (x := x)
  have hd : 0 < 2 * (1 + x.abs) := by grind
  rw [Rat.div_lt_iff hd]
  by_cases hx : x < 0
  · rw [abs_of_neg hx]; grind
  · rw [Rat.abs_of_nonneg (by grind : 0 ≤ x)]; grind

def ratWeightFn : WeightFn where
  s x := 1/2 + x / (2 * (1 + x.abs))
  pos := by
    intro x
    have h1 := frac_lb x
    have h2 := frac_ub x
    grind
  sym := by
    intro x y hxy
    have hy : y = -x := by grind
    subst hy
    rw [Rat.abs_neg]
    grind
  strict := by
    intro x y hxy
    have hax : 0 ≤ x.abs := Rat.abs_nonneg
    have hay : 0 ≤ y.abs := Rat.abs_nonneg
    have hd : 0 < 2 * (1 + x.abs) := by grind
    have hd' : 0 < 2 * (1 + y.abs) := by grind
    have hfrac : x / (2 * (1 + x.abs)) < y / (2 * (1 + y.abs)) := by
      rw [div_lt_div hd hd']
      by_cases hx : x < 0
      · rw [abs_of_neg hx]
        by_cases hy : y < 0
        · rw [abs_of_neg hy]; grind
        · -- x < 0 <= y: the left product is negative, the right nonnegative
          rw [Rat.abs_of_nonneg (by grind : 0 ≤ y)]
          have hy0 : 0 ≤ y := by grind
          have hu : 0 < -x := by grind
          have hd1 : 0 < 2 * (1 + y) := by grind
          have hd2 : 0 ≤ 2 * (1 + -x) := by grind
          have hL : x * (2 * (1 + y)) < 0 := by
            have he : x * (2 * (1 + y)) = -((-x) * (2 * (1 + y))) := by
              rw [← Rat.neg_mul, Rat.neg_neg]
            rw [he]
            have := Rat.mul_pos hu hd1
            grind
          have hR : 0 ≤ y * (2 * (1 + -x)) := Rat.mul_nonneg hy0 hd2
          grind
      · rw [Rat.abs_of_nonneg (by grind : 0 ≤ x)]
        by_cases hy : y < 0
        · exact absurd hxy (by grind : ¬ x < y)
        · rw [Rat.abs_of_nonneg (by grind : 0 ≤ y)]; grind
    grind

#print axioms WeightFn
#print axioms mainTextWeight
#print axioms appendixWeight
#print axioms half_at_zero
#print axioms appendix_is_complement
#print axioms eq_half_iff_zero
#print axioms weights_disagree
#print axioms winner_margin
#print axioms margin_extremes
#print axioms abs_of_neg
#print axioms lt_div_iff'
#print axioms div_lt_div
#print axioms frac_lb
#print axioms frac_ub
#print axioms ratWeightFn

end DPOAppendixGrad
