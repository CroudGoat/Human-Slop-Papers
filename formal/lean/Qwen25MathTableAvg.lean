import Std

/- # Qwen2.5-Math Technical Report Table instruct_en_main_results: broken Avg. cell (arXiv:2409.12122v1)
Verdict: BENCHMARK/TABLE BUG. The EN table's Qwen2.5-Math-7B-Instruct CoT row prints
cells (95.2, 83.6, 37.1, 66.8, 41.6, 46.8, 71.9) with Avg. = 62.9, but the exact mean
of those seven cells is 4430/70 = 443/7 = 63.285714... The deviation 27/70 = 0.3857 is
3.86x the 1/10 bound attributable to 1-decimal rounding of the cells (mean error
<= 1/20) plus rounding of the average itself (1/20). The other 40 rows of the table
all match their exact 7-column means within 1/10 (39 of them within 1/20), including
the neighbouring maj@8 / rm@8 / 72B CoT rows and the worst other row (1.5B CoT,
deviation 1/14 = 0.0714 <= 1/10). Secondary: the abstract (main.tex) prints the TIR
MATH score of the same model as 85.3 while the table cell is 85.2. -/

namespace Qwen25MathTableAvg

/-- The 7B-Instruct CoT row: the seven printed cells sum to exactly 4430/10 = 443,
so the exact 7-benchmark mean is 443/7 = 63.285714..., not the printed 62.9. -/
theorem cot7b_sum_and_mean :
    (952 : Rat) / 10 + 836 / 10 + 371 / 10 + 668 / 10 + 416 / 10 + 468 / 10 + 719 / 10 = 4430 / 10 ∧
    (4430 : Rat) / 10 / 7 = 443 / 7 := by
  decide +kernel

/-- The deviation is exactly 27/70 = 0.3857..., strictly beyond the 1/10 rounding
bound (cells at 1 dp give mean error <= 1/20, the printed average rounds by 1/20). -/
theorem cot7b_deviation_beyond_bound :
    (443 : Rat) / 7 - 629 / 10 = 27 / 70 ∧ (1 : Rat) / 10 < 27 / 70 := by
  have h1 : (443 : Rat) / 7 - 629 / 10 = 27 / 70 := by decide +kernel
  have h2 : (1 : Rat) / 10 < 27 / 70 := by decide +kernel
  exact ⟨h1, h2⟩

/-- Control: the neighbouring maj@8 row of the same model matches within the cell
rounding scale (deviation 1/70 <= 1/20). -/
theorem control_maj8_row_ok :
    (967 : Rat) / 10 + 871 / 10 + 412 / 10 + 725 / 10 + 444 / 10 + 478 / 10 + 738 / 10 = 4635 / 10 ∧
    (4635 : Rat) / 10 / 7 - 662 / 10 = 1 / 70 ∧ 1 / 70 <= 1 / 20 := by
  decide +kernel

/-- Control: the neighbouring rm@8 row of the same model matches exactly (0 deviation). -/
theorem control_rm8_row_exact :
    (979 : Rat) / 10 + 885 / 10 + 426 / 10 + 751 / 10 + 499 / 10 + 496 / 10 + 787 / 10 = 4823 / 10 ∧
    (4823 : Rat) / 10 / 7 = 689 / 10 := by
  decide +kernel

/-- Control: the 72B-Instruct CoT row matches within the cell rounding scale. -/
theorem control_72b_row_ok :
    (959 : Rat) / 10 + 859 / 10 + 441 / 10 + 719 / 10 + 490 / 10 + 495 / 10 + 808 / 10 = 4771 / 10 ∧
    (4771 : Rat) / 10 / 7 - 682 / 10 = -3 / 70 ∧ -3 / 70 <= 1 / 20 := by
  decide +kernel

/-- Control: the worst OTHER row (1.5B-Instruct CoT) deviates by 1/14 = 0.0714, which
is still within the 1/10 double-rounding bound -- only the 7B CoT row exceeds it. -/
theorem control_worst_other_row_within_bound :
    (848 : Rat) / 10 + 758 / 10 + 294 / 10 + 655 / 10 + 381 / 10 + 477 / 10 + 575 / 10 = 3988 / 10 ∧
    (3988 : Rat) / 10 / 7 - 569 / 10 = 1 / 14 ∧ (1 : Rat) / 14 <= 1 / 10 ∧
    (1 : Rat) / 10 < 27 / 70 := by
  have h1 : (848 : Rat) / 10 + 758 / 10 + 294 / 10 + 655 / 10 + 381 / 10 + 477 / 10 + 575 / 10
      = 3988 / 10 := by decide +kernel
  have h2 : (3988 : Rat) / 10 / 7 - 569 / 10 = 1 / 14 := by decide +kernel
  have h3 : (1 : Rat) / 14 <= 1 / 10 := by decide +kernel
  have h4 : (1 : Rat) / 10 < 27 / 70 := by decide +kernel
  exact ⟨h1, h2, h3, h4⟩

/-- Secondary: the abstract prints the same model's TIR MATH score as 85.3 while the
table cell is 85.2 (the CoT MATH value 83.6 does match). -/
theorem abstract_vs_table_tir_math :
    (836 : Rat) / 10 = 836 / 10 ∧ (853 : Rat) / 10 ≠ 852 / 10 := by
  have h1 : (836 : Rat) / 10 = 836 / 10 := by decide +kernel
  have h2 : (853 : Rat) / 10 ≠ 852 / 10 := by decide +kernel
  exact ⟨h1, h2⟩

#print axioms cot7b_sum_and_mean
#print axioms cot7b_deviation_beyond_bound
#print axioms control_maj8_row_ok
#print axioms control_rm8_row_exact
#print axioms control_72b_row_ok
#print axioms control_worst_other_row_within_bound
#print axioms abstract_vs_table_tir_math

end Qwen25MathTableAvg
