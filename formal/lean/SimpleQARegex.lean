import Std

/- # SimpleQA Grader Substring Regex Grade Inversion
Verdict: BENCHMARK BUG (scanning for first char in {A,B,C} inside full words maps "CORRECT" to C=NOT_ATTEMPTED). -/

namespace SimpleQARegex

inductive Grade where | correct | incorrect | notAttempted | none
  deriving DecidableEq, Repr

/-- Buggy char-by-char search for first occurrence of 'A', 'B', or 'C'. -/
def buggyParseChars : List Char → Grade
  | [] => .none
  | 'A' :: _ => .correct
  | 'B' :: _ => .incorrect
  | 'C' :: _ => .notAttempted
  | _ :: rest => buggyParseChars rest

def buggyGrade (s : String) : Grade := buggyParseChars s.toList

/-- Corrected parser matches exact single-letter grade tokens only. -/
def fixedGrade (s : String) : Grade :=
  if s == "A" then .correct
  else if s == "B" then .incorrect
  else if s == "C" then .notAttempted
  else .none

theorem correct_word_inverted_to_not_attempted :
    buggyGrade "CORRECT" = .notAttempted := by
  rfl

def WordCorrectNeverInverted : Prop := buggyGrade "CORRECT" ≠ .notAttempted

theorem word_correct_is_inverted : ¬ WordCorrectNeverInverted := by
  intro h; exact h correct_word_inverted_to_not_attempted

theorem fixed_parses_single_letters :
    fixedGrade "A" = .correct ∧ fixedGrade "B" = .incorrect ∧ fixedGrade "C" = .notAttempted := by
  decide

#print axioms correct_word_inverted_to_not_attempted
#print axioms word_correct_is_inverted
#print axioms fixed_parses_single_letters

end SimpleQARegex
