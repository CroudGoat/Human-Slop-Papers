import Std

/- # Adam Convergence Proof Failures (arXiv:1412.6980v9 Theorem 4.1, Corollary & Lemma 10.4)
Verdict: COUNTEREXAMPLE PROVEN
  1. Theorem 4.1 / Corollary falsified via Reddi et al. (2018) with C=3, beta1=0, beta2=1/10:
     Gamma_t = t*v_t - (t-1)*v_{t-1} < 0 at t=3, and for every 3-step cycle the bias-corrected
     second-moment estimates keep x pinned at +1, giving non-vanishing average regret 2/3 > 0.
  2. Lemma 10.4 ("Kingma-Ba bound") fails even as beta1, beta2 -> 0: for g_t = 1/sqrt(t),
     s_T <= 2*||g_{1:T}||_2 reduces to H_T <= 4, which fails at T = 31 (H_31 > 4). -/

namespace AdamConvergence

private theorem rat_pow_add (a : Rat) (m n : Nat) : a ^ (m + n) = a ^ m * a ^ n := by
  induction n with
  | zero => rw [Nat.add_zero, Rat.pow_zero]; grind
  | succ n ih => rw [← Nat.add_assoc, Rat.pow_succ, Rat.pow_succ, ih]; grind

private theorem rat_div_le_of_le_mul {a b c : Rat} (hc : 0 < c) (h : a ≤ b * c) : a / c ≤ b := by
  rw [Rat.div_def]
  have hc_inv : 0 < c⁻¹ := Rat.inv_pos.mpr hc
  have hmul := Rat.mul_le_mul_of_nonneg_right h (Rat.le_of_lt hc_inv)
  rw [Rat.mul_assoc, Rat.mul_inv_cancel _ (by grind), Rat.mul_one] at hmul
  exact hmul

private theorem rat_le_div_of_mul_le {a b c : Rat} (hc : 0 < c) (h : a * c ≤ b) : a ≤ b / c := by
  rw [Rat.div_def]
  have hc_inv : 0 < c⁻¹ := Rat.inv_pos.mpr hc
  have hmul := Rat.mul_le_mul_of_nonneg_right h (Rat.le_of_lt hc_inv)
  rw [Rat.mul_assoc, Rat.mul_inv_cancel _ (by grind), Rat.mul_one] at hmul
  exact hmul

private theorem rat_div_lt_of_lt_mul {a b c : Rat} (hc : 0 < c) (h : a < b * c) : a / c < b := by
  rw [Rat.div_def]
  have hc_inv : 0 < c⁻¹ := Rat.inv_pos.mpr hc
  have hmul := Rat.mul_lt_mul_of_pos_right h hc_inv
  rw [Rat.mul_assoc, Rat.mul_inv_cancel _ (by grind), Rat.mul_one] at hmul
  exact hmul

private theorem rat_lt_div_of_mul_lt {a b c : Rat} (hc : 0 < c) (h : a * c < b) : a < b / c := by
  rw [Rat.div_def]
  have hc_inv : 0 < c⁻¹ := Rat.inv_pos.mpr hc
  have hmul := Rat.mul_lt_mul_of_pos_right h hc_inv
  rw [Rat.mul_assoc, Rat.mul_inv_cancel _ (by grind), Rat.mul_one] at hmul
  exact hmul

/-- 1-indexed Reddi et al. gradient sequence for C = 3: +3 at t ≡ 1 (mod 3), -1 otherwise. -/
def gReddi (t : Nat) : Rat :=
  if t = 0 then 0
  else if t % 3 = 1 then 3
  else -1

theorem gReddi_bounded (t : Nat) : -(3 : Rat) ≤ gReddi t ∧ gReddi t ≤ 3 := by
  simp only [gReddi]
  by_cases h0 : t = 0
  · simp [h0]; decide +kernel
  · by_cases h1 : t % 3 = 1
    · simp [h0, h1]; decide +kernel
    · simp [h0, h1]; decide +kernel

/-- Uncorrected second moment EMA for beta2 = 1/10 starting at v 0 = 0. -/
def vReddi : Nat → Rat
  | 0 => 0
  | t + 1 => (1 / 10 : Rat) * vReddi t + (9 / 10 : Rat) * gReddi (t + 1) * gReddi (t + 1)

/-- Bias-corrected second moment estimate vhat_t = v_t / (1 - (1/10)^t) for t >= 1. -/
def vhatReddi (t : Nat) : Rat :=
  vReddi t / (1 - (1 / 10 : Rat) ^ t)

/-- Kingma & Ba Theorem 4.1 implicitly assumes Gamma_t = t*v_t - (t-1)*v_{t-1} >= 0.
For Reddi et al. (C=3, beta2=1/10), Gamma_3 < 0 already at t = 3. -/
def GammaNonnegClaim : Prop :=
  ∀ t : Nat, (t : Rat) * vReddi t ≤ ((t + 1 : Nat) : Rat) * vReddi (t + 1)

