import Std

/- # LongBench Asymmetric Comment-Line Filtering (LongBench@2e00731f)
Verdict: BENCHMARK SCORER BUG (dropping `#`/`//`/backtick lines only on pred zeroes gold code). -/

namespace LongBenchScoring

/-- Whether a code line triggers LongBench's filter predicate. -/
def isCommentLike (line : String) : Bool :=
  line.startsWith "#" || line.startsWith "//" || line.contains '`'

def filterLines (lines : List String) : List String :=
  lines.filter (fun l => !isCommentLike l)

def buggyExactMatch (pred gold : List String) : Bool :=
  let fp := filterLines pred
  !fp.isEmpty && fp == gold

def fixedExactMatch (pred gold : List String) : Bool :=
  filterLines pred == filterLines gold

def GoldAlwaysScoresMatch : Prop :=
  ∀ gold : List String, !gold.isEmpty → buggyExactMatch gold gold = true

theorem gold_code_can_score_zero : ¬ GoldAlwaysScoresMatch := by
  intro h
  have h1 := h ["# comment"]
  simp [buggyExactMatch, filterLines, isCommentLike] at h1

theorem symmetric_filter_matches_gold (gold : List String) :
    fixedExactMatch gold gold = true := by
  simp [fixedExactMatch]

#print axioms gold_code_can_score_zero
#print axioms symmetric_filter_matches_gold

end LongBenchScoring
