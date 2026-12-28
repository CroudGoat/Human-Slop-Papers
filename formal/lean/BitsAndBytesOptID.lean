import Std

/- # bitsandbytes Triton 8-bit Optimizer ID Decay Swap
Verdict: IMPLEMENTATION MISMATCH (`OPTIMIZER_ID == 2` swaps Lion decoupled vs Adagrad coupled decay). -/

namespace BitsAndBytesOptID

inductive DecayMode where | decoupled | coupled
  deriving DecidableEq, Repr

/-- Optimizer IDs: Lion = 3, Adagrad = 2. -/
def lionId : Nat := 3
def adagradId : Nat := 2

/-- Buggy kernel checks `id == 2` for decoupled decay (giving decoupled to Adagrad, coupled to Lion). -/
def buggyDecayMode (optId : Nat) : DecayMode :=
  if optId == 2 then .decoupled else .coupled

/-- Reference CUDA behavior: Lion (3) is decoupled; Adagrad (2) is coupled. -/
def refDecayMode (optId : Nat) : DecayMode :=
  if optId == 3 then .decoupled else .coupled

def TritonMatchesCudaRef : Prop :=
  ∀ optId : Nat, (optId = lionId ∨ optId = adagradId) → buggyDecayMode optId = refDecayMode optId

theorem lion_and_adagrad_swapped : ¬ TritonMatchesCudaRef := by
  intro h
  have hl := h lionId (Or.inl rfl)
  simp [lionId, buggyDecayMode, refDecayMode] at hl

theorem ref_modes_correct :
    refDecayMode lionId = .decoupled ∧ refDecayMode adagradId = .coupled := by
  decide

#print axioms lion_and_adagrad_swapped
#print axioms ref_modes_correct

end BitsAndBytesOptID
