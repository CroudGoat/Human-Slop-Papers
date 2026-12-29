import Std

/- # Batch Normalization Identity Failure (arXiv:1502.03167v3 §3.1 & Algorithm 1)
Verdict: COUNTEREXAMPLE PROVEN
  Section 3.1 claims gamma = sqrt(Var[x]), beta = E[x] recovers the identity y = x.
  Because Algorithm 1 divides by sqrt(Var[x] + eps) with eps > 0 (eps = 1e-5),
  setting gamma = sqrt(Var[x]) yields y_i = mu + sqrt(Var/(Var+eps)) * (x_i - mu) != x_i
  for every non-constant batch, and normalized variance Var/(Var+eps) < 1.
  At Var = 1.25e-8 and eps = 1e-5, Var/(Var+eps) = 1/801 (attenuation factor 1/sqrt(801) ~ 0.0353).
  Exact identity holds iff gamma = sqrt(Var[x] + eps). -/

namespace BatchNormIdentity

def listSum (x : List Rat) : Rat :=
  x.foldl (· + ·) 0

def batchMean (x : List Rat) : Rat :=
  if x.isEmpty then 0 else listSum x / (x.length : Rat)

def batchVar (x : List Rat) : Rat :=
  let mu := batchMean x
  if x.isEmpty then 0 else listSum (x.map (fun xi => (xi - mu) * (xi - mu))) / (x.length : Rat)

def bnElem (xi mu denom gamma beta : Rat) : Rat :=
  gamma * ((xi - mu) / denom) + beta

def bnTransform (x : List Rat) (denom gamma beta : Rat) : List Rat :=
  let mu := batchMean x
  x.map (fun xi => bnElem xi mu denom gamma beta)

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

private theorem rat_mul_right_cancel {a b c : Rat} (hc : c ≠ 0) (h : a * c = b * c) : a = b := by
  have h1 : (a * c) * c⁻¹ = (b * c) * c⁻¹ := by rw [h]
  have h2 : a * (c * c⁻¹) = b * (c * c⁻¹) := by grind
  rw [Rat.mul_inv_cancel c hc] at h2
  grind

/-- Pointwise characterization: for non-mean activation `xi != mu` and `denom != 0`,
`bnElem` recovers `xi` iff `gamma = denom`. -/
theorem bn_identity_iff_denom (xi mu denom gamma : Rat)
    (hdenom : denom ≠ 0) (hne : xi ≠ mu) :
    bnElem xi mu denom gamma mu = xi ↔ gamma = denom := by
  unfold bnElem
  constructor
  · intro h
    have hdiff : gamma * ((xi - mu) / denom) = xi - mu := by grind
    have hmul : (gamma * ((xi - mu) / denom)) * denom = (xi - mu) * denom := by
      rw [hdiff]
    have hcancel : (xi - mu) / denom * denom = xi - mu := Rat.div_mul_cancel hdenom
    have hreassoc : gamma * ((xi - mu) / denom) * denom = gamma * ((xi - mu) / denom * denom) := by
      grind
    rw [hreassoc, hcancel] at hmul
    have hx : xi - mu ≠ 0 := by grind
    have hmul' : gamma * (xi - mu) = denom * (xi - mu) := by grind
    exact rat_mul_right_cancel hx hmul'
  · intro h
    rw [h]
    have h1 : denom * ((xi - mu) / denom) = ((xi - mu) / denom) * denom := by grind
    rw [h1, Rat.div_mul_cancel hdenom]
    grind

/-- Paper's setting `gamma = s` with `s^2 = var` and `d^2 = var + eps` (eps > 0) strictly attenuates
every non-mean element (`s < d` and `bnElem xi mu d s mu != xi`). -/
theorem bn_paper_gamma_fails (var eps s d xi mu : Rat)
    (hvar : 0 ≤ var) (heps : 0 < eps) (hs : 0 ≤ s) (hd : 0 < d)
    (hs2 : s * s = var) (hd2 : d * d = var + eps) (hne : xi ≠ mu) :
    s < d ∧ bnElem xi mu d s mu ≠ xi ∧
    (s / d) * (s / d) = var / (var + eps) ∧ var / (var + eps) < 1 := by
  have hsd_lt : s < d := by
    by_cases hlt : s < d
    · exact hlt
    · have hle : d ≤ s := by grind
      have h1 : d * d ≤ d * s := Rat.mul_le_mul_of_nonneg_left hle (Rat.le_of_lt hd)
      have h2 : d * s ≤ s * s := Rat.mul_le_mul_of_nonneg_right hle hs
      grind
  have hdne : d ≠ 0 := by grind
  have hfail : bnElem xi mu d s mu ≠ xi := by
    intro heq
    have := (bn_identity_iff_denom xi mu d s hdne hne).mp heq
    grind
  have hsq : (s / d) * (s / d) = var / (var + eps) := by
    rw [Rat.div_def, Rat.div_def, ← hd2]
    have hinv := rat_inv_mul_eq d d hdne hdne
    grind
  have hvp : 0 < var + eps := by grind
  have hlt1 : var / (var + eps) < 1 := by
    rw [Rat.div_lt_iff hvp]
    grind
  exact ⟨hsd_lt, hfail, hsq, hlt1⟩

