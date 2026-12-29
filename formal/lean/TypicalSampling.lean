import Std

/- # Locally Typical Sampling (arXiv:2202.00666v6) Sec.3
Verdict: COUNTEREXAMPLE PROVEN (the complement of the typicality bound is
misstated as `P(y ∉ T_ε) → 1 - ε`; the correct bound is `P(y ∉ T_ε) ≤ ε → 0`). -/

namespace TypicalSampling

/-- A finite probability distribution: nonnegative weights summing to 1.
Outcomes are represented by their weights; an event is a predicate on weights. -/
structure Dist where
  weights : List Rat
  nonneg : ∀ w ∈ weights, 0 ≤ w
  total : weights.sum = 1

/-- Probability of an event under a `Dist`. -/
def prob (d : Dist) (p : Rat → Bool) : Rat :=
  (d.weights.map (fun w => if p w then w else 0)).sum

/-- Splitting lemma: an event and its complement partition the total mass. -/
theorem map_sum_split : ∀ (l : List Rat) (p : Rat → Bool),
    (l.map (fun w => if p w then w else 0)).sum
      + (l.map (fun w => if (!(p w)) then w else 0)).sum = l.sum := by
  intro l p
  have key : ∀ w : Rat, (if p w then w else 0) + (if (!(p w)) then w else 0) = w := by
    intro w
    by_cases hp : p w = true
    · simp [hp, Rat.add_zero]
    · have hp' : p w = false := by grind
      simp [hp', Rat.zero_add]
  induction l with
  | nil => simp [Rat.add_zero]
  | cons a _ => simp only [List.map_cons, List.sum_cons]; grind [key a]

/-- Complement law: `P(A) + P(Aᶜ) = 1` for every event. -/
theorem prob_complement (d : Dist) (p : Rat → Bool) :
    prob d p + prob d (fun w => !(p w)) = 1 := by
  have h := map_sum_split d.weights p
  unfold prob at h ⊢
  exact h.trans d.total

/-- Corrected statement: typicality `P(T_ε) ≥ 1 - ε` bounds the complement by `ε`. -/
theorem outside_le_eps (d : Dist) (T : Rat → Bool) (eps : Rat)
    (h : 1 - eps ≤ prob d T) :
    prob d (fun w => !(T w)) ≤ eps := by
  have hc := prob_complement d T
  grind

/-- The paper's claimed limit `P(y ∉ T_ε) → 1 - ε` is inconsistent with the
typicality bound for every `ε < 1/2`: the two would force `1 ≥ 2 - 2ε > 1`. -/
theorem paper_claim_contradicts_typicality (d : Dist) (T : Rat → Bool) (eps : Rat)
    (h : 1 - eps ≤ prob d T) (heps : eps < 1/2) :
    prob d (fun w => !(T w)) ≠ 1 - eps := by
  intro heq
  have hc := prob_complement d T
  grind

/-- Concrete instance: the paper's own biased coin as a two-outcome space. -/
def coin : Dist where
  weights := [3/5, 2/5]
  nonneg := by decide +kernel
  total := by decide +kernel

/-- The event "outcome 0" (identified by its weight 3/5). -/
def ev : Rat → Bool := fun w => w = 3/5

theorem coin_inside_exact : prob coin ev = 3/5 := by decide +kernel

/-- Exact complement probability of the coin example: 2/5, not `1 - ε`. -/
theorem coin_outside_exact : prob coin (fun w => !(ev w)) = 2/5 := by decide +kernel

/-- At `ε = 2/5` typicality holds exactly (`P(T) = 3/5 ≥ 3/5`), yet the
paper's claimed limit `1 - ε = 3/5` differs from the true complement `2/5`. -/
theorem coin_paper_claim_false : prob coin (fun w => !(ev w)) ≠ 1 - 2/5 := by
  decide +kernel

#print axioms Dist
#print axioms prob
#print axioms map_sum_split
#print axioms prob_complement
#print axioms outside_le_eps
#print axioms paper_claim_contradicts_typicality
#print axioms coin
#print axioms ev
#print axioms coin_inside_exact
#print axioms coin_outside_exact
#print axioms coin_paper_claim_false

end TypicalSampling
