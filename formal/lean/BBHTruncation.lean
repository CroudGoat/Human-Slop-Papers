import Std

/- # BIG-Bench Hard bbh_cot_fewshot Trailing-Character Truncation
Verdict: BENCHMARK BUG (`(?=.)` drops final character when no trailing punctuation exists). -/

namespace BBHTruncation

/-- `(.*)(?=.)` on the text after "the answer is ": always gives up the last character. -/
def buggyExtract (text : List Char) : List Char := text.dropLast

/-- Characters that may follow an answer without being part of it. -/
def isTrailing (c : Char) : Bool := c == '.' || c == ' '

/-- Corrected extractor: strips trailing periods and spaces only. -/
def fixedExtract (text : List Char) : List Char := (text.reverse.dropWhile isTrailing).reverse

def ExtractorIgnoresFinalPeriod : Prop :=
  ∀ ans : List Char, ans ≠ [] → buggyExtract (ans ++ ['.']) = ans ∧ buggyExtract ans = ans

/-- Recorded outputs: "123." gives "123", "123" gives "12", and "123. " gives "123.". -/
theorem buggy_outputs :
    buggyExtract "123.".toList = "123".toList ∧
    buggyExtract "123".toList = "12".toList ∧
    buggyExtract "123. ".toList = "123.".toList := by
  decide

theorem answer_123_truncated_to_12 : ¬ ExtractorIgnoresFinalPeriod := by
  intro h
  exact absurd (h "123".toList (by decide)).2 (by decide)

/-- Every nonempty answer without trailing punctuation is truncated. -/
theorem buggy_never_preserves_bare_answer (ans : List Char) (h : ans ≠ []) :
    buggyExtract ans ≠ ans := by
  intro heq
  have hlen := congrArg List.length heq
  have hpos := List.length_pos_iff.mpr h
  simp only [buggyExtract, List.length_dropLast] at hlen
  omega

theorem fixed_outputs :
    fixedExtract "123.".toList = "123".toList ∧
    fixedExtract "123".toList = "123".toList ∧
    fixedExtract "123. ".toList = "123".toList := by
  decide

/-- Corrected theorem: an answer ending in a non-trailing character is recovered exactly,
whatever run of periods and spaces follows it. -/
theorem fixed_preserves_answer (init suffix : List Char) (last : Char)
    (hlast : isTrailing last = false) (hsuffix : ∀ c ∈ suffix, isTrailing c = true) :
    fixedExtract (init ++ [last] ++ suffix) = init ++ [last] := by
  have hdrop : ∀ (s rest : List Char), (∀ c ∈ s, isTrailing c = true) →
      (s ++ rest).dropWhile isTrailing = rest.dropWhile isTrailing := by
    intro s rest hs
    induction s with
    | nil => rfl
    | cons c s ih =>
      rw [List.cons_append, List.dropWhile_cons, ite_eq_left (hs c (by simp))]
      exact ih (fun d hd => hs d (by simp [hd]))
  simp only [fixedExtract, List.reverse_append]
  rw [hdrop _ _ (fun c hc => hsuffix c (List.mem_reverse.mp hc))]
  simp [hlast]

#print axioms buggy_outputs
#print axioms answer_123_truncated_to_12
#print axioms buggy_never_preserves_bare_answer
#print axioms fixed_outputs
#print axioms fixed_preserves_answer

end BBHTruncation
