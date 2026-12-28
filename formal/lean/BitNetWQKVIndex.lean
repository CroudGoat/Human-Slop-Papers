import Std

/- # BitNet GPU wqkv Weight-Scale Equal-Third Indexing Bug
Verdict: IMPLEMENTATION MISMATCH (equal-third `row / 1280` mis-indexes 1920 of 3840 rows for (2560,640,640) layout). -/

namespace BitNetWQKVIndex

/-- Buggy kernel divides 3840 rows into 3 equal slices of 1280. -/
def buggyScaleIdx (row : Nat) : Nat := row / 1280

/-- Correct Q/K/V row boundaries: [0..2559] -> 0, [2560..3199] -> 1, [3200..3839] -> 2. -/
def correctScaleIdx (row : Nat) : Nat :=
  if row < 2560 then 0 else if row < 3200 then 1 else 2

def BuggyMatchesCorrect : Prop :=
  ∀ row : Nat, row < 3840 → buggyScaleIdx row = correctScaleIdx row

theorem row_1280_uses_wrong_scale : ¬ BuggyMatchesCorrect := by
  intro h
  have h1 := h 1280 (by omega)
  simp [buggyScaleIdx, correctScaleIdx] at h1

/-- Exact mismatch count: every row in [1280..3199] (1920 rows) mismatches; outside agrees. -/
theorem mismatch_iff_middle_band (row : Nat) (hrow : row < 3840) :
    buggyScaleIdx row ≠ correctScaleIdx row ↔ 1280 ≤ row ∧ row < 3200 := by
  simp only [buggyScaleIdx, correctScaleIdx]
  by_cases h0 : row < 1280
  · have hd : row / 1280 = 0 := by omega
    have h1 : row < 2560 := by omega
    simp only [hd, h1, ↓reduceIte]; omega
  · by_cases h1 : row < 2560
    · have hd : row / 1280 = 1 := by omega
      simp only [hd, h1, ↓reduceIte]; omega
    · by_cases h2 : row < 3200
      · have hd : row / 1280 = 2 := by omega
        simp [hd, h1, h2]; omega
      · have hd : row / 1280 = 2 := by omega
        simp [hd, h1, h2]

#print axioms row_1280_uses_wrong_scale
#print axioms mismatch_iff_middle_band

end BitNetWQKVIndex
