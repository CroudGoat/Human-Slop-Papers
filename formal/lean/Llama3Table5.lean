import Std

/- # Llama 3 Herd of Models Table 5 interruption-percentage forensics (arXiv:2407.21783v3)
Verdict: BENCHMARK/TABLE BUG. Sec. 3.3.4 (p.12) states the remaining 419 unexpected
interruptions are classified in Table 5. The count column sums to exactly 419 and
17 of 18 rows match count/419 at the printed 0.1% precision, but the Faulty GPU row
prints 30.1% instead of 148/419 = 35.322%, so the % column sums to 94.9% and the
prose GPU share 58.7% is the sum of the wrong printed cells (true share 268/419). -/

namespace Llama3Table5

/-- Table 5 interruption counts for the 18 root-cause rows, in printed order. -/
def count : Fin 18 → Nat :=
  fun i => [148, 72, 54, 35, 32, 19, 17, 7, 7, 6, 6, 3, 3, 2, 2, 2, 2, 2][i]

/-- Table 5 printed "% of Interruptions" cells, in printed order. -/
def printed : Fin 18 → Rat :=
  fun i => [301/10, 172/10, 129/10, 84/10, 76/10, 45/10, 41/10, 17/10, 17/10,
            14/10, 14/10, 7/10, 7/10, 5/10, 5/10, 5/10, 5/10, 5/10][i]

/-- Exact count/419 percentage of row i (the quantity the % column claims to print,
up to rounding to one decimal, i.e. a tolerance of 1/20 = 0.05). -/
def exactPct (i : Fin 18) : Rat := 100 * (count i : Rat) / 419

/-- The count column sums to the 419 unexpected interruptions of the prose. -/
theorem counts_sum : count 0 + count 1 + count 2 + count 3 + count 4 + count 5 +
    count 6 + count 7 + count 8 + count 9 + count 10 + count 11 + count 12 +
    count 13 + count 14 + count 15 + count 16 + count 17 = 419 := by decide +kernel

/-- The printed % column sums to 94.9%, not 100%. -/
theorem pct_sum : printed 0 + printed 1 + printed 2 + printed 3 + printed 4 +
    printed 5 + printed 6 + printed 7 + printed 8 + printed 9 + printed 10 +
    printed 11 + printed 12 + printed 13 + printed 14 + printed 15 + printed 16 +
    printed 17 = 949/10 := by decide +kernel

theorem pct_sum_is_not_100 : (949/10 : Rat) ≠ 100 := by decide +kernel

/-- The Faulty GPU row: exact share 14800/419 = 35.322% lies more than the 0.05
rounding tolerance away from the printed 30.1% (gap 5.222 pp), so the printed cell
cannot be a rounding of count/419. -/
theorem faulty_gpu_row_inconsistent :
    ¬ (printed 0 - 1/20 ≤ exactPct 0 ∧ exactPct 0 ≤ printed 0 + 1/20) := by
  decide +kernel

theorem faulty_gpu_exact : exactPct 0 = 14800/419 ∧
    printed 0 + 1/20 < exactPct 0 - 1/20 := by decide +kernel

/-- Every other row matches count/419 at the printed 0.1% precision. -/
theorem other_17_rows_consistent :
    (printed 1 - 1/20 ≤ exactPct 1 ∧ exactPct 1 ≤ printed 1 + 1/20) ∧
    (printed 2 - 1/20 ≤ exactPct 2 ∧ exactPct 2 ≤ printed 2 + 1/20) ∧
    (printed 3 - 1/20 ≤ exactPct 3 ∧ exactPct 3 ≤ printed 3 + 1/20) ∧
    (printed 4 - 1/20 ≤ exactPct 4 ∧ exactPct 4 ≤ printed 4 + 1/20) ∧
    (printed 5 - 1/20 ≤ exactPct 5 ∧ exactPct 5 ≤ printed 5 + 1/20) ∧
    (printed 6 - 1/20 ≤ exactPct 6 ∧ exactPct 6 ≤ printed 6 + 1/20) ∧
    (printed 7 - 1/20 ≤ exactPct 7 ∧ exactPct 7 ≤ printed 7 + 1/20) ∧
    (printed 8 - 1/20 ≤ exactPct 8 ∧ exactPct 8 ≤ printed 8 + 1/20) ∧
    (printed 9 - 1/20 ≤ exactPct 9 ∧ exactPct 9 ≤ printed 9 + 1/20) ∧
    (printed 10 - 1/20 ≤ exactPct 10 ∧ exactPct 10 ≤ printed 10 + 1/20) ∧
    (printed 11 - 1/20 ≤ exactPct 11 ∧ exactPct 11 ≤ printed 11 + 1/20) ∧
    (printed 12 - 1/20 ≤ exactPct 12 ∧ exactPct 12 ≤ printed 12 + 1/20) ∧
    (printed 13 - 1/20 ≤ exactPct 13 ∧ exactPct 13 ≤ printed 13 + 1/20) ∧
    (printed 14 - 1/20 ≤ exactPct 14 ∧ exactPct 14 ≤ printed 14 + 1/20) ∧
    (printed 15 - 1/20 ≤ exactPct 15 ∧ exactPct 15 ≤ printed 15 + 1/20) ∧
    (printed 16 - 1/20 ≤ exactPct 16 ∧ exactPct 16 ≤ printed 16 + 1/20) ∧
    (printed 17 - 1/20 ≤ exactPct 17 ∧ exactPct 17 ≤ printed 17 + 1/20) := by
  decide +kernel

/-- The GPU category (Faulty GPU, GPU HBM3, GPU SRAM, GPU System Processor,
Silent Data Corruption, GPU Thermal Interface: rows 0, 1, 5, 6, 9, 10) sums to
268 interruptions. -/
theorem gpu_counts_sum : count 0 + count 1 + count 5 + count 6 + count 9 +
    count 10 = 268 := by decide +kernel

/-- The prose "58.7% of all unexpected issues" equals the sum of the printed GPU
percentage cells (including the wrong 30.1%). -/
theorem gpu_printed_sum : printed 0 + printed 1 + printed 5 + printed 6 +
    printed 9 + printed 10 = 587/10 := by decide +kernel

/-- The count-based GPU share is 268/419 = 63.962%, strictly different from the
prose 58.7%. -/
theorem gpu_share_mismatch :
    100 * (268 : Rat) / 419 = 26800/419 ∧ 26800/419 ≠ 587/10 := by decide +kernel

/-- Main verdict: with the counts as printed, the Faulty GPU percentage cell and
the prose GPU share cannot both be right. -/
theorem table5_impossible :
    ¬ (419 = count 0 + count 1 + count 2 + count 3 + count 4 + count 5 + count 6 +
        count 7 + count 8 + count 9 + count 10 + count 11 + count 12 + count 13 +
        count 14 + count 15 + count 16 + count 17 ∧
       printed 0 - 1/20 ≤ exactPct 0 ∧ exactPct 0 ≤ printed 0 + 1/20) := by
  decide +kernel

#print axioms counts_sum
#print axioms pct_sum
#print axioms pct_sum_is_not_100
#print axioms faulty_gpu_row_inconsistent
#print axioms faulty_gpu_exact
#print axioms other_17_rows_consistent
#print axioms gpu_counts_sum
#print axioms gpu_printed_sum
#print axioms gpu_share_mismatch
#print axioms table5_impossible

end Llama3Table5
