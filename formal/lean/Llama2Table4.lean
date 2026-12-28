import Std

/- # Llama 2 Table 4 Math Column Discrepancy (arXiv:2307.09288)
Verdict: BENCHMARK/TABLE BUG (7B/13B Math column equals GSM8K alone, not avg(GSM8K, MATH)). -/

namespace Llama2Table4

/-- Appendix GSM8K and MATH scores with the Math value reported in Table 4. -/
structure Row where
  gsm8k : Rat
  math : Rat
  reported : Rat

def llama2_7b : Row := ⟨146/10, 25/10, 146/10⟩
def llama2_13b : Row := ⟨287/10, 39/10, 287/10⟩
def llama2_34b : Row := ⟨422/10, 624/100, 242/10⟩
def llama2_70b : Row := ⟨568/10, 135/10, 352/10⟩
def mpt_7b : Row := ⟨68/10, 30/10, 49/10⟩

def Row.avg (r : Row) : Rat := (r.gsm8k + r.math) / 2

/-- The reported value is within display rounding (0.05) of the defined average. -/
def Row.MatchesAvg (r : Row) : Prop :=
  r.avg - 1/20 ≤ r.reported ∧ r.reported ≤ r.avg + 1/20

instance (r : Row) : Decidable r.MatchesAvg := inferInstanceAs (Decidable (_ ∧ _))

/-- 7B averages 8.55 but reports 14.6, its GSM8K score. -/
theorem llama2_7b_not_average :
    llama2_7b.avg = 855/100 ∧ ¬ llama2_7b.MatchesAvg ∧ llama2_7b.reported = llama2_7b.gsm8k := by
  decide +kernel

/-- 13B averages 16.3 but reports 28.7, its GSM8K score. -/
theorem llama2_13b_not_average :
    llama2_13b.avg = 163/10 ∧ ¬ llama2_13b.MatchesAvg ∧
    llama2_13b.reported = llama2_13b.gsm8k := by
  decide +kernel

/-- Controls: Llama 2 34B and 70B and MPT 7B match the defined average. -/
theorem controls_match_average :
    llama2_34b.MatchesAvg ∧ llama2_70b.MatchesAvg ∧ mpt_7b.MatchesAvg := by
  decide +kernel

#print axioms llama2_7b_not_average
#print axioms llama2_13b_not_average
#print axioms controls_match_average

end Llama2Table4
