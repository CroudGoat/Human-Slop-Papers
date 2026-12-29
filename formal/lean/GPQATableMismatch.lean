import Std

/- # GPQA Table 2 / Table 5 validator-accuracy forensics (arXiv:2311.12022v1)
Verdict: BENCHMARK/TABLE BUG. Table 2 and Table 5 report different expert and non-expert
validator accuracies for all six (subset, validator) cells, and the Table 3 domain breakdown
with counts summing to 546 admits Table 2's extended-set values while excluding Table 5's. -/

namespace GPQATableMismatch

/-- Table 2 (`tab:split_acc`) expert-validator accuracies for the extended (546), main (448)
and diamond (198) subsets. -/
def table2Expert : Fin 3 → Rat := fun i => [648 / 10, 719 / 10, 813 / 10][i]

/-- Table 2 non-expert validator accuracies for the same three subsets. -/
def table2NonExpert : Fin 3 → Rat := fun i => [341 / 10, 304 / 10, 221 / 10][i]

/-- Table 5 (`table:baselines`) expert-validator row for the same three subsets. -/
def table5Expert : Fin 3 → Rat := fun i => [654 / 10, 725 / 10, 812 / 10][i]

/-- Table 5 non-expert validator row for the same three subsets. -/
def table5NonExpert : Fin 3 → Rat := fun i => [339 / 10, 305 / 10, 219 / 10][i]

/-- All six validator cells differ between the two tables. -/
theorem all_six_validator_cells_differ :
    table2Expert 0 ≠ table5Expert 0 ∧ table2NonExpert 0 ≠ table5NonExpert 0 ∧
    table2Expert 1 ≠ table5Expert 1 ∧ table2NonExpert 1 ≠ table5NonExpert 1 ∧
    table2Expert 2 ≠ table5Expert 2 ∧ table2NonExpert 2 ≠ table5NonExpert 2 := by
  decide +kernel

/-- Table 3 (`tab:domains`) question counts per domain in the extended set. -/
def domainCount : Fin 3 → Nat := fun i => [105, 227, 214][i]

def domainExpert : Fin 3 → Rat := fun i => [667 / 10, 573 / 10, 72][i]

def domainNonExpert : Fin 3 → Rat := fun i => [432 / 10, 325 / 10, 314 / 10][i]

def domainDelta : Fin 3 → Rat := fun i => [235 / 10, 248 / 10, 406 / 10][i]

/-- Question-count weighted mean of a per-domain accuracy triple. -/
def weighted (a : Fin 3 → Rat) : Rat :=
  (105 * a 0 + 227 * a 1 + 214 * a 2) / 546

/-- The three domain counts add up to the extended-set size. -/
theorem domain_counts_total : domainCount 0 + domainCount 1 + domainCount 2 = 546 := by
  decide +kernel

/-- Table 3's own delta column is expert minus non-expert in every domain. -/
theorem delta_column_consistent :
    domainExpert 0 - domainNonExpert 0 = domainDelta 0 ∧
    domainExpert 1 - domainNonExpert 1 = domainDelta 1 ∧
    domainExpert 2 - domainNonExpert 2 = domainDelta 2 := by decide +kernel

theorem weighted_expert : weighted domainExpert = 8433 / 130 := by decide +kernel

theorem weighted_non_expert : weighted domainNonExpert = 186331 / 5460 := by decide +kernel

/-- One-decimal rounding of the domain cells moves the weighted mean by at most 0.05. -/
theorem weighted_stable (a b : Fin 3 → Rat)
    (h : ∀ k, b k - 1/20 ≤ a k ∧ a k ≤ b k + 1/20) :
    weighted b - 1/20 ≤ weighted a ∧ weighted a ≤ weighted b + 1/20 := by
  have h0 := h 0; have h1 := h 1; have h2 := h 2
  simp only [weighted] at *
  constructor <;> grind

/-- Any domain-level expert accuracies that round to Table 3's cells give an extended-set
expert accuracy inside `[64.8192, 64.9192]`. -/
theorem extended_expert_recomputed (a : Fin 3 → Rat)
    (h : ∀ k, domainExpert k - 1/20 ≤ a k ∧ a k ≤ domainExpert k + 1/20) :
    8433 / 130 - 1/20 ≤ weighted a ∧ weighted a ≤ 8433 / 130 + 1/20 := by
  have hb := weighted_stable a domainExpert h
  rw [weighted_expert] at hb
  exact hb

/-- The same recomputation for non-expert accuracy gives `[34.0766, 34.1766]`. -/
theorem extended_non_expert_recomputed (a : Fin 3 → Rat)
    (h : ∀ k, domainNonExpert k - 1/20 ≤ a k ∧ a k ≤ domainNonExpert k + 1/20) :
    186331 / 5460 - 1/20 ≤ weighted a ∧ weighted a ≤ 186331 / 5460 + 1/20 := by
  have hb := weighted_stable a domainNonExpert h
  rw [weighted_non_expert] at hb
  exact hb

/-- A printed one-decimal value is reachable when its rounding interval meets `center ± 0.05`. -/
def Compatible (reported center : Rat) : Prop :=
  center - 1 / 10 ≤ reported ∧ reported ≤ center + 1 / 10

/-- Table 2's extended-set expert accuracy is reachable from the Table 3 breakdown. -/
theorem table2_extended_expert_reachable : Compatible (648 / 10) (8433 / 130) := by
  simp only [Compatible]
  decide +kernel

/-- Table 5's extended-set expert accuracy lies outside every value the breakdown allows. -/
theorem table5_extended_expert_unreachable (a : Fin 3 → Rat)
    (h : ∀ k, domainExpert k - 1/20 ≤ a k ∧ a k ≤ domainExpert k + 1/20) :
    ¬ Compatible (654 / 10) (weighted a) := by
  have hb := extended_expert_recomputed a h
  simp only [Compatible] at *
  grind

/-- Table 2's extended-set non-expert accuracy is reachable from the same breakdown. -/
theorem table2_extended_non_expert_reachable :
    Compatible (341 / 10) (186331 / 5460) := by
  simp only [Compatible]
  decide +kernel

/-- Table 5's extended-set non-expert accuracy is outside the allowed range as well. -/
theorem table5_extended_non_expert_unreachable (a : Fin 3 → Rat)
    (h : ∀ k, domainNonExpert k - 1/20 ≤ a k ∧ a k ≤ domainNonExpert k + 1/20) :
    ¬ Compatible (339 / 10) (weighted a) := by
  have hb := extended_non_expert_recomputed a h
  simp only [Compatible] at *
  grind

#print axioms all_six_validator_cells_differ
#print axioms domain_counts_total
#print axioms delta_column_consistent
#print axioms weighted_expert
#print axioms weighted_non_expert
#print axioms weighted_stable
#print axioms extended_expert_recomputed
#print axioms extended_non_expert_recomputed
#print axioms table2_extended_expert_reachable
#print axioms table5_extended_expert_unreachable
#print axioms table2_extended_non_expert_reachable
#print axioms table5_extended_non_expert_unreachable

end GPQATableMismatch
