import Std

/- # Score-SDE Ancestral Sampling for SMLD Models Sign Error (arXiv:2011.13456v2 Appendix)
Verdict: COUNTEREXAMPLE PROVEN
  Appendix "Ancestral sampling for SMLD models" states:
    mu_theta(x_i, i) = x_i + (sigma_i^2 - sigma_{i-1}^2) s_theta(x_i, i)
  where "s_theta(x_i, i) is to estimate z / sigma_i".
  Two lines earlier, the paper's own loss minimizes || x_i - ((sigma_i^2 - sigma_{i-1}^2)/sigma_i) z - mu_theta ||^2,
  which equals the exact posterior mean E[x_{i-1}|x_i, x_0] when x_i = x_0 + sigma_i z and forces s_theta = -z / sigma_i.
  At sigma_{i-1}^2 = 1, sigma_i^2 = 2, x_0 = 0, z = 1 (x_i = sqrt(2)):
  - Claimed sign (+z/sigma_i) gives mu = 3/sqrt(2) (~2.1213), moving FARTHER from data x_0=0 than x_i itself.
  - Corrected sign (-z/sigma_i) gives mu = 1/sqrt(2) (~0.7071), matching the exact posterior mean with loss 0. -/

namespace ScoreSDESign

def muParam (x_i delta s : Rat) : Rat :=
  x_i + delta * s

def lossOptMean (x_i delta sigma_i z : Rat) : Rat :=
  x_i - (delta / sigma_i) * z

def postMean (x_i x_0 sPrev2 si2 : Rat) : Rat :=
  (sPrev2 / si2) * x_i + (1 - sPrev2 / si2) * x_0

def sqLoss (x_i delta sigma_i z mu : Rat) : Rat :=
  let target := lossOptMean x_i delta sigma_i z
  (target - mu) * (target - mu)

private theorem rat_inv_mul_eq (a b : Rat) (ha : a ≠ 0) (hb : b ≠ 0) :
    (a * b)⁻¹ = a⁻¹ * b⁻¹ := by
  have hab : a * b ≠ 0 := fun h => by
    have : a⁻¹ * (a * b) = 0 := by rw [h]; grind
    have h1 : (a⁻¹ * a) * b = 0 := by grind
    rw [Rat.inv_mul_cancel a ha] at h1
    grind
  have h1 : (a * b) * (a⁻¹ * b⁻¹) = 1 := by
    calc
      (a * b) * (a⁻¹ * b⁻¹) = (a * a⁻¹) * (b * b⁻¹) := by grind
      _ = 1 * 1 := by rw [Rat.mul_inv_cancel a ha, Rat.mul_inv_cancel b hb]
      _ = 1 := by grind
  have h2 : (a * b)⁻¹ * ((a * b) * (a⁻¹ * b⁻¹)) = (a * b)⁻¹ * 1 := by rw [h1]
  have h3 : ((a * b)⁻¹ * (a * b)) * (a⁻¹ * b⁻¹) = (a * b)⁻¹ := by grind
  rw [Rat.inv_mul_cancel (a * b) hab] at h3
  grind

private theorem rat_mul_left_cancel {a b c : Rat} (ha : a ≠ 0) (h : a * b = a * c) : b = c := by
  have h1 : a⁻¹ * (a * b) = a⁻¹ * (a * c) := by rw [h]
  have h2 : (a⁻¹ * a) * b = (a⁻¹ * a) * c := by grind
  rw [Rat.inv_mul_cancel a ha] at h2
  grind

