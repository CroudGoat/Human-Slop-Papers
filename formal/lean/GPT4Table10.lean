import Std

/- # GPT-4 Technical Report Table 10 USA Biolympiad row forensics (arXiv:2303.08774v6)
Verdict: BENCHMARK/TABLE BUG (App. C.1). The row "USA Biolympiad Semifinal Exam 2020"
prints 150 questions, 3.00% contamination, overall 58.17%, non-contaminated 58.17%
and contaminated-only 28.89%.
  (A) GRIM count test: 3.00% of 150 questions is 4.5, and no integer contaminated
      count k satisfies |100k/150 - 3.00| <= 0.005 (nearest: 4/150 = 2.67% and
      5/150 = 3.33%). The row is the only one of the 49 Table 10 rows with no
      feasible integer count (verified in the case reproducer).
  (B) Partition test: for any positive weight w, w*28.89 + (1-w)*58.17 < 58.17
      strictly, yet the printed overall copies the non-contaminated score verbatim;
      at the row's own w = 3.00% the mixture is 57.2916%. -/

namespace GPT4Table10

/-! ### (A) No integer contaminated count prints 3.00% at 0.01% precision

A count k of the 150 questions prints 3.00% (rounded to 0.01%) iff
2995/1000 <= 100k/150 <= 3005/1000. Every integer k is either <= 4 or >= 5. -/

/-- Case k <= 4: 100k/150 <= 100*4/150 = 8/3 = 2.667 < 2.995, below the window. -/
theorem window_below (q : Rat) (hq : q ≤ 4) : 100 * q / 150 < 2995 / 1000 := by
  rw [Rat.div_lt_iff (by decide +kernel : (0 : Rat) < 150)]
  have h : 100 * q ≤ 100 * (4 : Rat) := Rat.mul_le_mul_of_nonneg_left hq (by decide +kernel)
  grind

/-- Case k >= 5: 100k/150 >= 100*5/150 = 10/3 = 3.333 > 3.005, above the window. -/
theorem window_above (q : Rat) (hq : 5 ≤ q) : 3005 / 1000 < 100 * q / 150 := by
  rw [Rat.lt_div_iff (by decide +kernel : (0 : Rat) < 150)]
  have h : 100 * (5 : Rat) ≤ 100 * q := Rat.mul_le_mul_of_nonneg_left hq (by decide +kernel)
  grind

/-- No integer contaminated count k in {0, ..., 150} can print 3.00% at 0.01%
precision: the closed window [2.995, 3.005] lies strictly between 8/3 (k = 4)
and 10/3 (k = 5), so no multiple of 100/150 = 2/3 with integer numerator lands
inside it. -/
theorem biolympiad_no_integer_count (k : Nat) :
    (100 * (k : Rat)) / 150 < 2995 / 1000 ∨ 3005 / 1000 < (100 * (k : Rat)) / 150 := by
  by_cases h : k ≤ 4
  · exact Or.inl (window_below _ (Rat.natCast_le_natCast.mpr h))
  · have h5 : 5 ≤ k := by omega
    exact Or.inr (window_above _ (Rat.natCast_le_natCast.mpr h5))

/-- The two nearest feasible counts print 2.67% and 3.33%, straddling the window. -/
theorem nearest_feasible_counts :
    100 * (4 : Rat) / 150 = 8/3 ∧ 100 * (5 : Rat) / 150 = 10/3 := by grind

theorem window_strictly_between :
    (8/3 : Rat) < 2995/1000 ∧ (3005/1000 : Rat) < 10/3 := by decide +kernel

/-! ### (B) The overall score copies the non-contaminated score verbatim

Contaminated-only 28.89% < non-contaminated 58.17%, so any positively weighted
mixture is strictly below 58.17%. -/

/-- For any positive contamination weight w, the mixture of the two printed
sub-scores is strictly below the printed non-contaminated score. -/
theorem mixture_strictly_below (w : Rat) (hw : 0 < w) :
    w * (2889/100) + (1 - w) * (5817/100) < 5817/100 := by
  have hpos : (0 : Rat) < 2928/100 := by decide +kernel
  have hstep : w * (2889/100) + (1 - w) * (5817/100)
      = 5817/100 - w * (2928/100) := by grind
  rw [hstep]
  have hmul : 0 < w * (2928/100) := Rat.mul_pos hw hpos
  grind

/-- With the row's own printed contamination weight w = 3.00%, the mixture is
exactly 143229/2500 = 57.2916%, still strictly below the printed overall 58.17%. -/
theorem mixture_at_3pct :
    (((3/100) * (2889/100) + (1 - 3/100) * (5817/100) : Rat) = 143229/2500) ∧
    (143229/2500 : Rat) < 5817/100 := by decide +kernel

/-- The contaminated-only score is strictly below the non-contaminated score, so
the printed overall (a digit-for-digit copy of 58.17%) exceeds every positively
weighted mixture of the two printed sub-scores. -/
theorem sub_scores_ordered :
    (2889/100 : Rat) < 5817/100 ∧ (5817/100 : Rat) = 5817/100 := by decide +kernel

/-! ### Controls: neighboring rows admit exact integer counts -/

/-- LSAT (MCQ): 100 questions, 39/100 = 39.00% as printed. -/
theorem lsat_control : 100 * (39 : Rat) / 100 = 39 ∧ (39 : Rat) = 3900/100 := by
  decide +kernel

/-- AMC 10/12: 25 questions, 1/25 = 4.00% as printed. -/
theorem amc_control : 100 * (1 : Rat) / 25 = 4 ∧ (4 : Rat) = 400/100 := by
  decide +kernel

/-- USNCO Local Section 2022: 60 questions, 3/60 = 5.00% as printed. -/
theorem usnco_control : 100 * (3 : Rat) / 60 = 5 ∧ (5 : Rat) = 500/100 := by
  decide +kernel

#print axioms window_below
#print axioms window_above
#print axioms biolympiad_no_integer_count
#print axioms nearest_feasible_counts
#print axioms window_strictly_between
#print axioms mixture_strictly_below
#print axioms mixture_at_3pct
#print axioms sub_scores_ordered
#print axioms lsat_control
#print axioms amc_control
#print axioms usnco_control

end GPT4Table10
