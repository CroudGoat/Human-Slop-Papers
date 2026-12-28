import Std

/- # IFEval Language Detection Fail-Open Fallback (google-research@b58316bf)
Verdict: BENCHMARK SCORER BUG (`None` language detection returns `true` pass). -/

namespace IFEvalFallback

/-- Buggy checker passes when `detected` is `None`. -/
def langCheckBuggy (expected : String) (detected : Option String) : Bool :=
  match detected with
  | none => true
  | some d => d == expected

/-- Corrected fail-closed checker rejects undetectable output. -/
def langCheckFixed (expected : String) (detected : Option String) : Bool :=
  match detected with
  | none => false
  | some d => d == expected

def UndetectableNeverPasses : Prop :=
  ∀ expected : String, langCheckBuggy expected none = false

theorem undetectable_output_passes_buggy : ¬ UndetectableNeverPasses := by
  intro h
  have h1 := h "en"
  simp [langCheckBuggy] at h1

theorem undetectable_output_fails_fixed (expected : String) :
    langCheckFixed expected none = false := rfl

#print axioms undetectable_output_passes_buggy
#print axioms undetectable_output_fails_fixed

end IFEvalFallback