/-- The paper's loss-optimal mean coincides identically with the exact Gaussian posterior mean
`E[x_{i-1} | x_i, x_0]` whenever `x_i = x_0 + sigma_i * z` and `si2 = sigma_i^2 > 0`. -/
theorem lossOpt_eq_postMean (x_0 sigma_i z sPrev2 : Rat) (hsigma : 0 < sigma_i) :
    let si2 := sigma_i * sigma_i
    let delta := si2 - sPrev2
    let x_i := x_0 + sigma_i * z
    lossOptMean x_i delta sigma_i z = postMean x_i x_0 sPrev2 si2 := by
  simp only [lossOptMean, postMean]
  have hsne : sigma_i ≠ 0 := by grind
  have hinv : (sigma_i * sigma_i)⁻¹ = sigma_i⁻¹ * sigma_i⁻¹ := rat_inv_mul_eq sigma_i sigma_i hsne hsne
  have hcan : sigma_i * sigma_i⁻¹ = 1 := Rat.mul_inv_cancel sigma_i hsne
  rw [Rat.div_def, Rat.div_def, hinv]
  have h1 : (sigma_i * sigma_i - sPrev2) * sigma_i⁻¹ * z =
      sigma_i * z - sPrev2 * (sigma_i⁻¹ * sigma_i⁻¹) * (sigma_i * z) := by
    calc
      (sigma_i * sigma_i - sPrev2) * sigma_i⁻¹ * z
          = (sigma_i * (sigma_i * sigma_i⁻¹) - sPrev2 * sigma_i⁻¹) * z := by grind
      _ = (sigma_i * 1 - sPrev2 * sigma_i⁻¹) * z := by rw [hcan]
      _ = sigma_i * z - sPrev2 * sigma_i⁻¹ * z := by grind
      _ = sigma_i * z - sPrev2 * (sigma_i⁻¹ * 1) * z := by grind
      _ = sigma_i * z - sPrev2 * (sigma_i⁻¹ * (sigma_i⁻¹ * sigma_i)) * z := by
          rw [Rat.inv_mul_cancel sigma_i hsne]
      _ = sigma_i * z - sPrev2 * (sigma_i⁻¹ * sigma_i⁻¹) * (sigma_i * z) := by grind
  rw [h1]
  grind

/-- Uniqueness of the score sign: `muParam x_i delta s = lossOptMean` iff `s = -(z / sigma_i)`. -/
theorem unique_score_sign (x_i delta sigma_i z s : Rat)
    (hdelta : delta ≠ 0) :
    muParam x_i delta s = lossOptMean x_i delta sigma_i z ↔ s = -(z / sigma_i) := by
  unfold muParam lossOptMean
  have hdiv : (delta / sigma_i) * z = delta * (z / sigma_i) := by
    rw [Rat.div_def, Rat.div_def]; grind
  rw [hdiv]
  constructor
  · intro h
    have heq : delta * s = delta * -(z / sigma_i) := by grind
    exact rat_mul_left_cancel hdelta heq
  · intro hs
    rw [hs]; grind

/-- Paper's claimed sign `+z / sigma_i` contradicts the loss optimum and incurs strictly positive loss. -/
theorem claimed_sign_fails_and_positive_loss (x_i delta sigma_i z : Rat)
    (hsigma : sigma_i ≠ 0) (hdelta : delta ≠ 0) (hz : z ≠ 0) :
    let mu_claimed := muParam x_i delta (z / sigma_i)
    mu_claimed ≠ lossOptMean x_i delta sigma_i z ∧
    0 < sqLoss x_i delta sigma_i z mu_claimed := by
  have hne : muParam x_i delta (z / sigma_i) ≠ lossOptMean x_i delta sigma_i z := by
    intro heq
    have hsign := (unique_score_sign x_i delta sigma_i z (z / sigma_i) hdelta).mp heq
    have hz0 : z / sigma_i = 0 := by grind
    have hmul : (z / sigma_i) * sigma_i = 0 * sigma_i := by rw [hz0]
    rw [Rat.div_mul_cancel hsigma] at hmul
    grind
  have hdiff : lossOptMean x_i delta sigma_i z - muParam x_i delta (z / sigma_i) ≠ 0 := by grind
  have hpos : 0 < sqLoss x_i delta sigma_i z (muParam x_i delta (z / sigma_i)) := by
    unfold sqLoss
    simp only
    by_cases hd : 0 < lossOptMean x_i delta sigma_i z - muParam x_i delta (z / sigma_i)
    · exact Rat.mul_pos hd hd
    · have hdn : 0 < -(lossOptMean x_i delta sigma_i z - muParam x_i delta (z / sigma_i)) := by grind
      have heq : (lossOptMean x_i delta sigma_i z - muParam x_i delta (z / sigma_i)) *
          (lossOptMean x_i delta sigma_i z - muParam x_i delta (z / sigma_i)) =
          (-(lossOptMean x_i delta sigma_i z - muParam x_i delta (z / sigma_i))) *
          (-(lossOptMean x_i delta sigma_i z - muParam x_i delta (z / sigma_i))) := by grind
      rw [heq]
      exact Rat.mul_pos hdn hdn
  exact ⟨hne, hpos⟩