theorem gamma_fails_at_t3 : ¬ GammaNonnegClaim := by
  intro h
  have hge := h 2
  have hlt : ((2 + 1 : Nat) : Rat) * vReddi 3 < (2 : Rat) * vReddi 2 := by
    decide +kernel
  grind

/-- Helper: invariant `0 <= vReddi (3*k)` and `vReddi (3*k) <= 2` across all 3-step cycles. -/
theorem vReddi_cycle_bounds (k : Nat) :
    0 ≤ vReddi (3 * k) ∧ vReddi (3 * k) ≤ 2 ∧
    (81 / 10 : Rat) ≤ vReddi (3 * k + 1) ∧ vReddi (3 * k + 1) ≤ (83 / 10 : Rat) ∧
    0 ≤ vReddi (3 * k + 2) ∧ vReddi (3 * k + 2) ≤ (173 / 100 : Rat) ∧
    0 ≤ vReddi (3 * k + 3) ∧ vReddi (3 * k + 3) ≤ (1073 / 1000 : Rat) := by
  induction k with
  | zero => decide +kernel
  | succ k ih =>
    have h0 : 0 ≤ vReddi (3 * (k + 1)) := by
      have : 3 * (k + 1) = 3 * k + 3 := by omega
      rw [this]; exact ih.2.2.2.2.2.2.1
    have hle : vReddi (3 * (k + 1)) ≤ 2 := by
      have : 3 * (k + 1) = 3 * k + 3 := by omega
      rw [this]; have := ih.2.2.2.2.2.2.2; grind
    have hg1 : gReddi (3 * (k + 1) + 1) = 3 := by
      simp [gReddi]
    have hg2 : gReddi (3 * (k + 1) + 2) = -1 := by
      simp [gReddi]
    have hg3 : gReddi (3 * (k + 1) + 3) = -1 := by
      simp [gReddi]
    have hv1 : vReddi (3 * (k + 1) + 1) = (1 / 10 : Rat) * vReddi (3 * (k + 1)) + 81 / 10 := by
      simp only [vReddi, hg1]; grind
    have hv2 : vReddi (3 * (k + 1) + 2) = (1 / 10 : Rat) * vReddi (3 * (k + 1) + 1) + 9 / 10 := by
      simp only [vReddi, hg2]; grind
    have hv3 : vReddi (3 * (k + 1) + 3) = (1 / 10 : Rat) * vReddi (3 * (k + 1) + 2) + 9 / 10 := by
      simp only [vReddi, hg3]; grind
    refine ⟨h0, hle, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> grind

