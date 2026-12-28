import Std

/- # RMSNorm Fixed-Epsilon Scale Invariance (arXiv:1910.07467)
Verdict: FALSE claim for fixed eps > 0; TRUE for eps = 0. -/

namespace RMSNorm

def sqOut (x eps : Rat) : Rat := (x * x) / (x * x + eps)

/-- Exact identity: scaling input by c != 0 is equivalent to scaling eps by 1/c^2. -/
theorem scale_equiv_eps (x c eps : Rat) (hc : c ≠ 0) :
    sqOut (c * x) eps = sqOut x (eps / (c * c)) := by
  simp only [sqOut, Rat.div_def]
  have hcc : c * c ≠ 0 := fun h => by
    cases Rat.mul_eq_zero.mp h with
    | inl h1 => exact hc h1
    | inr h2 => exact hc h2
  have hnum : (c * x) * (c * x) = (c * c) * (x * x) := by grind
  rw [hnum]
  have hden : (c * c) * (x * x) + eps = (c * c) * (x * x + eps * (c * c)⁻¹) := by
    have hmul : (c * c) * (eps * (c * c)⁻¹) = eps := by
      have : (c * c) * (eps * (c * c)⁻¹) = eps * ((c * c) * (c * c)⁻¹) := by grind
      rw [this, Rat.mul_inv_cancel _ hcc, Rat.mul_one]
    rw [Rat.mul_add, hmul]
  rw [hden]
  have hinv_mul : ∀ (a b : Rat), (a * b)⁻¹ = b⁻¹ * a⁻¹ := by
    intro a b
    by_cases ha : a = 0
    · simp [ha]
    · by_cases hb : b = 0
      · simp [hb]
      · have hab : a * b ≠ 0 := fun h0 => by
          cases Rat.mul_eq_zero.mp h0 with | inl h1 => exact ha h1 | inr h2 => exact hb h2
        have h1 : (a * b) * (b⁻¹ * a⁻¹) = 1 := by
          have : (a * b) * (b⁻¹ * a⁻¹) = a * (b * b⁻¹) * a⁻¹ := by grind
          rw [this, Rat.mul_inv_cancel _ hb, Rat.mul_one, Rat.mul_inv_cancel _ ha]
        have h2 : (a * b)⁻¹ = (a * b)⁻¹ * ((a * b) * (b⁻¹ * a⁻¹)) := by rw [h1, Rat.mul_one]
        rw [h2, ← Rat.mul_assoc, Rat.inv_mul_cancel _ hab, Rat.one_mul]
  rw [hinv_mul]
  have heq : (c * c) * (x * x) * ((x * x + eps * (c * c)⁻¹)⁻¹ * (c * c)⁻¹) =
      (x * x) * (x * x + eps * (c * c)⁻¹)⁻¹ * ((c * c) * (c * c)⁻¹) := by grind
  rw [heq, Rat.mul_inv_cancel _ hcc, Rat.mul_one]

def ScaleInvariant (eps : Rat) : Prop :=
  ∀ x c : Rat, 0 < x → 0 < c → sqOut (c * x) eps = sqOut x eps

theorem fixed_eps_breaks_invariance : ¬ ScaleInvariant (1 / 1000000) := by
  intro h
  have h1 := h (1 / 1000) 2 (by grind) (by grind)
  simp only [sqOut] at h1
  grind

theorem zero_eps_is_invariant : ScaleInvariant 0 := by
  intro x c hx hc
  simp only [sqOut, Rat.add_zero, Rat.div_def]
  have hxx : x * x ≠ 0 := by
    intro hz
    cases Rat.mul_eq_zero.mp hz with
    | inl h1 => grind
    | inr h2 => grind
  have hcx : (c * x) * (c * x) ≠ 0 := by
    intro hz
    have h0 : c * x = 0 := by
      cases Rat.mul_eq_zero.mp hz with
      | inl h1 => exact h1
      | inr h2 => exact h2
    cases Rat.mul_eq_zero.mp h0 with
    | inl h1 => grind
    | inr h2 => grind
  rw [Rat.mul_inv_cancel _ hcx, Rat.mul_inv_cancel _ hxx]

#print axioms scale_equiv_eps
#print axioms fixed_eps_breaks_invariance
#print axioms zero_eps_is_invariant

end RMSNorm
