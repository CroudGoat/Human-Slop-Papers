import Std

/- # Contrastive Learning with Hard Negative Samples: Lipschitz-step counterexample
(arXiv:2010.04592v2, appendix "Analysis of Hard Sampling")
Verdict: COUNTEREXAMPLE PROVEN. The proof of the beta-convergence Proposition claims:
"f lies on the hypersphere of radius 1/t to restrict the domain of the logarithm to
values greater than (Q+1)e^{-1/t}. Because of this the logarithm is Lipschitz with
parameter e^{1/t}/(Q+1)."
Two lines later the same proof states |f(x)^T f(x^-)| <= 1/t^2, so on that sphere the
log argument attains values down to (Q+1)e^{-1/t^2} (antipodal configurations), which
is strictly below (Q+1)e^{-1/t} whenever t < 1.
  1. The sphere witness (t = 1/2): the radius-2 sphere contains antipodal pairs with
     f.f' = -4 = -1/t^2, so the paper's own bound is tight and the true floor
     (Q+1)e^{-1/t^2} is attainable.
  2. `lipschitz_step_violated`: with em4 = e^{-1/t^2}, em2 = e^{-1/t}, e2 = e^{1/t}
     (t = 1/2, Q = 1), the admissible pair A = 2*em4 - 1/1000 < B = 2*em4 lies below
     the claimed floor 2*em2 yet has log gap strictly greater than the claimed
     bound (e2/2)*(B - A). The hypothesis `gap` is the standard log property
     (b - a) <= b*(log b - log a), i.e. log b - log a >= (b - a)/b, restricted to
     arguments >= 1/40 (the real pair 0.035631, 0.036631 lies above 1/40); the
     numeric certificates for the real instance are asserted at 1e-12 in the case
     reproducer.
  3. `witnessLog`: a concrete rational model (log y = 40*y on [1/40, 1]) satisfies
     the hypothesis, so the theorem's assumptions are jointly satisfiable and the
     statement is non-vacuous. The proposition's conclusion remains true; a valid
     Lipschitz constant is e^{1/t^2}/(Q+1). -/

namespace HardNegLipschitz

/-! ### Sphere witness: the Cauchy-Schwarz bound is attained (t = 1/2) -/

/-- Dot product of two 2-vectors. -/
def dot (u v : Fin 2 → Rat) : Rat := u 0 * v 0 + u 1 * v 1

/-- A point on the radius-1/t sphere with t = 1/2 (radius 2). -/
def vpos : Fin 2 → Rat := fun i => [2, 0][i]

/-- Its antipode on the same sphere. -/
def vneg : Fin 2 → Rat := fun i => [-2, 0][i]

/-- Both vectors lie on the radius-1/t = 1/(1/2) sphere: |f|^2 = (1/t)^2 = 4. -/
theorem sphere_witness :
    dot vpos vpos = 1/(1/2)^2 ∧ dot vneg vneg = 1/(1/2)^2 := by decide +kernel

/-- The antipodal pair attains |f.f'| = 1/t^2 = 4, the paper's own upper bound, so
the log argument e^{s+} + Q*e^{s^-} reaches down to (Q+1)e^{-1/t^2} = 2*e^{-4}. -/
theorem antipodal_attains_bound : Rat.abs (dot vpos vneg) = 1/(1/2)^2 := by decide +kernel

/-- For t < 1 the attainable floor (Q+1)e^{-1/t^2} lies strictly below the claimed
domain floor (Q+1)e^{-1/t} (strict monotonicity of exp: 1/t^2 > 1/t > 0). Here
(Q+1)*em4 < (Q+1)*em2 with em4 = e^{-1/t^2}, em2 = e^{-1/t}. -/
theorem floor_claim_invalid (em4 em2 : Rat) (h : em4 < em2) :
    2 * em4 < 2 * em2 := by grind

/-! ### The abstract log and the violated Lipschitz step -/

/-- A log function on the small-argument region, carrying only the standard
property the paper's step needs: log b - log a >= (b - a)/b for arguments in
[1/40, 1], written multiplicatively as (b - a) <= b * (log b - log a). The real
logarithm satisfies this on all positive arguments (log b - log a = log(b/a) >= 1 - a/b). -/
structure SmallArgLog where
  log : Rat → Rat
  gap : ∀ a b : Rat, 1/40 ≤ a → a < b → b ≤ 1 → (b - a) ≤ b * (log b - log a)

