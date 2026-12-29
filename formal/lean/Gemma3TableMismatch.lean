import Std

/- # Gemma 3 Table 6 vs Table 18 shared-cell forensics (arXiv:2503.19786v1)
Verdict: BENCHMARK/TABLE BUG. Both tables report instruction-tuned Gemma 3 models
zero-shot with one protocol per benchmark (Table 21). MATH and GMMLU-Lite agree
digit-for-digit for all four models, but LiveCodeBench and HiddenMath contradict
for every model (largest gap 12.6 vs 23.0 = +10.4 at 4B). -/

namespace Gemma3TableMismatch

/-- Table 6 (p.5) LiveCodeBench scores for Gemma 3 1B/4B/12B/27B (IT, zero-shot). -/
def t6LiveCodeBench : Fin 4 → Rat :=
  fun i => [19/10, 126/10, 246/10, 297/10][i]

/-- Table 18 (p.22) LiveCodeBench scores for the same four models. -/
def t18LiveCodeBench : Fin 4 → Rat :=
  fun i => [50/10, 230/10, 320/10, 390/10][i]

/-- Table 6 MATH scores. -/
def t6Math : Fin 4 → Rat :=
  fun i => [480/10, 756/10, 838/10, 890/10][i]

/-- Table 18 MATH scores. -/
def t18Math : Fin 4 → Rat :=
  fun i => [480/10, 756/10, 838/10, 890/10][i]

/-- Table 6 HiddenMath scores. -/
def t6HiddenMath : Fin 4 → Rat :=
  fun i => [158/10, 430/10, 545/10, 603/10][i]

/-- Table 18 HiddenMath scores. -/
def t18HiddenMath : Fin 4 → Rat :=
  fun i => [150/10, 420/10, 510/10, 560/10][i]

/-- Table 6 GMMLU-Lite scores. -/
def t6GMMLU : Fin 4 → Rat :=
  fun i => [342/10, 545/10, 695/10, 751/10][i]

/-- Table 18 GMMLU-Lite scores. -/
def t18GMMLU : Fin 4 → Rat :=
  fun i => [342/10, 545/10, 695/10, 751/10][i]

/-- MATH agrees digit-for-digit between the two tables for all four models. -/
theorem math_identical :
    t6Math 0 = t18Math 0 ∧ t6Math 1 = t18Math 1 ∧
    t6Math 2 = t18Math 2 ∧ t6Math 3 = t18Math 3 := by decide +kernel

/-- GMMLU-Lite agrees digit-for-digit between the two tables for all four models. -/
theorem gmmlu_identical :
    t6GMMLU 0 = t18GMMLU 0 ∧ t6GMMLU 1 = t18GMMLU 1 ∧
    t6GMMLU 2 = t18GMMLU 2 ∧ t6GMMLU 3 = t18GMMLU 3 := by decide +kernel

/-- LiveCodeBench contradicts between the two tables for all four models. -/
theorem livecodebench_all_differ :
    t6LiveCodeBench 0 ≠ t18LiveCodeBench 0 ∧
    t6LiveCodeBench 1 ≠ t18LiveCodeBench 1 ∧
    t6LiveCodeBench 2 ≠ t18LiveCodeBench 2 ∧
    t6LiveCodeBench 3 ≠ t18LiveCodeBench 3 := by decide +kernel

/-- HiddenMath contradicts between the two tables for all four models. -/
theorem hiddenmath_all_differ :
    t6HiddenMath 0 ≠ t18HiddenMath 0 ∧
    t6HiddenMath 1 ≠ t18HiddenMath 1 ∧
    t6HiddenMath 2 ≠ t18HiddenMath 2 ∧
    t6HiddenMath 3 ≠ t18HiddenMath 3 := by decide +kernel

/- Exactly 8 of the 16 shared cells are identical and 8 are contradictory. -/

/-- The largest LiveCodeBench gap: 12.6 (T6) vs 23.0 (T18) at 4B. -/
theorem livecodebench_4b_gap :
    t18LiveCodeBench 1 - t6LiveCodeBench 1 = 104/10 ∧
    t6LiveCodeBench 1 = 126/10 ∧ t18LiveCodeBench 1 = 230/10 := by decide +kernel

/-- The 27B LiveCodeBench gap quoted in the summary: 29.7 vs 39.0 = +9.3. -/
theorem livecodebench_27b_gap :
    t18LiveCodeBench 3 - t6LiveCodeBench 3 = 93/10 ∧
    t6LiveCodeBench 3 = 297/10 ∧ t18LiveCodeBench 3 = 390/10 := by decide +kernel

/-- The largest HiddenMath gap: 60.3 (T6) vs 56.0 (T18) at 27B = -4.3. -/
theorem hiddenmath_27b_gap :
    t18HiddenMath 3 - t6HiddenMath 3 = -43/10 := by decide +kernel

/-- Since MATH and GMMLU-Lite match exactly, the two tables describe the same
run, so at least one table is wrong in each contradicting cell. -/
theorem same_run_but_contradictory_cells :
    (∀ i : Fin 4, t6Math i = t18Math i) ∧ (∀ i : Fin 4, t6GMMLU i = t18GMMLU i) ∧
    (∀ i : Fin 4, t6LiveCodeBench i ≠ t18LiveCodeBench i) ∧
    (∀ i : Fin 4, t6HiddenMath i ≠ t18HiddenMath i) := by decide +kernel

#print axioms math_identical
#print axioms gmmlu_identical
#print axioms livecodebench_all_differ
#print axioms hiddenmath_all_differ
#print axioms livecodebench_4b_gap
#print axioms livecodebench_27b_gap
#print axioms hiddenmath_27b_gap
#print axioms same_run_but_contradictory_cells

end Gemma3TableMismatch
