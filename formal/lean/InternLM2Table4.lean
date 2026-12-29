import Std

/- # InternLM2 Table 4 data-ratio forensics (arXiv:2403.17297v1)
Verdict: BENCHMARK/TABLE BUG. The printed Ratio(%) column adds up to 99 against a printed
Total of 100, and the 2.17B row prints 8% where 2.17/24.40 = 8.8934% rounds to 9%. -/

namespace InternLM2Table4

/-- Retrieved stem-data tokens in billions. -/
def stemTokens : Rat := 1597 / 100

/-- Retrieved special-domain-data tokens in billions. -/
def specialTokens : Rat := 217 / 100

/-- Selected high-quality-data tokens in billions. -/
def qualityTokens : Rat := 626 / 100

/-- Printed total of the token column, in billions. -/
def totalTokens : Rat := 2440 / 100

def stemRatio : Rat := 65
def specialRatio : Rat := 8
def qualityRatio : Rat := 26
def totalRatio : Rat := 100

/-- The token column is internally consistent with its printed total. -/
theorem token_sum_equals_total :
    stemTokens + specialTokens + qualityTokens = totalTokens := by decide +kernel

/-- The printed Ratio(%) cells add up to 99, one short of the printed Total of 100. -/
theorem printed_ratio_sum : stemRatio + specialRatio + qualityRatio = 99 := by
  decide +kernel

theorem printed_ratio_short_of_total : (99 : Rat) ≠ totalRatio := by decide +kernel

/-- Percentage numerators are proportional to the token shares, so they must add up to
100% of the printed total. -/
theorem percentage_numerators_sum (t₁ t₂ t₃ total : Rat) (h : t₁ + t₂ + t₃ = total) :
    100 * t₁ + 100 * t₂ + 100 * t₃ = 100 * total := by grind

/-- The exact 2.17 / 24.40 share is 1085/122 percent. -/
theorem special_domain_exact_share :
    100 * specialTokens / totalTokens = 1085 / 122 := by decide +kernel

/-- That share lies strictly between 8.5 and 9.5, so it rounds to 9, never to 8. -/
theorem special_domain_rounds_to_nine :
    (85 / 10 : Rat) < 1085 / 122 ∧ 1085 / 122 < 95 / 10 := by decide +kernel

/-- The other two rows do round to their printed values. -/
theorem other_rows_round_correctly :
    (645 / 10 : Rat) < 100 * stemTokens / totalTokens ∧
    100 * stemTokens / totalTokens < 655 / 10 ∧
    (255 / 10 : Rat) < 100 * qualityTokens / totalTokens ∧
    100 * qualityTokens / totalTokens < 265 / 10 := by decide +kernel

/-- Replacing the single wrong cell restores the printed Total of 100. -/
theorem corrected_ratio_sum : stemRatio + 9 + qualityRatio = totalRatio := by decide +kernel

/-- Allow one unit of slop on both printed token counts and the share still exceeds 8.85%,
so the off-by-one cell survives no plausible re-rounding of the inputs. -/
theorem share_robust_to_rounding (t total : Rat)
    (ht : 2165 / 1000 ≤ t ∧ t ≤ 2175 / 1000)
    (hT : 24395 / 1000 ≤ total ∧ total ≤ 24405 / 1000) :
    885 / 100 * total < 100 * t ∧ 100 * t < 895 / 100 * total := by
  obtain ⟨ht1, ht2⟩ := ht
  obtain ⟨hT1, hT2⟩ := hT
  constructor <;> grind

#print axioms token_sum_equals_total
#print axioms printed_ratio_sum
#print axioms printed_ratio_short_of_total
#print axioms percentage_numerators_sum
#print axioms special_domain_exact_share
#print axioms special_domain_rounds_to_nine
#print axioms other_rows_round_correctly
#print axioms corrected_ratio_sum
#print axioms share_robust_to_rounding

end InternLM2Table4
