import Std

/- # EvalPlus Mbpp/164 and Mbpp/295 Special-Oracle False Passes (evalplus@26d6d00b)
Verdict: BENCHMARK BUG (`exact_match or True` accepts everything; `exact_match or out == 0`
accepts a constant-0 solution). -/

namespace EvalPlusTautology

/-- A solution passes when the oracle accepts its output on every (input, expected) test. -/
def passes {α β : Type} (oracle : β → β → Bool) (sol : α → β) (tests : List (α × β)) : Bool :=
  tests.all (fun t => oracle (sol t.1) t.2)

/-- Mbpp/164 (`are_equivalent`): `exact_match = exact_match or True`. -/
def oracle164 (out expected : Bool) : Bool := (out == expected) || true

/-- Mbpp/295 (`sum_div`): `exact_match = exact_match or out == 0`. -/
def oracle295 (out expected : Int) : Bool := (out == expected) || (out == 0)

/-- Corrected oracle: exact match only. -/
def fixedOracle {β : Type} [BEq β] (out expected : β) : Bool := out == expected

/-- An oracle is sound when a solution that is wrong on some test does not pass. -/
def RejectsWrongSolutions {β : Type} (oracle : β → β → Bool) : Prop :=
  ∀ (sol : Int → β) (tests : List (Int × β)),
    (∃ t ∈ tests, sol t.1 ≠ t.2) → passes oracle sol tests = false

theorem mbpp164_always_passes {α : Type} (sol : α → Bool) (tests : List (α × Bool)) :
    passes oracle164 sol tests = true := by
  simp [passes, oracle164]

theorem mbpp164_accepts_wrong : ¬ RejectsWrongSolutions oracle164 := by
  intro h
  exact absurd (h (fun _ => false) [(0, true)] (by simp)) (by decide)

theorem mbpp295_constant_zero_passes {α : Type} (tests : List (α × Int)) :
    passes oracle295 (fun _ => 0) tests = true := by
  simp [passes, oracle295]

/-- The proper divisors of 8 sum to 7, yet returning 0 passes. -/
theorem mbpp295_accepts_wrong : ¬ RejectsWrongSolutions oracle295 := by
  intro h
  exact absurd (h (fun _ => 0) [(8, 7)] (by simp)) (by decide)

/-- Control: Mbpp/295 still rejects a wrong nonzero output, so its hole is specific to 0. -/
theorem mbpp295_rejects_wrong_nonzero (out expected : Int) (h0 : out ≠ 0) (hne : out ≠ expected) :
    oracle295 out expected = false := by
  simp [oracle295, h0, hne]

/-- Corrected theorem: exact match passes a solution iff it is right on every test. -/
theorem fixed_passes_iff_all_correct {α β : Type} [BEq β] [LawfulBEq β]
    (sol : α → β) (tests : List (α × β)) :
    passes fixedOracle sol tests = true ↔ ∀ t ∈ tests, sol t.1 = t.2 := by
  simp [passes, fixedOracle]

theorem fixed_rejects_wrong {β : Type} [BEq β] [LawfulBEq β] :
    RejectsWrongSolutions (fixedOracle (β := β)) := by
  intro sol tests ⟨t, ht, hne⟩
  rw [Bool.eq_false_iff]
  intro hp
  exact hne ((fixed_passes_iff_all_correct sol tests).mp hp t ht)

#print axioms mbpp164_always_passes
#print axioms mbpp164_accepts_wrong
#print axioms mbpp295_constant_zero_passes
#print axioms mbpp295_accepts_wrong
#print axioms mbpp295_rejects_wrong_nonzero
#print axioms fixed_passes_iff_all_correct
#print axioms fixed_rejects_wrong

end EvalPlusTautology