/-- Main theorem: at t = 1/2, Q = 1, with em4 = e^{-1/t^2}, em2 = e^{-1/t} and
e2 = e^{1/t}, the admissible pair A = 2*em4 - 1/1000 < B = 2*em4 violates the
claimed Lipschitz bound: the log gap strictly exceeds (e2/2)*(B - A), the value
the paper's step allows. Hypotheses: em4 < em2 (true floor below claimed floor),
e2 * em4 < 1 (equivalently e^{1/t} < e^{1/t^2}, so the claimed constant is below
the reciprocal slope 1/(2*em4) at the attainable floor), em4 > 1/2000 (A > 0),
2*em4 <= 1 (arguments in the unit interval), 1/40 <= A (inside the log model's
interval). -/
theorem lipschitz_step_violated (l : SmallArgLog) (em4 em2 e2 : Rat)
    (h1 : 1/2000 < em4) (h2 : em4 < em2) (h4 : e2 * em4 < 1)
    (h5 : 2 * em4 ≤ 1) (hlo : 1/40 ≤ 2 * em4 - 1/1000) :
    0 < 2 * em4 - 1/1000 ∧
    2 * em4 - 1/1000 < 2 * em4 ∧
    2 * em4 - 1/1000 < 2 * em2 ∧
    (e2/2) * (1/1000) < l.log (2 * em4) - l.log (2 * em4 - 1/1000) := by
  have hA : 0 < 2 * em4 - 1/1000 := by
    have := h1
    grind
  have hAB : 2 * em4 - 1/1000 < 2 * em4 := by grind
  have hBpos : 0 < 2 * em4 := by grind
  have hg := l.gap (2 * em4 - 1/1000) (2 * em4) hlo hAB h5
  have hsub : 2 * em4 - (2 * em4 - 1/1000) = 1/1000 := by grind
  rw [hsub] at hg
  refine ⟨hA, hAB, ?_, ?_⟩
  · have := h2
    grind
  · by_cases hcon :
      (e2/2) * (1/1000) < l.log (2 * em4) - l.log (2 * em4 - 1/1000)
    · exact hcon
    · exfalso
      have hle : l.log (2 * em4) - l.log (2 * em4 - 1/1000) ≤ (e2/2) * (1/1000) :=
        Rat.not_lt.mp hcon
      have hmul1 : 2 * em4 * (l.log (2 * em4) - l.log (2 * em4 - 1/1000))
          ≤ 2 * em4 * ((e2/2) * (1/1000)) :=
        Rat.mul_le_mul_of_nonneg_left hle (Rat.le_of_lt hBpos)
      have hnorm : 2 * em4 * ((e2/2) * (1/1000)) = (e2 * em4) * (1/1000) := by grind
      rw [hnorm] at hmul1
      have hX : (e2 * em4) * (1/1000) < 1/1000 := by
        have := Rat.mul_lt_mul_of_pos_right h4 (by decide +kernel : (0 : Rat) < 1/1000)
        grind
      grind

/-! ### A concrete witness: the hypothesis set is satisfiable -/

/-- The rational model log y = 40*y satisfies the gap property on [1/40, 1]:
log b - log a = 40*(b - a) >= (b - a)/b because 40*b >= 1 there. -/
private theorem witness_log_gap (a b : Rat) (hlo : (1/40 : Rat) ≤ a)
    (hab : a < b) (_hb : b ≤ 1) :
    (b - a) ≤ b * (40 * b - 40 * a) := by
  have hba : 0 < b - a := by grind
  have h40b : (1 : Rat) ≤ 40 * b := by grind
  have hstep : (b - a) * 1 ≤ (b - a) * (40 * b) :=
    Rat.mul_le_mul_of_nonneg_left h40b (Rat.le_of_lt hba)
  have hR : b * (40 * b - 40 * a) = (b - a) * (40 * b) := by grind
  rw [hR]
  grind

/-- Concrete witness for `SmallArgLog`: log y = 40*y on the interval [1/40, 1]. -/
def witnessLog : SmallArgLog := ⟨fun y => 40 * y, witness_log_gap⟩

/-- The numeric hypotheses of `lipschitz_step_violated` are jointly satisfiable
(em4 = 1/8, em2 = 1/4, e2 = 4), and for this instantiation the violated bound reads
(4/2)*(1/1000) < 40*(2*(1/8)) - 40*(2*(1/8) - 1/1000), i.e. the theorem's
conclusion holds non-vacuously. For the real instance em4 = e^{-4} = 0.0183156...,
em2 = e^{-2}, e2 = e^{2}, the same hypotheses are certified to 1e-12 in the case
reproducer (e2 * em4 = e^{-2} < 1, 1/2000 < e^{-4}, 2*e^{-4} <= 1, and the pair
A = 0.035631, B = 0.036631 lies above 1/40). -/
theorem witness_instantiation :
    (1/2000 : Rat) < 1/8 ∧ (1/8 : Rat) < 1/4 ∧ (4 : Rat) * (1/8 : Rat) < 1 ∧
    (2 : Rat) * (1/8 : Rat) ≤ 1 ∧ (1/40 : Rat) ≤ 2 * (1/8 : Rat) - 1/1000 ∧
    (4/2) * (1/1000 : Rat) < witnessLog.log (2 * (1/8 : Rat))
      - witnessLog.log (2 * (1/8 : Rat) - 1/1000) := by decide +kernel

#print axioms sphere_witness
#print axioms antipodal_attains_bound
#print axioms floor_claim_invalid
#print axioms lipschitz_step_violated
#print axioms witness_log_gap
#print axioms witness_instantiation

end HardNegLipschitz
