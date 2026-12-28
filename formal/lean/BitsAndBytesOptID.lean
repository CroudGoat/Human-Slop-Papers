import Std

/- # bitsandbytes Triton 8-bit Optimizer ID Decay Swap
Verdict: IMPLEMENTATION MISMATCH (`OPTIMIZER_ID == 2` swaps Lion decoupled vs Adagrad coupled decay). -/

namespace BitsAndBytesOptID

inductive DecayMode where | decoupled | coupled
  deriving DecidableEq, Repr

/-- Optimizer IDs shared by `kernels_optim.py` and `kernels.cu`. -/
def adagradId : Nat := 2
def adamId : Nat := 3
def lionId : Nat := 4

/-- Triton branch: `id == 2`, commented `# LION`, selects decoupled decay. -/
def buggyDecayMode (optId : Nat) : DecayMode :=
  if optId == 2 then .decoupled else .coupled

/-- CUDA switch: only the `LION` case is decoupled.
This one-state kernel serves IDs 0, 1, 2 and 4; other IDs take the default arm here. -/
def refDecayMode : Nat → DecayMode
  | 4 => .decoupled
  | _ => .coupled

/-- Triton branch with the condition its comment describes. -/
def fixedDecayMode (optId : Nat) : DecayMode :=
  if optId == lionId then .decoupled else .coupled

def TritonMatchesCudaRef : Prop :=
  ∀ optId : Nat, (optId = lionId ∨ optId = adagradId) → buggyDecayMode optId = refDecayMode optId

/-- Lion loses decoupled decay and Adagrad wrongly gains it. -/
theorem lion_and_adagrad_both_mismatch :
    (buggyDecayMode lionId = .coupled ∧ refDecayMode lionId = .decoupled) ∧
    (buggyDecayMode adagradId = .decoupled ∧ refDecayMode adagradId = .coupled) := by
  decide

theorem lion_and_adagrad_swapped : ¬ TritonMatchesCudaRef := by
  intro h
  exact absurd (h lionId (Or.inl rfl)) (by decide)

/-- The two swapped IDs are the only disagreements. -/
theorem mismatch_iff_lion_or_adagrad (optId : Nat) :
    buggyDecayMode optId ≠ refDecayMode optId ↔ optId = lionId ∨ optId = adagradId := by
  simp only [buggyDecayMode, refDecayMode, lionId, adagradId, beq_iff_eq]
  split <;> split <;> simp_all

/-- Corrected theorem: branching on `lionId` agrees with CUDA for every ID. -/
theorem fixed_matches_ref (optId : Nat) : fixedDecayMode optId = refDecayMode optId := by
  simp only [fixedDecayMode, refDecayMode, lionId, beq_iff_eq]
  split <;> split <;> simp_all

#print axioms lion_and_adagrad_both_mismatch
#print axioms lion_and_adagrad_swapped
#print axioms mismatch_iff_lion_or_adagrad
#print axioms fixed_matches_ref

end BitsAndBytesOptID
