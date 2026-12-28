import Std

/- # Cross Entropy Common-Shift Invariance vs BF16 Rounding
Verdict: MATHEMATICAL INVARIANCE holds exactly; BF16 rounding breaks it and flips a gradient sign.
Probe logits are `(6 + (2 - s) t, (1 - s) t)`, differentiated at `t = 0`, with target class 0. -/

namespace CrossEntropyShift

/-- Logit differences are invariant under any common shift, for any number of classes. -/
theorem logit_diff_shift_invariant (z : Nat → Rat) (s : Rat) (i j : Nat) :
    (z i + s) - (z j + s) = z i - z j := by grind

/-- Two-class softmax of class 0, written with an arbitrary function `e` in place of exp. -/
def softmax0 (e : Rat → Rat) (z0 z1 : Rat) : Rat := 1 / (1 + e (z1 - z0))

/-- Softmax depends on logits only through their difference, so shifts leave it unchanged. -/
theorem softmax_shift_invariant (e : Rat → Rat) (z0 z1 s : Rat) :
    softmax0 e (z0 + s) (z1 + s) = softmax0 e z0 z1 := by
  have h : (z1 + s) - (z0 + s) = z1 - z0 := by grind
  simp only [softmax0, h]

/-- BF16 rounding (8 significant bits) on `[1, 16)`; ties, unused below, go up. -/
def bf16 (x : Rat) : Rat :=
  let step : Rat := if x < 2 then 1/128 else if x < 4 then 1/64 else if x < 8 then 1/32 else 1/16
  step * ((x / step + 1/2).floor : Rat)

def RoundingKeepsShiftInvariance : Prop :=
  ∀ z1 z2 s : Rat, bf16 (z1 + s) - bf16 (z2 + s) = bf16 z1 - bf16 z2

/-- Logits 1 + 1/128 and 1 are distinct in BF16 but collapse to one value after a shift by 3. -/
theorem rounding_breaks_shift_invariance :
    ∃ z1 z2 s : Rat, bf16 (z1 + s) - bf16 (z2 + s) ≠ bf16 z1 - bf16 z2 :=
  ⟨1 + 1/128, 1, 3, by decide +kernel⟩

theorem not_rounding_keeps_shift_invariance : ¬ RoundingKeepsShiftInvariance := by
  intro h
  have ⟨z1, z2, s, hne⟩ := rounding_breaks_shift_invariance
  exact hne (h z1 z2 s)

/-- Derivative of the probe loss at `t = 0` from class probabilities `p0`, `p1` and shift `s`. -/
def probeGrad (s p0 p1 : Rat) : Rat := (2 - s) * (p0 - 1) + (1 - s) * p1

/-- Corrected theorem: normalized probabilities give the same negative gradient at every shift. -/
theorem exact_grad_shift_invariant (s p0 p1 : Rat) (hsum : p0 + p1 = 1) (hp1 : 0 < p1) :
    probeGrad s p0 p1 = -p1 ∧ probeGrad s p0 p1 < 0 := by
  have hp0 : p0 = 1 - p1 := by grind
  subst hp0
  simp only [probeGrad]
  constructor <;> grind

/-- `log(exp 6 + 1) = 6 + d` with `0 < d < 1/64` rounds to 6, so the computed `log p0` is 0. -/
theorem bf16_logsumexp_rounds_to_six (d : Rat) (h0 : 0 < d) (h1 : d < 1/64) : bf16 (6 + d) = 6 := by
  have hfloor : ((6 + d) / (1/32) + 1/2).floor = 192 := by
    have hlo : (192 : Int) ≤ ((6 + d) / (1/32) + 1/2).floor := by
      rw [Rat.le_floor_iff]; grind
    have hhi : ((6 + d) / (1/32) + 1/2).floor < (193 : Int) := by
      rw [Rat.floor_lt_iff]; grind
    omega
  have c1 : ¬ (6 + d < 2) := by grind
  have c2 : ¬ (6 + d < 4) := by grind
  have c3 : 6 + d < 8 := by grind
  simp only [bf16, c1, c2, c3, ite_true, ite_false, hfloor]
  decide +kernel

/-- With `p0` rounded to 1 and any surviving `p1 > 0`, shifts 0, 1, 2 give +, 0, -. -/
theorem rounded_grad_sign_flips (p1 : Rat) (hp1 : 0 < p1) :
    0 < probeGrad 0 1 p1 ∧ probeGrad 1 1 p1 = 0 ∧ probeGrad 2 1 p1 < 0 := by
  simp only [probeGrad]; grind

#print axioms logit_diff_shift_invariant
#print axioms softmax_shift_invariant
#print axioms rounding_breaks_shift_invariance
#print axioms not_rounding_keeps_shift_invariance
#print axioms exact_grad_shift_invariant
#print axioms bf16_logsumexp_rounds_to_six
#print axioms rounded_grad_sign_flips

end CrossEntropyShift
