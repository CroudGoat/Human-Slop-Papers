import Std

/- # LongRoPE Eq. (2) & NTK Formula Counterexamples (arXiv:2402.13753v1 §3.1)
Verdict: COUNTEREXAMPLE PROVEN
  1. Printed Eq. (2) writes the rotary angle as `n / (lambda * beta)^i`, omitting the
     per-dimension frequency `beta^i` whenever `i != 1`. At `i = 0` (`(lambda*beta)^0 = 1`),
     the angle is `n` regardless of `lambda`, contradicting PI (`n / s`) by a factor of `s`.
  2. Sec. 3.1's NTK claim `lambda = s^i` grows exponentially to `8^63` at `d = 128, s = 8, i = 63`,
     whereas true NTK-aware base scaling `b' = b * s^(d/(d-2))` gives `s^(2i/(d-2)) = s = 8`,
     and LongRoPE's own search cap is `1.25 * s = 10`. -/

namespace LongRoPE

/-- Literal printed Eq. (2) angle `n / (lambda * beta)^i`. -/
def eq2Angle (lam beta : Rat) (i : Nat) (n : Rat) : Rat :=
  n / (lam * beta) ^ i

/-- True PI angle per paper text and Eq. (3): `n / (s * beta^i)`. -/
def piAngle (s beta : Rat) (i : Nat) (n : Rat) : Rat :=
  n / (s * beta ^ i)

/-- At `i = 0`, Eq. (2) gives `n` regardless of `lambda`, contradicting PI (`n / s`) for every `s > 1, n > 0`. -/
theorem eq2_contradicts_pi_at_i0 (s beta n : Rat) (hs : 1 < s) (hn : 0 < n) :
    eq2Angle s beta 0 n = n ∧ eq2Angle s beta 0 n ≠ piAngle s beta 0 n := by
  simp only [eq2Angle, piAngle, Rat.pow_zero, Rat.mul_one]
  have hdiv1 : n / 1 = n := by grind
  refine ⟨hdiv1, ?_⟩
  intro h
  rw [hdiv1, Rat.div_def] at h
  have hs0 : s ≠ 0 := by grind
  have h1 : n * s = n * s⁻¹ * s := by rw [← h]
  rw [Rat.mul_assoc, Rat.inv_mul_cancel _ hs0, Rat.mul_one] at h1
  have hlt : n * 1 < n * s := Rat.mul_lt_mul_of_pos_left hs hn
  grind

/-- Concrete LLaMA2-7B PI mismatch (`n = 4096, s = 8`): Eq. (2) gives `4096` vs PI's `512` at `i = 0`. -/
theorem eq2_llama2_i0_concrete (beta : Rat) :
    eq2Angle 8 beta 0 4096 = 4096 ∧ piAngle 8 beta 0 4096 = 512 := by
  simp only [eq2Angle, piAngle, Rat.pow_zero, Rat.mul_one]
  decide +kernel

