import Std

/- # SimpleQA Grader Substring Regex Grade Inversion (simple-evals@652c89d0)
Verdict: BENCHMARK BUG (scanning for first char in {A,B,C} inside full words maps "CORRECT" to C=NOT_ATTEMPTED). -/

namespace SimpleQARegex

inductive Grade where | correct | incorrect | notAttempted
  deriving DecidableEq, Repr

/-- `re.search(r"(A|B|C)", reply)`: the first such letter decides, and no match defaults to C. -/
def buggyParseChars : List Char → Grade
  | [] => .notAttempted
  | 'A' :: _ => .correct
  | 'B' :: _ => .incorrect
  | 'C' :: _ => .notAttempted
  | _ :: rest => buggyParseChars rest

def buggyGrade (s : String) : Grade := buggyParseChars s.toList

/-- Corrected parser: whole-token match on letters or words, with an optional "Grade: " prefix. -/
def fixedGrade (s : String) : Option Grade :=
  if s ∈ ["A", "CORRECT", "Grade: CORRECT"] then some .correct
  else if s ∈ ["B", "INCORRECT", "Grade: INCORRECT"] then some .incorrect
  else if s ∈ ["C", "NOT_ATTEMPTED", "Grade: NOT_ATTEMPTED"] then some .notAttempted
  else none

/-- The word replies of the recorded probe, paired with the grade each one states. -/
def wordReplies : List (String × Grade) :=
  [("CORRECT", .correct), ("INCORRECT", .incorrect), ("NOT_ATTEMPTED", .notAttempted),
   ("Grade: CORRECT", .correct), ("Grade: INCORRECT", .incorrect),
   ("Grade: NOT_ATTEMPTED", .notAttempted)]

def letterReplies : List (String × Grade) :=
  [("A", .correct), ("B", .incorrect), ("C", .notAttempted)]

/-- Observed grades: CORRECT and INCORRECT become NOT_ATTEMPTED; NOT_ATTEMPTED becomes CORRECT. -/
theorem observed_word_grades :
    wordReplies.map (fun r => buggyGrade r.1) =
      [.notAttempted, .notAttempted, .correct, .notAttempted, .notAttempted, .correct] := by
  decide

/-- All six word replies are misgraded. -/
theorem all_word_replies_inverted : ∀ r ∈ wordReplies, buggyGrade r.1 ≠ r.2 := by
  decide

def GraderReadsStatedGrade : Prop :=
  ∀ r ∈ wordReplies ++ letterReplies, buggyGrade r.1 = r.2

theorem grader_misreads_stated_grade : ¬ GraderReadsStatedGrade := by
  intro h
  exact absurd (h ("CORRECT", .correct) (by decide)) (by decide)

/-- Control: single-letter replies are graded as stated. -/
theorem letter_replies_ok : ∀ r ∈ letterReplies, buggyGrade r.1 = r.2 := by
  decide

/-- Corrected theorem: whole-token matching reads all nine recorded replies as stated. -/
theorem fixed_reads_stated_grade :
    ∀ r ∈ wordReplies ++ letterReplies, fixedGrade r.1 = some r.2 := by
  decide

#print axioms observed_word_grades
#print axioms all_word_replies_inverted
#print axioms grader_misreads_stated_grade
#print axioms letter_replies_ok
#print axioms fixed_reads_stated_grade

end SimpleQARegex
