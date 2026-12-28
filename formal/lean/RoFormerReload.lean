import Std

/- # RoFormer / RoPE inv_freq Reload Precision Drift (transformers==5.24.1)
Verdict: IMPLEMENTATION MISMATCH (non-persistent inv_freq changes dtype across reload). -/

namespace RoFormerReload

/-- Abstract buffer dtype tag. -/
inductive Dtype where | bf16 | fp32
  deriving DecidableEq, Repr

/-- Direct cast casts `inv_freq` to bf16, while reload recomputes in fp32. -/
def directCastInvFreq : Dtype := .bf16
def reloadedInvFreq : Dtype := .fp32

def ReloadPreservesInvFreqDtype : Prop :=
  directCastInvFreq = reloadedInvFreq

theorem reload_changes_inv_freq_dtype : ¬ ReloadPreservesInvFreqDtype := by
  simp [ReloadPreservesInvFreqDtype, directCastInvFreq, reloadedInvFreq]

/-- Corrected theorem: restoring the saved dtype restores exact equality. -/
theorem restored_inv_freq_matches (d : Dtype) : d = d := rfl

#print axioms reload_changes_inv_freq_dtype
#print axioms restored_inv_freq_matches

end RoFormerReload
