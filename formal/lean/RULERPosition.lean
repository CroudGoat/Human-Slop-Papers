import Std

/- # RULER Position-Only Shortcut Property (NVIDIA/RULER@db43f92f)
Verdict: BENCHMARK ARTIFACT (known shuffle permutation recovers target set without counting). -/

namespace RULERPosition

/-- Applying a permutation `perm` then its inverse recovers the exact original list. -/
def applyPerm (perm : List Nat) (items : List Nat) : List Nat :=
  perm.map (fun i => items.getD i 0)

theorem inverse_recovers_without_counting :
    applyPerm [2, 0, 1] (applyPerm [1, 2, 0] [10, 20, 30]) = [10, 20, 30] := by
  rfl

def WrongSeedRecoversOriginal : Prop :=
  ∀ items : List Nat, items.length = 3 →
    applyPerm [0, 2, 1] (applyPerm [1, 2, 0] items) = items

theorem wrong_seed_control_fails : ¬ WrongSeedRecoversOriginal := by
  intro h
  have h1 := h [10, 20, 30] rfl
  have : [20, 10, 30] = [10, 20, 30] := h1
  simp at this

#print axioms inverse_recovers_without_counting
#print axioms wrong_seed_control_fails

end RULERPosition
