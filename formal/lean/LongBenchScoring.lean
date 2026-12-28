import Std

/- # LongBench Asymmetric Comment-Line Filtering (LongBench@2e00731f)
Verdict: BENCHMARK SCORER BUG (skipping prediction lines that contain `#`, `//` or a backtick
zeroes gold code). -/

namespace LongBenchScoring

/-- Whether a line contains `#`, a backtick, or `//` anywhere, trailing comments included. -/
def hasMarker : List Char → Bool
  | [] => false
  | [c] => c == '#' || c == '`'
  | c :: d :: rest => c == '#' || c == '`' || (c == '/' && d == '/') || hasMarker (d :: rest)

def isMarked (line : String) : Bool := hasMarker line.toList

def codeLines (lines : List String) : List String := lines.filter (fun l => !isMarked l)

/-- `code_sim_score` keeps the first unmarked prediction line, or "" when there is none. -/
def buggyPrediction (pred : List String) : String := (codeLines pred).head?.getD ""

/-- Exact-match reading of the scorer: the gold lines are compared without filtering. -/
def buggyExactMatch (pred gold : List String) : Bool := [buggyPrediction pred] == gold

/-- Corrected scorer: filter both sides, and compare raw lines when the gold has no code line. -/
def fixedExactMatch (pred gold : List String) : Bool :=
  if codeLines gold = [] then pred == gold else codeLines pred == codeLines gold

/-- Substring semantics: a marker counts at any position in the line. -/
theorem hasMarker_iff (l : List Char) :
    hasMarker l = true ↔ '#' ∈ l ∨ '`' ∈ l ∨ ∃ a b, l = a ++ '/' :: '/' :: b := by
  induction l with
  | nil => simp [hasMarker]
  | cons c rest ih =>
    cases rest with
    | nil =>
      simp only [hasMarker, Bool.or_eq_true, beq_iff_eq, List.mem_singleton]
      constructor
      · rintro (h | h)
        · exact Or.inl h.symm
        · exact Or.inr (Or.inl h.symm)
      · rintro (h | h | ⟨a, b, h⟩)
        · exact Or.inl h.symm
        · exact Or.inr h.symm
        · have := congrArg List.length h
          simp at this
          omega
    | cons d rest =>
      simp only [hasMarker, Bool.or_eq_true, Bool.and_eq_true, beq_iff_eq, ih]
      constructor
      · rintro (((h | h) | ⟨h1, h2⟩) | h | h | ⟨a, b, h⟩)
        · subst h; simp
        · subst h; simp
        · subst h1 h2; exact Or.inr (Or.inr ⟨[], rest, rfl⟩)
        · exact Or.inl (List.mem_cons_of_mem _ h)
        · exact Or.inr (Or.inl (List.mem_cons_of_mem _ h))
        · exact Or.inr (Or.inr ⟨c :: a, b, by rw [h]; rfl⟩)
      · rintro (h | h | ⟨a, b, h⟩)
        · rcases List.mem_cons.mp h with h | h
          · exact Or.inl (Or.inl (Or.inl h.symm))
          · exact Or.inr (Or.inl h)
        · rcases List.mem_cons.mp h with h | h
          · exact Or.inl (Or.inl (Or.inr h.symm))
          · exact Or.inr (Or.inr (Or.inl h))
        · cases a with
          | nil =>
            simp only [List.nil_append, List.cons.injEq] at h
            exact Or.inl (Or.inr ⟨h.1, h.2.1⟩)
          | cons x a =>
            simp only [List.cons_append, List.cons.injEq] at h
            exact Or.inr (Or.inr (Or.inr ⟨a, b, h.2⟩))

def GoldAlwaysScoresMatch : Prop :=
  ∀ gold : String, gold ≠ "" → buggyExactMatch [gold] [gold] = true

/-- A code line with a trailing comment is dropped from the prediction and then mismatches itself. -/
theorem gold_code_can_score_zero : ¬ GoldAlwaysScoresMatch := by
  intro h
  exact absurd (h "x = 1  # comment" (by decide)) (by decide)

/-- Control: a gold line without markers matches itself. -/
theorem unmarked_gold_scores_match (gold : String) (h : isMarked gold = false) :
    buggyExactMatch [gold] [gold] = true := by
  simp [buggyExactMatch, buggyPrediction, codeLines, h]

/-- Corrected theorem: every gold answer matches itself. -/
theorem symmetric_filter_matches_gold (gold : List String) :
    fixedExactMatch gold gold = true := by
  simp [fixedExactMatch]

/-- Corrected theorem: a gold answer with no code line is matched only by itself, so distinct
comment-only answers do not score as equal. -/
theorem comment_only_gold_needs_equality (pred gold : List String) (h : codeLines gold = []) :
    fixedExactMatch pred gold = true ↔ pred = gold := by
  simp [fixedExactMatch, h]

#print axioms hasMarker_iff
#print axioms gold_code_can_score_zero
#print axioms unmarked_gold_scores_match
#print axioms symmetric_filter_matches_gold
#print axioms comment_only_gold_needs_equality

end LongBenchScoring