/-- For `i >= 1`, Eq. (2) divides by `s^i` instead of `s`, differing from PI by factor `s^(i-1)`. -/
theorem eq2_off_by_s_power_at_i2 (s beta n : Rat) (hs : 1 < s) (hb : 0 < beta) (hn : 0 < n) :
    eq2Angle s beta 2 n = piAngle s beta 2 n / s ∧ eq2Angle s beta 2 n ≠ piAngle s beta 2 n := by
  simp only [eq2Angle, piAngle]
  have hs0 : s ≠ 0 := by grind
  have hb0 : beta ≠ 0 := by grind
  have hp1 : (s * beta) ^ 2 = s * (s * beta ^ 2) := by
    rw [Rat.pow_succ, Rat.pow_succ, Rat.pow_zero]
    rw [Rat.pow_succ, Rat.pow_succ, Rat.pow_zero]
    grind
  have heq : n / (s * beta) ^ 2 = (n / (s * beta ^ 2)) / s := by
    rw [hp1, Rat.div_def, Rat.div_def, Rat.div_def]
    have hinv : (s * (s * beta ^ 2))⁻¹ = (s * beta ^ 2)⁻¹ * s⁻¹ := by
      have hden : s * (s * beta ^ 2) ≠ 0 := by
        have hb2 : beta ^ 2 ≠ 0 := by
          rw [Rat.pow_succ, Rat.pow_succ, Rat.pow_zero]; grind
        grind
      have := Rat.mul_inv_cancel (s * (s * beta ^ 2)) hden
      have h2 : (s * (s * beta ^ 2)) * ((s * beta ^ 2)⁻¹ * s⁻¹) = 1 := by
        have hb2 : s * beta ^ 2 ≠ 0 := by
          rw [Rat.pow_succ, Rat.pow_succ, Rat.pow_zero]; grind
        rw [Rat.mul_assoc s (s * beta ^ 2) ((s * beta ^ 2)⁻¹ * s⁻¹),
            ← Rat.mul_assoc (s * beta ^ 2) (s * beta ^ 2)⁻¹ s⁻¹,
            Rat.mul_inv_cancel _ hb2, Rat.one_mul, Rat.mul_inv_cancel _ hs0]
      grind
    rw [hinv, Rat.mul_assoc]
  refine ⟨heq, ?_⟩
  intro h
  have hb2_pos : 0 < beta ^ 2 := by
    rw [Rat.pow_succ, Rat.pow_succ, Rat.pow_zero]
    exact Rat.mul_pos (Rat.mul_pos (by decide +kernel) hb) hb
  have hden_pos : 0 < s * beta ^ 2 := Rat.mul_pos (by grind) hb2_pos
  have hpi_pos : 0 < n / (s * beta ^ 2) := by
    rw [Rat.div_def]
    exact Rat.mul_pos hn (Rat.inv_pos.mpr hden_pos)
  rw [heq] at h
  have hlt : (n / (s * beta ^ 2)) / s < n / (s * beta ^ 2) := by
    rw [Rat.div_def]
    have hsi : 0 < s⁻¹ := Rat.inv_pos.mpr (by grind)
    have h1 : n / (s * beta ^ 2) < (n / (s * beta ^ 2)) * s := by
      have := Rat.mul_lt_mul_of_pos_left hs hpi_pos
      grind
    have h2 := Rat.mul_lt_mul_of_pos_right h1 hsi
    rw [Rat.mul_assoc, Rat.mul_inv_cancel _ hs0, Rat.mul_one] at h2
    exact h2
  grind

/-- Paper's claimed NTK rescale factor `lambda = s^i` vs true NTK-aware factor `s^(2i/(d-2))`. -/
def longropeNTK (s : Rat) (i : Nat) : Rat := s ^ i

/-- At `d = 128, s = 8, i = 63` (`2*63/(128-2) = 1`), true NTK-aware gives `s^1 = 8`,
while LongRoPE's `s^i` gives `8^63`, exceeding both `8` and the paper's search upper bound `1.25 * s = 10`. -/
theorem longrope_ntk_exceeds_true_and_search_cap :
    (8 : Rat) < longropeNTK 8 63 ∧ (10 : Rat) < longropeNTK 8 63 := by
  decide +kernel

/-- Corrected unified formulation (cf. paper's Eq. (3)): `n / (lambda_i * beta^i)` agrees with PI
for every dimension `i` when `lambda_i = s`. -/
def correctedAngle (lam beta : Rat) (i : Nat) (n : Rat) : Rat :=
  n / (lam * beta ^ i)

theorem corrected_angle_matches_pi (s beta : Rat) (i : Nat) (n : Rat) :
    correctedAngle s beta i n = piAngle s beta i n := rfl

/-- Under true NTK-aware scaling `lambda_i = s^(2i/(d-2))`, the boundary exponents `i = 0` and
`i = d/2 - 1` give `s^0 = 1` and `s^1 = s` (at `d = 128, s = 8`: `1` and `8 <= 10`). -/
theorem true_ntk_endpoint_bounds :
    (8 : Rat) ^ 0 = 1 ∧ (8 : Rat) ^ (2 * 63 / (128 - 2)) = 8 ∧ (8 : Rat) ≤ 10 := by
  decide +kernel

#print axioms eq2_contradicts_pi_at_i0
#print axioms eq2_llama2_i0_concrete
#print axioms eq2_off_by_s_power_at_i2
#print axioms longrope_ntk_exceeds_true_and_search_cap
#print axioms corrected_angle_matches_pi
#print axioms true_ntk_endpoint_bounds

end LongRoPE
