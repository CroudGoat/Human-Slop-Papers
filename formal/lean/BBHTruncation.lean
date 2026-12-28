import Std

/- # BIG-Bench Hard bbh_cot_fewshot Trailing-Character Truncation
Verdict: BENCHMARK BUG (`(?=.)` drops final character when no trailing punctuation exists). -/

namespace BBHTruncation

/-- Buggy extractor drops the last character of the extracted answer list. -/
def buggyExtract (ans : List Char) : List Char := ans.dropLast

/-- Corrected extractor keeps the full extracted answer. -/
def fixedExtract (ans : List Char) : List Char := ans

def ExtractorPreservesAnswer : Prop :=
  ∀ ans : List Char, !ans.isEmpty → buggyExtract ans = ans

theorem answer_123_truncated_to_12 : ¬ ExtractorPreservesAnswer := by
  intro h
  have h1 := h ['1', '2', '3'] (by decide)
  simp [buggyExtract] at h1

theorem fixed_preserves_answer (ans : List Char) : fixedExtract ans = ans := rfl

#print axioms answer_123_truncated_to_12
#print axioms fixed_preserves_answer

end BBHTruncation