/-- Concrete witness (`sPrev2 = 1`, `si2 = 2`, `x_0 = 0`, `z = 1`, `sigma_i > 0` with `sigma_i^2 = 2`):
- True posterior mean is `1 / sigma_i` (half of `x_i = sigma_i`, closer to `x_0 = 0`).
- Claimed sign `+z/sigma_i` gives `3 / sigma_i > x_i`, moving FARTHER from `x_0 = 0` with loss `2 > 0`.
- Corrected sign `-z/sigma_i` matches `postMean` identically with loss `0`. -/
theorem witness_overshoots_data (sigma_i : Rat) (hsigma : 0 < sigma_i) (hsq : sigma_i * sigma_i = 2) :
    let x_0 : Rat := 0
    let z : Rat := 1
    let sPrev2 : Rat := 1
    let si2 : Rat := 2
    let delta := si2 - sPrev2
    let x_i := x_0 + sigma_i * z
    let mu_claimed := muParam x_i delta (z / sigma_i)
    let mu_correct := muParam x_i delta (-(z / sigma_i))
    postMean x_i x_0 sPrev2 si2 = 1 / sigma_i ∧
    mu_claimed = 3 / sigma_i ∧
    x_i < mu_claimed ∧
    sqLoss x_i delta sigma_i z mu_claimed = 2 ∧
    mu_correct = postMean x_i x_0 sPrev2 si2 ∧
    sqLoss x_i delta sigma_i z mu_correct = 0 := by
  have hsne : sigma_i ≠ 0 := by grind
  have hinv : sigma_i = 2 * sigma_i⁻¹ := by
    have := Rat.mul_inv_cancel sigma_i hsne
    calc
      sigma_i = sigma_i * (sigma_i * sigma_i⁻¹) := by rw [this]; grind
      _ = (sigma_i * sigma_i) * sigma_i⁻¹ := by grind
      _ = 2 * sigma_i⁻¹ := by rw [hsq]
  have hpost : postMean (0 + sigma_i * 1) 0 1 2 = 1 / sigma_i := by
    unfold postMean
    rw [Rat.div_def]
    grind
  have hclaimed : muParam (0 + sigma_i * 1) (2 - 1) (1 / sigma_i) = 3 / sigma_i := by
    unfold muParam
    rw [Rat.div_def, Rat.div_def]
    grind
  have hlt : 0 + sigma_i * 1 < muParam (0 + sigma_i * 1) (2 - 1) (1 / sigma_i) := by
    rw [hclaimed, Rat.div_def]
    have hpos_inv : 0 < sigma_i⁻¹ := Rat.inv_pos.mpr hsigma
    grind
  have hloss_claimed : sqLoss (0 + sigma_i * 1) (2 - 1) sigma_i 1
      (muParam (0 + sigma_i * 1) (2 - 1) (1 / sigma_i)) = 2 := by
    unfold sqLoss lossOptMean
    simp only
    rw [hclaimed, Rat.div_def, Rat.div_def]
    have hd : 0 + sigma_i * 1 - (2 - 1) * sigma_i⁻¹ * 1 - 3 * sigma_i⁻¹ = -(2 * sigma_i⁻¹) := by
      grind
    rw [hd]
    calc
      (-(2 * sigma_i⁻¹)) * (-(2 * sigma_i⁻¹)) = (2 * sigma_i⁻¹) * (2 * sigma_i⁻¹) := by grind
      _ = sigma_i * sigma_i := by rw [← hinv]
      _ = 2 := hsq
  have hcorrect : muParam (0 + sigma_i * 1) (2 - 1) (-(1 / sigma_i)) = postMean (0 + sigma_i * 1) 0 1 2 := by
    rw [hpost]
    unfold muParam
    rw [Rat.div_def]
    grind
  have hloss_correct : sqLoss (0 + sigma_i * 1) (2 - 1) sigma_i 1
      (muParam (0 + sigma_i * 1) (2 - 1) (-(1 / sigma_i))) = 0 := by
    unfold sqLoss lossOptMean
    simp only
    rw [hcorrect, hpost, Rat.div_def, Rat.div_def]
    have hzero : 0 + sigma_i * 1 - (2 - 1) * sigma_i⁻¹ * 1 - 1 * sigma_i⁻¹ = 0 := by grind
    rw [hzero]
    grind
  exact ⟨hpost, hclaimed, hlt, hloss_claimed, hcorrect, hloss_correct⟩

#print axioms rat_inv_mul_eq
#print axioms rat_mul_left_cancel
#print axioms lossOpt_eq_postMean
#print axioms unique_score_sign
#print axioms claimed_sign_fails_and_positive_loss
#print axioms witness_overshoots_data

end ScoreSDESign