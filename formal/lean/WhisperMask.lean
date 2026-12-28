import Std

/- # Whisper SDPA Causal Mask Offset on Multi-Token Cache Append (whisper@86098128)
Verdict: IMPLEMENTATION MISMATCH (top-left causal mask ignores `offset = k_len - q_len`). -/

namespace WhisperMask

/-- Whether query `qi` (0..qLen-1) may attend to key `kj` (0..kLen-1). -/
def buggyCanAttend (qi kj : Nat) : Bool := kj ≤ qi
def fixedCanAttend (qLen kLen qi kj : Nat) : Bool := kj ≤ (kLen - qLen) + qi

def BuggyMatchesFixed : Prop :=
  ∀ qLen kLen qi kj : Nat, qLen ≤ kLen → qi < qLen → kj < kLen →
    buggyCanAttend qi kj = fixedCanAttend qLen kLen qi kj

theorem mask_misaligned_when_cached : ¬ BuggyMatchesFixed := by
  intro h
  have h1 := h 2 5 0 2 (by omega) (by omega) (by omega)
  simp [buggyCanAttend, fixedCanAttend] at h1

/-- Corrected theorem: when `qLen == kLen` (no cache prefix), both masks are identical. -/
theorem masks_agree_without_prefix (qLen qi kj : Nat) :
    buggyCanAttend qi kj = fixedCanAttend qLen qLen qi kj := by
  simp [buggyCanAttend, fixedCanAttend]

#print axioms mask_misaligned_when_cached
#print axioms masks_agree_without_prefix

end WhisperMask