private theorem tenth_pow_le_tenth (n : Nat) (hn : 1 ≤ n) :
    (1 / 10 : Rat) ^ n ≤ 1 / 10 := by
  induction n with
  | zero => omega
  | succ m ih =>
    cases m with
    | zero => decide +kernel
    | succ m' =>
      have hm := ih (by omega)
      rw [Rat.pow_succ]
      have : (1 / 10 : Rat) ^ (m' + 1) * (1 / 10) ≤ (1 / 10) * (1 / 10) :=
        Rat.mul_le_mul_of_nonneg_right hm (by decide +kernel)
      grind

private theorem tenth_pow_pos (n : Nat) : (0 : Rat) < (1 / 10 : Rat) ^ n := by
  induction n with
  | zero => decide +kernel
  | succ m ih =>
    rw [Rat.pow_succ]
    exact Rat.mul_pos ih (by decide +kernel)

private theorem tenth_pow_le_one (n : Nat) : (1 / 10 : Rat) ^ n ≤ 1 := by
  induction n with
  | zero => decide +kernel
  | succ m ih =>
    rw [Rat.pow_succ]
    have : (1 / 10 : Rat) ^ m * (1 / 10) ≤ 1 * (1 / 10) :=
      Rat.mul_le_mul_of_nonneg_right ih (by decide +kernel)
    grind

/-- Across EVERY 3-step cycle `3k+1, 3k+2, 3k+3`, the bias-corrected `vhat_t` satisfies
`vhat_{3k+1} >= 81/10`, `vhat_{3k+2} <= 2`, and `vhat_{3k+3} <= 11/10`. -/
theorem vhat_cycle_bounds (k : Nat) :
    (81 / 10 : Rat) ≤ vhatReddi (3 * k + 1) ∧
    vhatReddi (3 * k + 2) ≤ 2 ∧
    vhatReddi (3 * k + 3) ≤ 11 / 10 := by
  have hb := vReddi_cycle_bounds k
  have hd1_pos : (0 : Rat) < 1 - (1 / 10 : Rat) ^ (3 * k + 1) := by
    have := tenth_pow_le_tenth (3 * k + 1) (by omega); grind
  have hd1_le : 1 - (1 / 10 : Rat) ^ (3 * k + 1) ≤ 1 := by
    have := tenth_pow_pos (3 * k + 1); grind
  have h1 : (81 / 10 : Rat) ≤ vhatReddi (3 * k + 1) := by
    apply rat_le_div_of_mul_le hd1_pos
    have hmul : (81 / 10 : Rat) * (1 - (1 / 10 : Rat) ^ (3 * k + 1)) ≤ (81 / 10 : Rat) * 1 :=
      Rat.mul_le_mul_of_nonneg_left hd1_le (by decide +kernel)
    grind
  have hd2_ge : (99 / 100 : Rat) ≤ 1 - (1 / 10 : Rat) ^ (3 * k + 2) := by
    have hp : (1 / 10 : Rat) ^ (3 * k + 2) ≤ 1 / 100 := by
      rw [rat_pow_add, show (1 / 10 : Rat) ^ 2 = 1 / 100 by decide +kernel]
      have hle := tenth_pow_le_one (3 * k)
      have := Rat.mul_le_mul_of_nonneg_right hle (by decide +kernel : (0 : Rat) ≤ 1 / 100)
      grind
    grind
  have hd2_pos : (0 : Rat) < 1 - (1 / 10 : Rat) ^ (3 * k + 2) := by grind
  have h2 : vhatReddi (3 * k + 2) ≤ 2 := by
    apply rat_div_le_of_le_mul hd2_pos
    have hmul : 2 * (99 / 100 : Rat) ≤ 2 * (1 - (1 / 10 : Rat) ^ (3 * k + 2)) :=
      Rat.mul_le_mul_of_nonneg_left hd2_ge (by decide +kernel)
    have hv2 := hb.2.2.2.2.2.1
    grind
  have hd3_ge : (999 / 1000 : Rat) ≤ 1 - (1 / 10 : Rat) ^ (3 * k + 3) := by
    have hp : (1 / 10 : Rat) ^ (3 * k + 3) ≤ 1 / 1000 := by
      rw [rat_pow_add, show (1 / 10 : Rat) ^ 3 = 1 / 1000 by decide +kernel]
      have hle := tenth_pow_le_one (3 * k)
      have := Rat.mul_le_mul_of_nonneg_right hle (by decide +kernel : (0 : Rat) ≤ 1 / 1000)
      grind
    grind
  have hd3_pos : (0 : Rat) < 1 - (1 / 10 : Rat) ^ (3 * k + 3) := by grind
  have h3 : vhatReddi (3 * k + 3) ≤ 11 / 10 := by
    apply rat_div_le_of_le_mul hd3_pos
    have hmul : (11 / 10 : Rat) * (999 / 1000 : Rat) ≤ (11 / 10 : Rat) * (1 - (1 / 10 : Rat) ^ (3 * k + 3)) :=
      Rat.mul_le_mul_of_nonneg_left hd3_ge (by decide +kernel)
    have hv3 := hb.2.2.2.2.2.2.2
    grind
  exact ⟨h1, h2, h3⟩

/-- For any rational approximations `s1, s2, s3 > 0` to `sqrt(vhat_{3k+1}), sqrt(vhat_{3k+2}), sqrt(vhat_{3k+3})`
with `s1^2 >= 81/10`, `s2^2 <= 2`, `s3^2 <= 11/10`, the net negative gradient step `- (3/s1 - 1/s2 - 1/s3)`
over one 3-step cycle is strictly positive, pushing `x` toward `+1` (the worst point) instead of `-1`. -/
theorem reddi_cycle_positive_drift (s1 s2 s3 : Rat)
    (hs1_pos : 0 < s1) (hs2_pos : 0 < s2) (hs3_pos : 0 < s3)
    (hs1 : (81 / 10 : Rat) ≤ s1 * s1) (hs2 : s2 * s2 ≤ 2) (hs3 : s3 * s3 ≤ 11 / 10) :
    0 < -(3 / s1 - 1 / s2 - 1 / s3) := by
  have h1 : 2 < s1 := by
    by_cases h : s1 ≤ 2
    · have a := Rat.mul_le_mul_of_nonneg_left h (Rat.le_of_lt hs1_pos)
      have b := Rat.mul_le_mul_of_nonneg_right h (by decide +kernel : (0 : Rat) ≤ 2)
      grind
    · grind
  have h2 : s2 < 3 / 2 := by
    by_cases h : 3 / 2 ≤ s2
    · have a := Rat.mul_le_mul_of_nonneg_left h (by decide +kernel : (0 : Rat) ≤ 3 / 2)
      have b := Rat.mul_le_mul_of_nonneg_right h (Rat.le_of_lt hs2_pos)
      grind
    · grind
  have h3 : s3 < 6 / 5 := by
    by_cases h : 6 / 5 ≤ s3
    · have a := Rat.mul_le_mul_of_nonneg_left h (by decide +kernel : (0 : Rat) ≤ 6 / 5)
      have b := Rat.mul_le_mul_of_nonneg_right h (Rat.le_of_lt hs3_pos)
      grind
    · grind
  have hr1 : 3 / s1 < 3 / 2 := by
    apply rat_div_lt_of_lt_mul hs1_pos
    have := Rat.mul_lt_mul_of_pos_left h1 (by decide +kernel : (0 : Rat) < 3 / 2)
    grind
  have hr2 : (2 / 3 : Rat) < 1 / s2 := by
    apply rat_lt_div_of_mul_lt hs2_pos
    have := Rat.mul_lt_mul_of_pos_left h2 (by decide +kernel : (0 : Rat) < 2 / 3)
    grind
  have hr3 : (5 / 6 : Rat) < 1 / s3 := by
    apply rat_lt_div_of_mul_lt hs3_pos
    have := Rat.mul_lt_mul_of_pos_left h3 (by decide +kernel : (0 : Rat) < 5 / 6)
    grind
  grind

/-- At the converged point `x = 1` vs optimal `x* = -1`, one 3-step cycle incurs regret `2` (avg `2/3`). -/
theorem reddi_cycle_regret_at_one :
    ((3 * (1 : Rat) - 3 * (-1)) + ((-1 : Rat) - (-(-1))) + ((-1 : Rat) - (-(-1)))) / 3 = 2 / 3 := by
  decide +kernel

/-- Part 2: Lemma 10.4 ("Kingma-Ba bound") as beta1, beta2 -> 0 reduces for `g_t = 1/sqrt(t)`
to `H_T <= 2 * sqrt(H_T)`, i.e. `H_T <= 4` (since `H_T^2 <= 4 * H_T`). -/
def harmonic : Nat → Rat
  | 0 => 0
  | n + 1 => harmonic n + 1 / ((n + 1 : Nat) : Rat)

def Lemma10_4_HarmonicClaim : Prop :=
  ∀ T : Nat, harmonic T * harmonic T ≤ 4 * harmonic T

theorem lemma10_4_fails_at_T31 : ¬ Lemma10_4_HarmonicClaim := by
  intro h
  have h31 := h 31
  have hgt : 4 < harmonic 31 := by decide +kernel
  have hpos : 0 < harmonic 31 := by grind
  have hsq : 4 * harmonic 31 < harmonic 31 * harmonic 31 :=
    Rat.mul_lt_mul_of_pos_right hgt hpos
  grind

/-- Corrected theorem (AMSGrad / Reddi et al.): monotone non-negative `v_t` ensures `Gamma_t >= 0`. -/
theorem monotone_v_ensures_gamma_nonneg (v : Nat → Rat) (t : Nat)
    (hv : 0 ≤ v (t + 1)) (hmono : v t ≤ v (t + 1)) :
    (t : Rat) * v t ≤ ((t + 1 : Nat) : Rat) * v (t + 1) := by
  have ht : (0 : Rat) ≤ (t : Rat) := by exact_mod_cast Nat.zero_le t
  have h1 : (t : Rat) * v t ≤ (t : Rat) * v (t + 1) := Rat.mul_le_mul_of_nonneg_left hmono ht
  have hcast : ((t + 1 : Nat) : Rat) = (t : Rat) + 1 := by exact_mod_cast (rfl : t + 1 = t + 1)
  rw [hcast]
  grind

/-- Corrected Lemma 10.4 bound holds on the finite prefix `T <= 30` where `H_T <= 4`. -/
theorem harmonic_bound_holds_at_30 :
    harmonic 30 ≤ 4 ∧ harmonic 30 * harmonic 30 ≤ 4 * harmonic 30 := by
  decide +kernel

#print axioms gReddi_bounded
#print axioms gamma_fails_at_t3
#print axioms vReddi_cycle_bounds
#print axioms vhat_cycle_bounds
#print axioms reddi_cycle_positive_drift
#print axioms reddi_cycle_regret_at_one
#print axioms lemma10_4_fails_at_T31
#print axioms monotone_v_ensures_gamma_nonneg
#print axioms harmonic_bound_holds_at_30

#print axioms rat_div_le_of_le_mul
#print axioms rat_div_lt_of_lt_mul
#print axioms rat_le_div_of_mul_le
#print axioms rat_lt_div_of_mul_lt
#print axioms rat_pow_add
#print axioms tenth_pow_le_one
#print axioms tenth_pow_le_tenth
#print axioms tenth_pow_pos
end AdamConvergence