/-- Witness Case A: `x = [-1.5e-4, -0.5e-4, 0.5e-4, 1.5e-4]`, `eps = 1e-5`.
Exact rational variance `var = 1 / 80_000_000`, attenuation ratio `var / (var + eps) = 1 / 801`. -/
def caseAX : List Rat := [-3 / 20000, -1 / 20000, 1 / 20000, 3 / 20000]
def caseAEps : Rat := 1 / 100000

theorem caseA_exact_values :
    batchMean caseAX = 0 ∧
    batchVar caseAX = 1 / 80000000 ∧
    batchVar caseAX / (batchVar caseAX + caseAEps) = 1 / 801 := by
  decide +kernel

/-- On Case A, the normalized activation variance `(1/m) sum xhat_i^2` equals `1 / 801` (not 1). -/
theorem caseA_xhat_variance (d : Rat) (hd2 : d * d = batchVar caseAX + caseAEps) :
    (listSum (caseAX.map (fun xi => ((xi - batchMean caseAX) / d) * ((xi - batchMean caseAX) / d))) /
      (caseAX.length : Rat)) = 1 / 801 := by
  have hc := caseA_exact_values
  have hm : batchMean caseAX = 0 := hc.1
  have hv : batchVar caseAX = 1 / 80000000 := hc.2.1
  have hd_sq : d * d = 801 / 80000000 := by
    rw [hd2, hv]; decide +kernel
  have hdne : d ≠ 0 := by
    intro hd0
    rw [hd0] at hd_sq
    grind
  rw [hm]
  unfold caseAX listSum
  simp only [List.map_cons, List.map_nil, List.foldl_cons, List.foldl_nil, List.length_cons, List.length_nil]
  have hs : ∀ a : Rat, ((a - 0) / d) * ((a - 0) / d) = (a * a) * (d * d)⁻¹ := by
    intro a
    rw [Rat.div_def, rat_inv_mul_eq d d hdne hdne]
    grind
  rw [hs (-3/20000), hs (-1/20000), hs (1/20000), hs (3/20000)]
  have hnum : (0 + (-3/20000 : Rat) * (-3/20000) * (d * d)⁻¹ +
      (-1/20000 : Rat) * (-1/20000) * (d * d)⁻¹ +
      (1/20000 : Rat) * (1/20000) * (d * d)⁻¹ +
      (3/20000 : Rat) * (3/20000) * (d * d)⁻¹) =
      (1 / 20000000 : Rat) * (d * d)⁻¹ := by
    have hcoeff : (-3/20000 : Rat) * (-3/20000) + (-1/20000) * (-1/20000) +
        (1/20000) * (1/20000) + (3/20000) * (3/20000) = 1 / 20000000 := by
      decide +kernel
    grind
  rw [hnum, hd_sq]
  decide +kernel

/-- Control / corrected theorem: setting `gamma = d` (`sqrt(Var + eps)`) and `beta = E[x]`
recovers the exact identity `bnTransform x d d (batchMean x) = x` for every batch `x`. -/
theorem bn_corrected_gamma_recovers_identity (x : List Rat) (d : Rat) (hd : d ≠ 0) :
    bnTransform x d d (batchMean x) = x := by
  unfold bnTransform bnElem
  have hmap : ∀ (mu xi : Rat), d * ((xi - mu) / d) + mu = xi := by
    intro mu xi
    have h1 : d * ((xi - mu) / d) = ((xi - mu) / d) * d := by grind
    rw [h1, Rat.div_mul_cancel hd]
    grind
  have hgen : ∀ (mu : Rat) (l : List Rat),
      l.map (fun xi => d * ((xi - mu) / d) + mu) = l := by
    intro mu l
    induction l with
    | nil => rfl
    | cons hd_l tl_l ih =>
      simp only [List.map_cons]
      rw [hmap mu hd_l, ih]
  exact hgen (batchMean x) x

#print axioms rat_inv_mul_eq
#print axioms rat_mul_right_cancel
#print axioms bn_identity_iff_denom
#print axioms bn_paper_gamma_fails
#print axioms caseA_exact_values
#print axioms caseA_xhat_variance
#print axioms bn_corrected_gamma_recovers_identity

end BatchNormIdentity