import Std

/- # Gemma 2 Table Average Arithmetic Forensics (arXiv:2408.00118)
Verdict: BENCHMARK/TABLE BUG (reported Average (8) = 50.0 is unattainable from displayed 8 scores). -/

namespace Gemma2TableAverage

/-- Maximum rounding perturbation on each 1-decimal displayed score is 0.05. -/
def WithinRoundingBound (mean reported : Rat) : Prop :=
  mean - 1/20 ≤ reported ∧ reported ≤ mean + 1/20

def Gemma2ReportedConsistent : Prop :=
  WithinRoundingBound (50125/1000) 50

theorem gemma2_2b_average_unattainable : ¬ Gemma2ReportedConsistent := by
  intro ⟨hlo, _⟩
  grind

/-- Control: Gemma-1 2B displayed mean 44.0375 is consistent with reported 44.0. -/
theorem gemma1_2b_control_consistent : WithinRoundingBound (440375/10000) 44 := by
  simp only [WithinRoundingBound]; grind

#print axioms gemma2_2b_average_unattainable
#print axioms gemma1_2b_control_consistent

end Gemma2TableAverage
