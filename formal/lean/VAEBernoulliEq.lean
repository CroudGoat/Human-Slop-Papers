import Std

/- # Auto-Encoding Variational Bayes: broken Bernoulli decoder equation (arXiv:1312.6114v1)
Verdict: COUNTEREXAMPLE PROVEN (two independent defects, both fixed upstream).
  The v1-v4 decoder example prints `log p(x|z) = sum_i [x_i log y_i - (1-x_i) log(1-y_i)]`
  with `y = exp(W2 tanh(W1 z + b1) + b2)`.
  Defect A (domain): exp is unbounded, so y can exceed 1 and `log(1-y)` is undefined.
  Defect B (sign): the `-` inverts the second log-pmf term, so the "log-likelihood"
  can be positive (at x=0, y=1/4 it equals +log(4/3) = +0.287682 > 0).
  arXiv v5 fixed A (y = sigmoid), v6 fixed B (`+` sign); v11 Appendix C.1 carries both.

Formal model: exp/log are captured order-theoretically. `IsExpLike e` says e is strictly
increasing with e 0 = 1 (the two properties of exp used here); `IsLogLike f` says f is
strictly increasing with f 1 = 0 (the two properties of log used here). Both classes are
non-empty (witnesses below), so nothing is vacuous. -/

namespace VAEBernoulliEq

/-- The v1 printed formula `x log y - (1-x) log(1-y)` with symbolic log values. -/
def v1Formula (x L0 L1 : Rat) : Rat := x * L0 - (1 - x) * L1

/-- The true Bernoulli log-pmf `x log y + (1-x) log(1-y)` (v6+ corrected sign). -/
def trueFormula (x L0 L1 : Rat) : Rat := x * L0 + (1 - x) * L1

/-- Order-theoretic exp abstraction: strictly increasing with e 0 = 1. -/
def IsExpLike (e : Rat → Rat) : Prop := (∀ a b : Rat, a < b → e a < e b) ∧ e 0 = 1

/-- Order-theoretic log abstraction: strictly increasing with f 1 = 0. -/
def IsLogLike (f : Rat → Rat) : Prop := (∀ a b : Rat, a < b → f a < f b) ∧ f 1 = 0

/-! ### Defect B: the sign error is an exact algebraic inversion -/

/-- At x = 0 the v1 formula is the exact negation of the true log-pmf,
whatever the log values are. -/
theorem v1_negates_true_at_x0 (L0 L1 : Rat) :
    v1Formula 0 L0 L1 = -(trueFormula 0 L0 L1) := by
  simp only [v1Formula, trueFormula]
  grind

/-- General identity: v1 - true = -2 * (1-x) * log(1-y), so the two formulas agree
exactly when x = 1 and are maximally different at x = 0. -/
theorem v1_minus_true_identity (x L0 L1 : Rat) :
    v1Formula x L0 L1 - trueFormula x L0 L1 = -2 * (1 - x) * L1 := by
  simp only [v1Formula, trueFormula]
  grind

/-! ### Defect A: y = exp(...) exceeds 1, so log(1-y) is undefined -/

/-- The parameter point W2 = 0, b2 = 1 reaches pre-activation 1 whatever the
tanh output t is, so pre > 0 is an ordinary reachable parameter point. -/
theorem reachable_pre_one (t : Rat) : (0 : Rat) * t + 1 = 1 := by
  grind

/-- For any exp-like e, y = e 1 satisfies y > 1: not a Bernoulli probability
(requires 0 < y < 1), and the argument 1 - y of log(1-y) is negative. -/
theorem exp_like_y_not_probability (e : Rat → Rat) (he : IsExpLike e) :
    1 < e 1 ∧ ¬(0 < e 1 ∧ e 1 < 1) ∧ 1 - e 1 < 0 := by
  obtain ⟨hmono, h0⟩ := he
  have hone : (0 : Rat) < 1 := by decide +kernel
  have hlt : e 0 < e 1 := hmono 0 1 hone
  rw [h0] at hlt
  refine ⟨hlt, ?_, ?_⟩
  · intro ⟨hpos, hlt2⟩
    grind
  · grind

