import Std

/- # Adam Convergence Proof Bug (Kingma & Ba 2015 / Reddi et al. 2018)
Verdict: FALSE claim (Gamma_t >= 0 fails under bounded gradients and EMA). -/

namespace AdamGamma

def AdamGammaClaim : Prop :=
  ∀ (β : Rat), (0 : Rat) < β → β < 1 →
    ∀ (g v : Nat → Rat),
      (∀ s, -(10 : Rat) ≤ g s ∧ g s ≤ 10) →
      v 0 = 0 →
      (∀ t, v (t + 1) = β * v t + (1 - β) * g (t + 1) * g (t + 1)) →
      ∀ s : Nat, ((s + 1 : Nat) : Rat) * v (s + 1) ≥ (s : Rat) * v s

def gg : Nat → Rat
  | 1 => 10
  | _ => 0

def vv : Nat → Rat
  | 0 => 0
  | 1 => 10
  | t + 2 => (9 / 10 : Rat) * vv (t + 1)

theorem gg_bound : ∀ s, -(10 : Rat) ≤ gg s ∧ gg s ≤ 10 := by
  intro s
  match s with
  | 0 => simp [gg]; grind
  | 1 => simp [gg]; grind
  | _ + 2 => simp [gg]; grind

theorem vv_rec : ∀ t, vv (t + 1) = (9 / 10 : Rat) * vv t + (1 - 9 / 10) * gg (t + 1) * gg (t + 1) := by
  intro t
  cases t with
  | zero => simp [vv, gg]; grind
  | succ t => simp [vv, gg]; grind

theorem adam_gamma_false : ¬ AdamGammaClaim := by
  intro h
  have hge := h (9 / 10) (by grind) (by grind) gg vv gg_bound rfl vv_rec 10
  have h10 : ((10 : Nat) : Rat) = 10 := rfl
  have h11 : ((10 + 1 : Nat) : Rat) = 11 := rfl
  rw [h10, h11] at hge
  have hlt : (11 : Rat) * vv 11 < (10 : Rat) * vv 10 := by simp only [vv]; grind
  grind

/-- Corrected theorem (AMSGrad condition): monotone non-negative v_t ensures (t+1)v_{t+1} >= t v_t. -/
theorem monotone_v_implies_gamma_nonneg (v : Nat → Rat) (t : Nat)
    (hnonneg : 0 ≤ v (t + 1)) (hmono : v t ≤ v (t + 1)) :
    (t : Rat) * v t ≤ ((t + 1 : Nat) : Rat) * v (t + 1) := by
  have ht : (0 : Rat) ≤ (t : Rat) := by exact_mod_cast Nat.zero_le t
  have h1 : (t : Rat) * v t ≤ (t : Rat) * v (t + 1) := Rat.mul_le_mul_of_nonneg_left hmono ht
  have hcast : ((t + 1 : Nat) : Rat) = (t : Rat) + 1 := by exact_mod_cast (rfl : t + 1 = t + 1)
  have h2 : (t : Rat) * v (t + 1) ≤ ((t + 1 : Nat) : Rat) * v (t + 1) := by
    rw [hcast]; grind
  grind

#print axioms gg_bound
#print axioms vv_rec
#print axioms adam_gamma_false
#print axioms monotone_v_implies_gamma_nonneg

end AdamGamma
