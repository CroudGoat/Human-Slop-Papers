import Std

/- # EvalPlus Mbpp/164 Tautological Pass Condition
Verdict: BENCHMARK BUG (`exact_match || true` always evaluates to `true`). -/

namespace EvalPlusTautology

def buggyEval (exactMatch : Bool) : Bool := exactMatch || true
def fixedEval (exactMatch : Bool) : Bool := exactMatch

theorem buggy_always_passes (exactMatch : Bool) : buggyEval exactMatch = true := by
  simp [buggyEval]

def WrongSolutionRejected : Prop := buggyEval false = false

theorem wrong_solution_passes_mbpp164 : ¬ WrongSolutionRejected := by
  simp [WrongSolutionRejected, buggyEval]

theorem fixed_rejects_wrong : fixedEval false = false := rfl

#print axioms buggy_always_passes
#print axioms wrong_solution_passes_mbpp164
#print axioms fixed_rejects_wrong

end EvalPlusTautology
