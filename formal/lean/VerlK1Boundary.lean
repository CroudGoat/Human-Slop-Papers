import Std

/- # verl rollout_rs K1 Rejection Sampling Boundary Inversion (verl@5b337616)
Verdict: IMPLEMENTATION MISMATCH (testing `-log_ratio` against `[log lower, log upper]` accepts
`[1/upper, 1/lower]` instead of `[lower, upper]`). -/

namespace VerlK1Boundary

/-- The two properties of log used here: strictly increasing, and `log (1/a) = -log a`. -/
structure LogLike where
  log : Rat → Rat
  strictMono : ∀ a b, 0 < a → a < b → log a < log b
  log_inv : ∀ a, 0 < a → log a⁻¹ = -log a

/-- `token_k1 = -log_ratio`, tested against the log bounds. -/
def k1Accept (logLo logHi logRho : Rat) : Prop := logLo ≤ -logRho ∧ -logRho ≤ logHi

/-- Corrected test: the log ratio itself against the log bounds. -/
def fixedAccept (logLo logHi logRho : Rat) : Prop := logLo ≤ logRho ∧ logRho ≤ logHi

/-- Intended rule on the importance ratio `rho = pi_old / pi_rollout`. -/
def expectedAccept (lo hi rho : Rat) : Prop := lo ≤ rho ∧ rho ≤ hi

/-- In log space the sign flip reflects the acceptance interval through 0. -/
theorem k1_accepts_reflected_interval (logLo logHi x : Rat) :
    k1Accept logLo logHi x ↔ -logHi ≤ x ∧ x ≤ -logLo := by
  simp only [k1Accept]; grind

theorem inv_lt_inv {a b : Rat} (ha : 0 < a) (hab : a < b) : b⁻¹ < a⁻¹ := by
  have hb : 0 < b := by grind
  have h1 := Rat.mul_lt_mul_of_pos_right hab (Rat.mul_pos (Rat.inv_pos.mpr ha) (Rat.inv_pos.mpr hb))
  have h2 : a * (a⁻¹ * b⁻¹) = b⁻¹ := by
    rw [← Rat.mul_assoc, Rat.mul_inv_cancel _ (by grind), Rat.one_mul]
  have h3 : b * (a⁻¹ * b⁻¹) = a⁻¹ := by
    rw [Rat.mul_comm a⁻¹, ← Rat.mul_assoc, Rat.mul_inv_cancel _ (by grind), Rat.one_mul]
  rwa [h2, h3] at h1

/-- `LogLike` is inhabited: `a - 1/a` has both properties on the rationals. -/
def logLikeModel : LogLike where
  log a := a - a⁻¹
  strictMono a b ha hab := by have := inv_lt_inv ha hab; grind
  log_inv a _ := by rw [Rat.inv_inv]; grind

theorem log_le_iff (L : LogLike) {a b : Rat} (ha : 0 < a) (hb : 0 < b) :
    L.log a ≤ L.log b ↔ a ≤ b := by
  constructor
  · intro h
    apply Rat.not_lt.mp
    intro hlt
    have := L.strictMono b a hb hlt
    grind
  · intro h
    by_cases heq : a = b
    · rw [heq]; exact Rat.le_refl
    · exact Rat.le_of_lt (L.strictMono a b ha (by grind))

/-- Derived acceptance region: the K1 test keeps `rho` in `[1/hi, 1/lo]`. -/
theorem k1_effective_interval (L : LogLike) (lo hi rho : Rat)
    (hlo : 0 < lo) (hhi : 0 < hi) (hrho : 0 < rho) :
    k1Accept (L.log lo) (L.log hi) (L.log rho) ↔ hi⁻¹ ≤ rho ∧ rho ≤ lo⁻¹ := by
  rw [k1_accepts_reflected_interval, ← L.log_inv hi hhi, ← L.log_inv lo hlo,
    log_le_iff L (Rat.inv_pos.mpr hhi) hrho, log_le_iff L hrho (Rat.inv_pos.mpr hlo)]

def K1MatchesExpected (L : LogLike) : Prop :=
  ∀ lo hi rho : Rat, 0 < lo → lo < hi → 0 < rho →
    (k1Accept (L.log lo) (L.log hi) (L.log rho) ↔ expectedAccept lo hi rho)

/-- Threshold `0.6_1.6`: 0.61 is in range but rejected, and 1.62 is out of range but accepted. -/
theorem k1_witnesses (L : LogLike) :
    (expectedAccept (6/10) (16/10) (61/100) ∧
      ¬ k1Accept (L.log (6/10)) (L.log (16/10)) (L.log (61/100))) ∧
    (¬ expectedAccept (6/10) (16/10) (162/100) ∧
      k1Accept (L.log (6/10)) (L.log (16/10)) (L.log (162/100))) := by
  rw [k1_effective_interval L _ _ _ (by decide +kernel) (by decide +kernel) (by decide +kernel),
    k1_effective_interval L _ _ _ (by decide +kernel) (by decide +kernel) (by decide +kernel)]
  simp only [expectedAccept]
  decide +kernel

theorem k1_boundary_inverted (L : LogLike) : ¬ K1MatchesExpected L := by
  intro h
  have hw := (k1_witnesses L).1
  exact hw.2 ((h _ _ _ (by decide +kernel) (by decide +kernel) (by decide +kernel)).mpr hw.1)

/-- Corrected theorem: testing `+log_ratio` accepts exactly `[lo, hi]` for all positive bounds. -/
theorem fixed_matches_expected (L : LogLike) (lo hi rho : Rat)
    (hlo : 0 < lo) (hhi : 0 < hi) (hrho : 0 < rho) :
    fixedAccept (L.log lo) (L.log hi) (L.log rho) ↔ expectedAccept lo hi rho := by
  simp only [fixedAccept, expectedAccept, log_le_iff L hlo hrho, log_le_iff L hrho hhi]

/-- Reciprocal bounds (`lo * hi = 1`) hide the inversion. -/
theorem reciprocal_bounds_agree (L : LogLike) (lo hi rho : Rat)
    (hlo : 0 < lo) (hhi : 0 < hi) (hrho : 0 < rho) (hsym : lo * hi = 1) :
    k1Accept (L.log lo) (L.log hi) (L.log rho) ↔ expectedAccept lo hi rho := by
  have h1 : hi⁻¹ = lo := by
    have := Rat.mul_inv_cancel hi (by grind)
    calc hi⁻¹ = (lo * hi) * hi⁻¹ := by rw [hsym, Rat.one_mul]
      _ = lo := by rw [Rat.mul_assoc, this, Rat.mul_one]
  have h2 : lo⁻¹ = hi := by rw [← h1, Rat.inv_inv]
  rw [k1_effective_interval L lo hi rho hlo hhi hrho, h1, h2, expectedAccept]

#print axioms k1_accepts_reflected_interval
#print axioms inv_lt_inv
#print axioms logLikeModel
#print axioms log_le_iff
#print axioms k1_effective_interval
#print axioms k1_witnesses
#print axioms k1_boundary_inverted
#print axioms fixed_matches_expected
#print axioms reciprocal_bounds_agree

end VerlK1Boundary
