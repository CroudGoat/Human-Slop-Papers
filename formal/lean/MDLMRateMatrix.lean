import Std

/- # MDLM v1 CTMC Rate Matrix Counterexample (arXiv:2406.07524v1 §6 CTMC remark vs v2)
Verdict: COUNTEREXAMPLE PROVEN
  v1 claims rate matrix R_t = alpha'_t (1 m^T - I) for forward process q(z_t|x) = Cat(alpha_t x + (1-alpha_t) m).
  1. For any decreasing schedule (alpha'_t < 0, e.g. alpha(t) = 1 - t with alpha'_t = -1),
     the off-diagonal token->mask rate is alpha'_t < 0 and diagonal is -alpha'_t > 0:
     not a valid CTMC generator.
  2. Its implied masking hazard -alpha'_t differs from the true hazard -alpha'_t / alpha_t
     by factor alpha_t (at t = 1/2 for alpha(t) = 1 - t, claimed hazard 1 vs true 2).
  3. Under the Euler discretization / closed form of v1's hazard at t = 9/10, P(masked) < 9/10,
     whereas the paper's own Eq.(2) discrete chain yields exact P(masked) = 1 - alpha(t) = 9/10.
  4. Corrected v2 rate matrix R_t = (alpha'_t / alpha_t)(I - 1 m^T) is a valid CTMC generator
     satisfying R_v1 = -alpha_t * R_v2. -/

namespace MDLMRateMatrix

/-- Column-stochastic 2-state generator: state 0 = unmasked token, state 1 = mask.
`R i j` is transition rate from state `j` to state `i`. -/
def v1RateMatrix (alpha' : Rat) (i j : Fin 2) : Rat :=
  if j.val = 0 then (if i.val = 0 then -alpha' else alpha') else 0

/-- Corrected v2 rate matrix `R_t = (alpha'_t / alpha_t)(I - 1 m^T)`. -/
def v2RateMatrix (alpha alpha' : Rat) (i j : Fin 2) : Rat :=
  if j.val = 0 then (if i.val = 0 then alpha' / alpha else -(alpha' / alpha)) else 0

def isValidCTMC (R : Fin 2 → Fin 2 → Rat) : Prop :=
  0 ≤ R 1 0 ∧ 0 ≤ R 0 1 ∧ R 0 0 ≤ 0 ∧ R 1 1 ≤ 0 ∧
  R 0 0 + R 1 0 = 0 ∧ R 0 1 + R 1 1 = 0

private theorem rat_div_le_iff {a b c : Rat} (hc : 0 < c) : a / c ≤ b ↔ a ≤ b * c := by
  have hcne : c ≠ 0 := by grind
  have hc_inv : 0 < c⁻¹ := Rat.inv_pos.mpr hc
  constructor
  · intro h
    have hmul := Rat.mul_le_mul_of_nonneg_right h (Rat.le_of_lt hc)
    rwa [Rat.div_mul_cancel hcne] at hmul
  · intro h
    have hmul := Rat.mul_le_mul_of_nonneg_right h (Rat.le_of_lt hc_inv)
    rw [Rat.div_def]
    have hcan : (b * c) * c⁻¹ = b := by
      have : (b * c) * c⁻¹ = b * (c * c⁻¹) := by grind
      rw [this, Rat.mul_inv_cancel c hcne]; grind
    rwa [hcan] at hmul

/-- Under any strictly decreasing schedule `alpha' < 0`, v1's rate matrix has negative off-diagonal rate. -/
theorem v1_not_valid_ctmc (alpha' : Rat) (hneg : alpha' < 0) :
    ¬ isValidCTMC (v1RateMatrix alpha') := by
  intro h
  have hoff : 0 ≤ v1RateMatrix alpha' 1 0 := h.1
  simp only [v1RateMatrix] at hoff
  grind

theorem v1_linear_schedule_invalid : ¬ isValidCTMC (v1RateMatrix (-1)) :=
  v1_not_valid_ctmc (-1) (by decide +kernel)

/-- v1's `I + dt * R` leaves `[0, 1]` for every `dt > 0` when `alpha' < 0`. -/
theorem v1_step_matrix_invalid (alpha' dt : Rat) (hneg : alpha' < 0) (hdt : 0 < dt) :
    (0 : Rat) + dt * v1RateMatrix alpha' 1 0 < 0 ∧
    1 < (1 : Rat) + dt * v1RateMatrix alpha' 0 0 := by
  simp only [v1RateMatrix]
  have h1 : dt * alpha' < 0 := by
    have := Rat.mul_lt_mul_of_pos_left hneg hdt
    grind
  have hv0 : (0 : Fin 2).val = 0 := rfl
  have hv1 : (1 : Fin 2).val = 1 := rfl
  simp only [hv0, hv1]
  grind

/-- Exact algebraic discrepancy: `R_v1(t) = -alpha_t * R_v2(t)`. -/
theorem v1_eq_neg_alpha_v2 (alpha alpha' : Rat) (ha : alpha ≠ 0) (i j : Fin 2) :
    v1RateMatrix alpha' i j = -alpha * v2RateMatrix alpha alpha' i j := by
  unfold v1RateMatrix v2RateMatrix
  by_cases hj : j.val = 0
  · by_cases hi : i.val = 0
    · simp only [hj, hi, ↓reduceIte]
      have hmul : -alpha * (alpha' / alpha) = -((alpha' / alpha) * alpha) := by grind
      rw [hmul, Rat.div_mul_cancel ha]
    · simp only [hj, hi, ↓reduceIte]
      have hmul : -alpha * -(alpha' / alpha) = (alpha' / alpha) * alpha := by grind
      rw [hmul, Rat.div_mul_cancel ha]
  · simp only [hj, ↓reduceIte]; grind

/-- Control: v2's corrected rate matrix `(alpha'/alpha)(I - 1 m^T)` is a valid CTMC generator
and `I + dt * R_v2` is column-stochastic for `0 <= dt <= -alpha / alpha'`. -/
theorem v2_is_valid_ctmc (alpha alpha' : Rat) (ha : 0 < alpha) (hap : alpha' < 0) :
    isValidCTMC (v2RateMatrix alpha alpha') := by
  unfold isValidCTMC v2RateMatrix
  have hdiv_neg : alpha' / alpha < 0 := by
    rw [Rat.div_lt_iff ha]; grind
  have hv0 : (0 : Fin 2).val = 0 := rfl
  have hv1 : (1 : Fin 2).val = 1 := rfl
  simp only [hv0, hv1, ↓reduceIte]
  grind

theorem v2_step_matrix_stochastic (alpha alpha' dt : Rat)
    (ha : 0 < alpha) (hap : alpha' < 0) (hdt0 : 0 ≤ dt) (hdt1 : dt * (-alpha') ≤ alpha) :
    0 ≤ 1 + dt * v2RateMatrix alpha alpha' 0 0 ∧
    1 + dt * v2RateMatrix alpha alpha' 0 0 ≤ 1 ∧
    0 ≤ 0 + dt * v2RateMatrix alpha alpha' 1 0 ∧
    0 + dt * v2RateMatrix alpha alpha' 1 0 ≤ 1 := by
  simp only [v2RateMatrix]
  have hdiv_neg : alpha' / alpha < 0 := by rw [Rat.div_lt_iff ha]; grind
  have hbound : dt * (-(alpha' / alpha)) ≤ 1 := by
    have heq : dt * (-(alpha' / alpha)) = (dt * (-alpha')) / alpha := by
      rw [Rat.div_def, Rat.div_def]; grind
    rw [heq, rat_div_le_iff ha]
    grind
  have hnonneg : 0 ≤ dt * (-(alpha' / alpha)) := Rat.mul_nonneg hdt0 (by grind)
  have hv0 : (0 : Fin 2).val = 0 := rfl
  have hv1 : (1 : Fin 2).val = 1 := rfl
  simp only [hv0, hv1, ↓reduceIte]
  grind

/-- Exact discrete Eq.(2) chain for `alpha(t) = 1 - t` with `M` steps (`M >= 1`):
after `k <= M` steps from clean token `(1, 0)`, unmasked probability is `1 - k/M` and masked is `k/M`. -/
def eq2Step (M : Nat) (k : Nat) (p : Rat × Rat) : Rat × Rat :=
  let a_s : Rat := 1 - (k : Rat) / (M : Rat)
  let a_t : Rat := 1 - ((k + 1 : Nat) : Rat) / (M : Rat)
  let ratio : Rat := a_t / a_s
  (ratio * p.1, (1 - ratio) * p.1 + p.2)

def eq2Run (M : Nat) : Nat → Rat × Rat
  | 0 => (1, 0)
  | k + 1 => eq2Step M k (eq2Run M k)

theorem eq2Run_exact (M : Nat) (hM : 0 < M) (k : Nat) (hk : k ≤ M) :
    eq2Run M k = (1 - (k : Rat) / (M : Rat), (k : Rat) / (M : Rat)) := by
  induction k with
  | zero =>
    unfold eq2Run
    ext <;> simp <;> grind
  | succ k ih =>
    have hk_lt : k < M := by omega
    have hprev := ih (by omega)
    simp only [eq2Run, eq2Step, hprev]
    have hMpos : (0 : Rat) < (M : Rat) := by exact_mod_cast hM
    have hklt : (k : Rat) < (M : Rat) := by exact_mod_cast hk_lt
    have has_pos : 0 < 1 - (k : Rat) / (M : Rat) := by
      have : (k : Rat) / (M : Rat) < 1 := by rw [Rat.div_lt_iff hMpos]; grind
      grind
    have has_ne : 1 - (k : Rat) / (M : Rat) ≠ 0 := by grind
    have hratio : (1 - ((k + 1 : Nat) : Rat) / (M : Rat)) / (1 - (k : Rat) / (M : Rat)) *
        (1 - (k : Rat) / (M : Rat)) = 1 - ((k + 1 : Nat) : Rat) / (M : Rat) :=
      Rat.div_mul_cancel has_ne
    have h2 : (1 - (1 - ((k + 1 : Nat) : Rat) / (M : Rat)) / (1 - (k : Rat) / (M : Rat))) *
        (1 - (k : Rat) / (M : Rat)) =
        (1 - (k : Rat) / (M : Rat)) - (1 - ((k + 1 : Nat) : Rat) / (M : Rat)) := by
      have : (1 - (1 - ((k + 1 : Nat) : Rat) / (M : Rat)) / (1 - (k : Rat) / (M : Rat))) *
          (1 - (k : Rat) / (M : Rat)) =
          1 * (1 - (k : Rat) / (M : Rat)) -
          ((1 - ((k + 1 : Nat) : Rat) / (M : Rat)) / (1 - (k : Rat) / (M : Rat))) *
          (1 - (k : Rat) / (M : Rat)) := by grind
      rw [this, hratio]; grind
    ext
    · simp only
      rw [hratio]
    · simp only
      rw [h2]
      grind

/-- At `t = 9/10` (`M = 10, k = 9`), the true Eq.(2) masked probability is `9/10`,
whereas a 10-step Euler chain under v1's claimed hazard `-alpha' = 1` gives `1 - (1 - 9/100)^10 < 9/10`. -/
def eulerV1Step (dt : Rat) (p : Rat × Rat) : Rat × Rat :=
  (p.1 - dt * p.1, p.2 + dt * p.1)

def eulerV1Run (dt : Rat) : Nat → Rat × Rat
  | 0 => (1, 0)
  | k + 1 => eulerV1Step dt (eulerV1Run dt k)

theorem mdlm_t09_witness :
    (eq2Run 10 9).2 = 9 / 10 ∧
    (eulerV1Run (9 / 100) 10).2 < 9 / 10 ∧
    (v2RateMatrix (1 / 2) (-1) 1 0 = 2 ∧ -(v1RateMatrix (-1) 0 0) = -1) := by
  decide +kernel

#print axioms rat_div_le_iff
#print axioms v1_not_valid_ctmc
#print axioms v1_linear_schedule_invalid
#print axioms v1_step_matrix_invalid
#print axioms v1_eq_neg_alpha_v2
#print axioms v2_is_valid_ctmc
#print axioms v2_step_matrix_stochastic
#print axioms eq2Run_exact
#print axioms mdlm_t09_witness

end MDLMRateMatrix