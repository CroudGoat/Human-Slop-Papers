import Std

/- # T5 Fully Masked Attention Row Value Dependence (t5-small@df1b051c)
Verdict: IMPLEMENTATION MISMATCH (finite-min mask leaves masked values active in softmax). -/

namespace T5AllMasked

def sumTo : Nat → (Nat → Rat) → Rat
  | 0, _ => 0
  | n + 1, f => sumTo n f + f n

/-- Softmax weight of key `i` over `n` keys, with `e` standing for exp. -/
def attnWeight (e : Rat → Rat) (n : Nat) (logit : Nat → Rat) (i : Nat) : Rat :=
  e (logit i) / sumTo n (fun j => e (logit j))

def attend (n : Nat) (w v : Nat → Rat) : Rat := sumTo n (fun i => w i * v i)

/-- Weights with masked keys zeroed before normalization.
A fully masked row divides by zero, which `Rat` evaluates to weight 0, not NaN. -/
def zeroMaskedWeight (e : Rat → Rat) (n : Nat) (logit : Nat → Rat) (masked : Nat → Bool)
    (i : Nat) : Rat :=
  (if masked i then 0 else e (logit i)) /
    sumTo n (fun j => if masked j then 0 else e (logit j))

theorem sumTo_const (n : Nat) (c : Rat) : sumTo n (fun _ => c) = (n : Rat) * c := by
  induction n with
  | zero => simp [sumTo]
  | succ n ih =>
    have hcast : ((n + 1 : Nat) : Rat) = (n : Rat) + 1 := by exact_mod_cast rfl
    rw [sumTo, ih, hcast]; grind

theorem sumTo_congr (n : Nat) (f g : Nat → Rat) (h : ∀ i, i < n → f i = g i) :
    sumTo n f = sumTo n g := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [sumTo, ih (fun i hi => h i (by omega)), h n (by omega)]

/-- When every logit equals the finite floor, softmax gives each masked key weight `1/n`. -/
theorem finite_floor_weights_uniform (e : Rat → Rat) (he : ∀ x, 0 < e x) (floor : Rat)
    (n i : Nat) (hn : 0 < n) : attnWeight e n (fun _ => floor) i = 1 / (n : Rat) := by
  have hn' : (n : Rat) ≠ 0 := by
    intro h; have : n = 0 := by exact_mod_cast h
    omega
  have hf := he floor
  simp only [attnWeight, sumTo_const]
  grind

def FiniteFloorIgnoresMaskedValues : Prop :=
  ∀ (e : Rat → Rat), (∀ x, 0 < e x) → ∀ (floor : Rat) (n : Nat) (v v' : Nat → Rat),
    attend n (attnWeight e n (fun _ => floor)) v = attend n (attnWeight e n (fun _ => floor)) v'

theorem finite_min_leaks_masked_values : ¬ FiniteFloorIgnoresMaskedValues := by
  intro h
  have h1 := h (fun _ => 1) (fun _ => by decide +kernel) 0 3
    (fun i => [1, 2, 3].getD i 0) (fun i => [1, 9, 12].getD i 0)
  exact absurd h1 (by decide +kernel)

theorem masked_key_has_zero_weight (e : Rat → Rat) (n : Nat) (logit : Nat → Rat)
    (masked : Nat → Bool) (i : Nat) (hi : masked i = true) :
    zeroMaskedWeight e n logit masked i = 0 := by
  simp [zeroMaskedWeight, hi, Rat.div_def]

/-- Corrected theorem: with zero-weight masking, values that differ only at masked keys
give the same output for any row, fully masked rows included. -/
theorem zero_weight_mask_ignores_masked_values (e : Rat → Rat) (n : Nat) (logit : Nat → Rat)
    (masked : Nat → Bool) (v1 v2 : Nat → Rat) (h : ∀ i, masked i = false → v1 i = v2 i) :
    attend n (zeroMaskedWeight e n logit masked) v1 =
    attend n (zeroMaskedWeight e n logit masked) v2 := by
  apply sumTo_congr
  intro i _
  cases hm : masked i with
  | true => rw [masked_key_has_zero_weight e n logit masked i hm]; simp
  | false => rw [h i hm]

#print axioms sumTo_const
#print axioms sumTo_congr
#print axioms finite_floor_weights_uniform
#print axioms finite_min_leaks_masked_values
#print axioms masked_key_has_zero_weight
#print axioms zero_weight_mask_ignores_masked_values

end T5AllMasked