/-! ### Defect B formalized: the v1 "log-likelihood" is positive, its implied pmf > 1 -/

/-- For 0 < y < 1, a log-like f maps both y and 1-y strictly below 0. -/
theorem log_like_frac_neg (f : Rat → Rat) (hf : IsLogLike f) (y : Rat) (hy : 0 < y) (hy1 : y < 1) :
    f y < 0 ∧ f (1 - y) < 0 := by
  obtain ⟨hmono, h1⟩ := hf
  have hsub_lt : 1 - y < 1 := by grind
  have hfy : f y < f 1 := hmono y 1 hy1
  have hf1y : f (1 - y) < f 1 := hmono (1 - y) 1 hsub_lt
  rw [h1] at hfy hf1y
  exact ⟨hfy, hf1y⟩

/-- At the paper-scale example x = 0, y = 1/4: the v1 formula is strictly positive and,
for any exp-like e, its implied "probability" e(v1) exceeds 1 (true value: exp(log 4/3) = 4/3). -/
theorem v1_positive_loglik_quarter (f e : Rat → Rat) (hf : IsLogLike f) (he : IsExpLike e) :
    0 < v1Formula 0 (f (1 / 4)) (f (3 / 4)) ∧
    1 < e (v1Formula 0 (f (1 / 4)) (f (3 / 4))) := by
  have hres := log_like_frac_neg f hf (1 / 4) (by decide +kernel) (by decide +kernel)
  have h34 : (1 : Rat) - 1 / 4 = 3 / 4 := by decide +kernel
  rw [h34] at hres
  have hneg : f (3 / 4) < 0 := hres.2
  obtain ⟨hemono, he0⟩ := he
  have hv1 : v1Formula 0 (f (1 / 4)) (f (3 / 4)) = -f (3 / 4) := by
    simp only [v1Formula]
    grind
  rw [hv1]
  refine ⟨by grind, ?_⟩
  have hlt : e 0 < e (-f (3 / 4)) := hemono 0 (-f (3 / 4)) (by grind)
  rw [he0] at hlt
  exact hlt

/-! ### Matched control: the v6+ corrected equation is a genuine log-pmf -/

/-- With the corrected `+` sign, both x = 0 and x = 1 give a strictly negative log-pmf
for every valid probability y in (0,1), for any log-like f. -/
theorem corrected_nonpos (f : Rat → Rat) (hf : IsLogLike f) (y : Rat) (hy : 0 < y) (hy1 : y < 1) :
    trueFormula 0 (f y) (f (1 - y)) < 0 ∧ trueFormula 1 (f y) (f (1 - y)) < 0 := by
  obtain ⟨hfy, hf1y⟩ := log_like_frac_neg f hf y hy hy1
  have h0 : trueFormula 0 (f y) (f (1 - y)) = f (1 - y) := by
    simp only [trueFormula]
    grind
  have h1 : trueFormula 1 (f y) (f (1 - y)) = f y := by
    simp only [trueFormula]
    grind
  rw [h0, h1]
  exact ⟨hf1y, hfy⟩

/-! ### Non-vacuity witnesses for the exp-like / log-like abstractions -/

/-- `x ↦ x - 1` is strictly increasing with value 0 at 1, so IsLogLike is inhabited. -/
theorem log_like_witness : IsLogLike (fun x : Rat => x - 1) := by
  refine ⟨fun a b hab => ?_, by decide +kernel⟩
  grind

/-- `x ↦ x + 1` is strictly increasing with value 1 at 0, so IsExpLike is inhabited. -/
theorem exp_like_witness : IsExpLike (fun x : Rat => x + 1) := by
  refine ⟨fun a b hab => ?_, by decide +kernel⟩
  grind

#print axioms v1_negates_true_at_x0
#print axioms v1_minus_true_identity
#print axioms reachable_pre_one
#print axioms exp_like_y_not_probability
#print axioms log_like_frac_neg
#print axioms v1_positive_loglik_quarter
#print axioms corrected_nonpos
#print axioms log_like_witness
#print axioms exp_like_witness

end VAEBernoulliEq
