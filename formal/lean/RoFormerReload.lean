import Std

/- # RoFormer / RoPE inv_freq Reload Precision Drift (transformers==5.24.1)
Verdict: IMPLEMENTATION MISMATCH (non-persistent inv_freq changes precision across reload).
Head dimension 128 gives `inv_freq i = 10000^(-2i/128)`. The model covers `i = 16j` for `j < 4`,
where the value is the exact rational `10^(-j)`. -/

namespace RoFormerReload

/-- Exact `inv_freq` at component `16j`. -/
def exactInvFreq (j : Nat) : Rat := 1 / 10 ^ j

/-- Largest power of two not above `exactInvFreq j`, for `j < 4`. -/
def binade : Nat → Rat
  | 0 => 1
  | 1 => 1 / 2 ^ 4
  | 2 => 1 / 2 ^ 7
  | _ => 1 / 2 ^ 10

/-- Rounds to the nearest multiple of `step`; no modeled component lands on a tie. -/
def roundTo (step x : Rat) : Rat := step * ((x / step + 1/2).floor : Rat)

/-- FP32 keeps 23 fraction bits and BF16 keeps 7. -/
def fp32InvFreq (j : Nat) : Rat := roundTo (binade j / 2 ^ 23) (exactInvFreq j)
def castBf16 (f : Nat → Rat) (j : Nat) : Rat := roundTo (binade j / 2 ^ 7) (f j)

theorem binade_correct :
    ∀ j < 4, binade j ≤ exactInvFreq j ∧ exactInvFreq j < 2 * binade j := by
  decide +kernel

/-- Weights and the `inv_freq` buffer of a rotary model. -/
structure Model where
  weights : Nat → Rat
  invFreq : Nat → Rat

/-- `model.bfloat16()` on a freshly built model; `inv_freq` is cast as well. -/
def directCast (weights : Nat → Rat) : Model := ⟨weights, castBf16 fp32InvFreq⟩

/-- Save/load: a non-persistent buffer is absent from the checkpoint and is rebuilt in FP32. -/
def reload (persistent : Bool) (m : Model) : Model :=
  ⟨m.weights, if persistent then m.invFreq else fp32InvFreq⟩

/-- Cast that leaves the rotary buffer in FP32. -/
def castKeepingInvFreq (weights : Nat → Rat) : Model := ⟨weights, fp32InvFreq⟩

/-- Rotary angle for token position `pos` at component `16j`. -/
def angle (m : Model) (pos j : Nat) : Rat := (pos : Rat) * m.invFreq j

/-- Stored values of `1/10`: `205/2^11` in BF16 and `13421773/2^27` in FP32. -/
theorem stored_tenth :
    castBf16 fp32InvFreq 1 = 205 / 2048 ∧ fp32InvFreq 1 = 13421773 / 134217728 := by
  decide +kernel

/-- Component 0 equals 1 in both formats; the other modeled components differ. -/
theorem components_differ :
    castBf16 fp32InvFreq 0 = fp32InvFreq 0 ∧
    ∀ j < 4, 0 < j → castBf16 fp32InvFreq j ≠ fp32InvFreq j := by
  decide +kernel

def ReloadPreservesInvFreq : Prop :=
  ∀ w : Nat → Rat, (reload false (directCast w)).invFreq = (directCast w).invFreq

theorem reload_changes_inv_freq : ¬ ReloadPreservesInvFreq := by
  intro h
  have h1 := congrFun (h (fun _ => 0)) 1
  exact components_differ.2 1 (by decide) (by decide) h1.symm

/-- The angle drifts at every nonzero position for each differing component. -/
theorem angle_drifts (w : Nat → Rat) (pos j : Nat) (hpos : 0 < pos) (hj : j < 4) (hj0 : 0 < j) :
    angle (reload false (directCast w)) pos j ≠ angle (directCast w) pos j := by
  have hne := components_differ.2 j hj hj0
  have hp : (pos : Rat) ≠ 0 := by
    intro h; have : pos = 0 := by exact_mod_cast h
    omega
  simp only [angle, reload, directCast]
  grind

/-- Corrected theorem: a persisted buffer, or one kept in FP32, gives identical angles
at every position and component. -/
theorem preserved_inv_freq_has_no_drift (w : Nat → Rat) (pos j : Nat) :
    angle (reload true (directCast w)) pos j = angle (directCast w) pos j ∧
    angle (reload false (castKeepingInvFreq w)) pos j = angle (castKeepingInvFreq w) pos j := by
  simp [angle, reload, castKeepingInvFreq]

#print axioms binade_correct
#print axioms stored_tenth
#print axioms components_differ
#print axioms reload_changes_inv_freq
#print axioms angle_drifts
#print axioms preserved_inv_freq_has_no_drift

end RoFormerReload
