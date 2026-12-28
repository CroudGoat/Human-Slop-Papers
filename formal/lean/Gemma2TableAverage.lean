import Std

/- # Gemma 2 Table Average Arithmetic Forensics (arXiv:2408.00118)
Verdict: BENCHMARK/TABLE BUG (reported Average (8) = 50.0 is unattainable from displayed 8 scores). -/

namespace Gemma2TableAverage

abbrev Scores := Fin 8 → Rat

/-- Displayed MMLU, ARC-C, GSM8K, AGIEval, DROP, BBH, Winogrande and HellaSwag scores. -/
def gemma2_2b : Scores :=
  fun i => [522/10, 557/10, 243/10, 315/10, 512/10, 419/10, 713/10, 729/10][i]
def gemma1_2b : Scores :=
  fun i => [423/10, 485/10, 151/10, 242/10, 485/10, 352/10, 668/10, 717/10][i]

def mean (x : Scores) : Rat := (x 0 + x 1 + x 2 + x 3 + x 4 + x 5 + x 6 + x 7) / 8

/-- `x` can be displayed as `shown` to one decimal (closed bounds cover either tie rule). -/
def RoundsTo (x shown : Rat) : Prop := shown - 1/20 ≤ x ∧ x ≤ shown + 1/20

/-- Some unrounded scores match every displayed cell and average to the reported value. -/
def Consistent (shown : Scores) (reported : Rat) : Prop :=
  ∃ x : Scores, (∀ i, RoundsTo (x i) (shown i)) ∧ RoundsTo (mean x) reported

theorem gemma2_2b_displayed_mean : mean gemma2_2b = 50125 / 1000 := by decide +kernel

theorem gemma1_2b_displayed_mean : mean gemma1_2b = 440375 / 10000 := by decide +kernel

/-- Input rounding moves a mean of eight cells by at most 0.05. -/
theorem mean_rounding_interval (x shown : Scores) (h : ∀ i, RoundsTo (x i) (shown i)) :
    mean shown - 1/20 ≤ mean x ∧ mean x ≤ mean shown + 1/20 := by
  have h0 := h 0; have h1 := h 1; have h2 := h 2; have h3 := h 3
  have h4 := h 4; have h5 := h 5; have h6 := h 6; have h7 := h 7
  simp only [RoundsTo, mean] at *
  grind

/-- Every attainable mean lies in [50.075, 50.175], strictly above the 50.05 cut-off for 50.0. -/
theorem gemma2_2b_mean_exceeds_cutoff (x : Scores) (h : ∀ i, RoundsTo (x i) (gemma2_2b i)) :
    50075 / 1000 ≤ mean x ∧ mean x ≤ 50175 / 1000 ∧ 5005 / 100 < mean x := by
  have hm := mean_rounding_interval x gemma2_2b h
  rw [gemma2_2b_displayed_mean] at hm
  grind

theorem gemma2_2b_average_unattainable : ¬ Consistent gemma2_2b 50 := by
  intro ⟨x, hx, _, hhi⟩
  have := (gemma2_2b_mean_exceeds_cutoff x hx).2.2
  grind

/-- Control: Gemma-1 2B displays a mean of 44.0375, consistent with the reported 44.0. -/
theorem gemma1_2b_control_consistent : Consistent gemma1_2b 44 := by
  refine ⟨gemma1_2b, fun i => ?_, ?_⟩
  · simp only [RoundsTo]; grind
  · rw [gemma1_2b_displayed_mean]; simp only [RoundsTo]; decide +kernel

#print axioms gemma2_2b_displayed_mean
#print axioms gemma1_2b_displayed_mean
#print axioms mean_rounding_interval
#print axioms gemma2_2b_mean_exceeds_cutoff
#print axioms gemma2_2b_average_unattainable
#print axioms gemma1_2b_control_consistent

end Gemma2TableAverage
