import Std

/- # Transformers Beam Search pad_token_id=0 Falsy Bug
Verdict: IMPLEMENTATION MISMATCH (`if pad_token_id:` treats `some 0` as falsy and falls back to EOS). -/

namespace BeamPadFalsy

/-- Buggy truthiness check falls back to `eosId` when `padId` is `none` OR `some 0`. -/
def buggyFillValue (padId : Option Nat) (eosId : Nat) : Nat :=
  match padId with
  | some p => if p != 0 then p else eosId
  | none => eosId

/-- Corrected check falls back to `eosId` only when `padId` is `none`. -/
def fixedFillValue (padId : Option Nat) (eosId : Nat) : Nat :=
  padId.getD eosId

def BuggyRespectsSomePad : Prop :=
  ∀ (p eosId : Nat), buggyFillValue (some p) eosId = p

theorem pad_zero_falls_back_to_eos : ¬ BuggyRespectsSomePad := by
  intro h
  have h0 := h 0 2
  simp [buggyFillValue] at h0

theorem fixed_respects_all_some_pad (p eosId : Nat) :
    fixedFillValue (some p) eosId = p := rfl

#print axioms pad_zero_falls_back_to_eos
#print axioms fixed_respects_all_some_pad

end BeamPadFalsy
