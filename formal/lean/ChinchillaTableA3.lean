import Std

/- # Chinchilla Table 3 FLOPs Forensics (arXiv:2203.15556)
Verdict: BENCHMARK/TABLE BUG. The 175B Approach-3 cell prints 1.26e+24 FLOPs for 12.0T
tokens, ten times below 6ND = 1.26e+25, and it breaks monotonicity against the 67B row.
The page-8 prose pairs (4.41e+24 / 4.2T) are the 6ND-exact ones, 14.5% above Table 3. -/

namespace ChinchillaTableA3

/-- One printed row of Table 3 in Appendix C.2 (`tab:compute23`).
Parameters are stored in billions (N / 1e9), FLOPs in units of 1e19 (C / 1e19) and tokens
in trillions (D / 1e12), so `6ND` lands in the same FLOPs unit as `600 * params * tokens`. -/
structure Row where
  params : Rat
  flops : Rat
  tokens : Rat

def m400 : Row := ⟨4 / 10, 221 / 100, 92 / 10000⟩   -- 400M:  2.21e+19, 9.2 Billion
def b1 : Row := ⟨1, 162 / 10, 271 / 10000⟩          -- 1B:    1.62e+20, 27.1 Billion
def b10 : Row := ⟨10, 2460, 4101 / 10000⟩           -- 10B:   2.46e+22, 410.1 Billion
def b67 : Row := ⟨67, 171000, 41 / 10⟩              -- 67B:   1.71e+24, 4.1 Trillion
def b175 : Row := ⟨175, 126000, 12⟩                 -- 175B:  1.26e+24, 12.0 Trillion
def b280 : Row := ⟨280, 3520000, 201 / 10⟩          -- 280B:  3.52e+25, 20.1 Trillion
def b520 : Row := ⟨520, 13600000, 435 / 10⟩         -- 520B:  1.36e+26, 43.5 Trillion
def t1 : Row := ⟨1000, 56500000, 941 / 10⟩          -- 1T:    5.65e+26, 94.1 Trillion
def t10 : Row := ⟨10000, 8550000000, 2851 / 2⟩      -- 10T:   8.55e+28, 1425.5 Trillion

/-- The nine printed rows of the Approach 3 block, in ascending model size. -/
def a3 : Fin 9 → Row := fun i => [m400, b1, b10, b67, b175, b280, b520, t1, t10][i]

/-- `6ND` for a row, expressed in units of 1e19 FLOPs. -/
def sixND (r : Row) : Rat := 600 * (r.params * r.tokens)

/-- Printed FLOPs cell divided by the `6ND` estimate it is supposed to report. -/
def ratio (r : Row) : Rat := r.flops / sixND r

theorem b175_printed_flops : b175.flops = 126000 := by decide +kernel

theorem b175_sixND : sixND b175 = 1260000 := by decide +kernel

/-- The 175B Approach-3 FLOPs cell is exactly one tenth of its own `6ND` estimate. -/
theorem b175_ratio_is_one_tenth : ratio b175 = 1 / 10 := by decide +kernel

/-- Each Approach-3 token count forces a FLOPs floor ten times the printed 175B cell. -/
theorem b175_understates_6ND (d : Rat) (h : 12 ≤ d) :
    10 * b175.flops ≤ sixND ⟨175, 0, d⟩ := by
  have hf : b175.flops = 126000 := by decide +kernel
  rw [hf]
  simp only [sixND]
  grind

/-- The printed column falls while model size grows from 67B to 175B. -/
theorem flops_decreases_at_175b : b175.flops < b67.flops := by decide +kernel

/-- Every other Approach-3 row tracks its own `6ND` estimate within 5%. -/
theorem other_rows_within_five_percent :
    95 / 100 ≤ ratio m400 ∧ ratio m400 ≤ 105 / 100 ∧
    95 / 100 ≤ ratio b1 ∧ ratio b1 ≤ 105 / 100 ∧
    95 / 100 ≤ ratio b10 ∧ ratio b10 ≤ 105 / 100 ∧
    95 / 100 ≤ ratio b67 ∧ ratio b67 ≤ 105 / 100 ∧
    95 / 100 ≤ ratio b280 ∧ ratio b280 ≤ 105 / 100 ∧
    95 / 100 ≤ ratio b520 ∧ ratio b520 ≤ 105 / 100 ∧
    95 / 100 ≤ ratio t1 ∧ ratio t1 ≤ 105 / 100 ∧
    95 / 100 ≤ ratio t10 ∧ ratio t10 ≤ 105 / 100 := by decide +kernel

/-- Page 8 states 4.41e+24 FLOPs for a 175B model trained on 4.2 Trillion tokens. -/
def prose175 : Row := ⟨175, 441000, 42 / 10⟩

/-- The page-8 prose pair is exactly `6ND`, unlike the Table 3 pair. -/
theorem prose175_is_exact_sixND : sixND prose175 = prose175.flops := by decide +kernel

/-- Table 3's 175B pair (3.85e+24 with 3.7T) is 0.9% below its own `6ND`. -/
theorem table175_not_exact_sixND : sixND ⟨175, 0, 37 / 10⟩ = 388500 := by decide +kernel

/-- Prose tokens exceed Table 3 tokens by 13.5% at 175B and 15.3% at 280B. -/
theorem prose_table_token_gap :
    (42 / 10 : Rat) / (37 / 10) > 1135 / 1000 ∧
    (68 / 10 : Rat) / (59 / 10) > 1152 / 1000 := by decide +kernel

/-- Prose FLOPs exceed the Table 3 cell by 14.5% at 175B. -/
theorem prose_table_flops_gap : (441000 : Rat) / 385000 > 1145 / 1000 := by
  decide +kernel

#print axioms b175_printed_flops
#print axioms b175_sixND
#print axioms b175_ratio_is_one_tenth
#print axioms b175_understates_6ND
#print axioms flops_decreases_at_175b
#print axioms other_rows_within_five_percent
#print axioms prose175_is_exact_sixND
#print axioms table175_not_exact_sixND
#print axioms prose_table_token_gap
#print axioms prose_table_flops_gap

end ChinchillaTableA3
