import Std

/- # ORPO Right-Padding Mask Offset & Preference Reversal (arXiv:2403.07691)
Verdict: IMPLEMENTATION MISMATCH (off-by-one mask scores post-EOS PAD token). -/

namespace ORPO

/-- `attention_mask[:-1] - prompt_mask[1:]`: only the prompt mask is shifted to targets. -/
def buggyMask (totalMask promptMask : List Nat) : List Nat :=
  List.zipWith (· - ·) totalMask.dropLast promptMask.tail

/-- Corrected mask shifted to target positions (drop first total element). -/
def fixedMask (totalMask promptMask : List Nat) : List Nat :=
  List.zipWith (· - ·) totalMask.tail promptMask.tail

def BuggyMatchesFixed : Prop :=
  ∀ tm pm : List Nat, buggyMask tm pm = fixedMask tm pm

/-- For prompt, response, EOS, PAD the buggy mask also scores the PAD target. -/
theorem mask_witness :
    buggyMask [1, 1, 1, 0] [1, 0, 0, 0] = [1, 1, 1] ∧
    fixedMask [1, 1, 1, 0] [1, 0, 0, 0] = [1, 1, 0] := by
  decide

theorem mask_offset_includes_pad : ¬ BuggyMatchesFixed := by
  intro h
  exact absurd (h [1, 1, 1, 0] [1, 0, 0, 0]) (by decide)

def PreferenceOrderPreserved : Prop :=
  ∀ (pA pB padA padB : Rat),
    0 < pA → 0 < pB → 0 < padA → 0 < padB →
    pB < pA → pB * padB < pA * padA

theorem right_pad_reverses_preference : ¬ PreferenceOrderPreserved := by
  intro h
  have h1 := h (495/1000) (315/1000) (1/1000) (9/10)
    (by grind) (by grind) (by grind) (by grind) (by grind)
  grind

/-- Corrected theorem: without extra PAD factor (or with equal PAD prob > 0), order is preserved. -/
theorem equal_pad_preserves_preference (pA pB pad : Rat) (hpad : 0 < pad) (hgt : pB < pA) :
    pB * pad < pA * pad :=
  (Rat.mul_lt_mul_right hpad).mpr hgt

#print axioms mask_witness
#print axioms mask_offset_includes_pad
#print axioms right_pad_reverses_preference
#print axioms equal_pad_preserves_preference

end ORPO
