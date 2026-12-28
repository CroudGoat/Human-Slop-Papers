import Std

/- # Llama 2 Table 4 Math Column Discrepancy (arXiv:2307.09288)
Verdict: BENCHMARK/TABLE BUG (7B/13B Math column equals GSM8K alone, not avg(GSM8K, MATH)). -/

namespace Llama2Table4

def avg2 (a b : Rat) : Rat := (a + b) / 2

def WithinTol (x y : Rat) : Prop := x - 1/20 ≤ y ∧ y ≤ x + 1/20

/-- Llama 2 7B has GSM8K=14.6, MATH=2.5 (avg=8.55), yet Table 4 reports Math=14.6. -/
def Llama2_7B_MatchesAvg : Prop := WithinTol (avg2 (146/10) (25/10)) (146/10)

theorem llama2_7b_not_average : ¬ Llama2_7B_MatchesAvg := by
  intro ⟨_, hhi⟩
  simp only [avg2] at hhi
  grind

/-- Control: MPT 7B reported 4.90 matches avg(6.8, 3.0) = 4.90. -/
theorem mpt_7b_control_matches : WithinTol (avg2 (68/10) 3) (49/10) := by
  simp only [WithinTol, avg2]; grind

#print axioms llama2_7b_not_average
#print axioms mpt_7b_control_matches

end Llama2Table4
