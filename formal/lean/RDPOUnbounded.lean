import Std

/- # Provably Robust DPO (rDPO) Unboundedness Below (arXiv:2403.00409)
Verdict: COUNTEREXAMPLE PROVEN (unbiased estimator `((1-ε)l_pos - ε l_neg)/(1-2ε)` is unbounded below). -/

namespace RDPOUnbounded

def rdpoLoss (eps lPos lNeg : Rat) : Rat :=
  ((1 - eps) * lPos - eps * lNeg) / (1 - 2 * eps)

/-- Bounds shared by `lPos d = -log σ(d)` and `lNeg d = -log σ(-d)` at one margin `d > 0`.
They hold with `u = 1`, since `-log σ(d) < log 2` and `-log σ(-d) = d - log σ(d) > d`. -/
structure MarginLosses (u : Rat) where
  lPos : Rat → Rat
  lNeg : Rat → Rat
  pos_bounds : ∀ d, 0 < d → 0 < lPos d ∧ lPos d ≤ u
  neg_bound : ∀ d, 0 < d → d ≤ lNeg d

/-- The bounds are satisfiable together with the identity `lNeg d = d + lPos d`. -/
def marginLossesModel : MarginLosses 1 where
  lPos _ := 1/2
  lNeg d := d + 1/2
  pos_bounds _ _ := by decide +kernel
  neg_bound _ _ := by grind

def BoundedBelow {u : Rat} (l : MarginLosses u) (eps : Rat) : Prop :=
  ∃ B : Rat, ∀ d, 0 < d → B ≤ rdpoLoss eps (l.lPos d) (l.lNeg d)

/-- One margin drives the loss below any `-M`: `lPos` stays bounded while `lNeg` grows. -/
theorem rdpo_below_any_bound {u : Rat} (l : MarginLosses u) (eps M : Rat)
    (he0 : 0 < eps) (he1 : eps < 1/2) :
    ∃ d, 0 < d ∧ rdpoLoss eps (l.lPos d) (l.lNeg d) < -M := by
  have hc : 0 < 1 - 2 * eps := by grind
  have hu : 0 < u := by have := l.pos_bounds 1 (by decide +kernel); grind
  let K : Rat := (if 0 ≤ M then M else 0) * (1 - 2 * eps) + 1
  have hK : 0 < K ∧ M * (1 - 2 * eps) < K := by
    simp only [K]
    split
    · have := Rat.mul_nonneg ‹0 ≤ M› (Rat.le_of_lt hc); grind
    · have := Rat.mul_pos (show 0 < -M by grind) hc; grind
  have hnum : 0 < (1 - eps) * u + K := by
    have := Rat.mul_pos (show 0 < 1 - eps by grind) hu; grind
  let d := ((1 - eps) * u + K) * eps⁻¹
  have hd : 0 < d := Rat.mul_pos hnum (Rat.inv_pos.mpr he0)
  have hed : eps * d = (1 - eps) * u + K := by
    simp only [d]
    rw [Rat.mul_comm, Rat.mul_assoc, Rat.inv_mul_cancel _ (by grind), Rat.mul_one]
  refine ⟨d, hd, ?_⟩
  rw [rdpoLoss, Rat.div_lt_iff hc]
  have h1 := Rat.mul_le_mul_of_nonneg_left (l.pos_bounds d hd).2 (show 0 ≤ 1 - eps by grind)
  have h2 := Rat.mul_le_mul_of_nonneg_left (l.neg_bound d hd) (Rat.le_of_lt he0)
  grind

theorem rdpo_unbounded_below {u : Rat} (l : MarginLosses u) (eps : Rat)
    (he0 : 0 < eps) (he1 : eps < 1/2) : ¬ BoundedBelow l eps := by
  intro ⟨B, hB⟩
  have ⟨d, hd, hlt⟩ := rdpo_below_any_bound l eps (-B) he0 he1
  have := hB d hd
  grind

/-- Corrected theorem: at `eps = 0` (standard DPO) the loss is positive at every margin `d > 0`. -/
theorem clean_dpo_positive {u : Rat} (l : MarginLosses u) (d : Rat) (hd : 0 < d) :
    0 < rdpoLoss 0 (l.lPos d) (l.lNeg d) := by
  have := (l.pos_bounds d hd).1
  simp only [rdpoLoss]; grind

/-- Contrast: the conservative cDPO mixture, with `+ε`, is positive for every `0 ≤ ε ≤ 1`. -/
theorem cdpo_positive {u : Rat} (l : MarginLosses u) (eps d : Rat)
    (he0 : 0 ≤ eps) (he1 : eps ≤ 1) (hd : 0 < d) :
    0 < (1 - eps) * l.lPos d + eps * l.lNeg d := by
  have hp := (l.pos_bounds d hd).1
  have hn := l.neg_bound d hd
  by_cases h : eps = 0
  · subst h; grind
  · have h1 := Rat.mul_pos (show 0 < eps by grind) (show 0 < l.lNeg d by grind)
    have h2 := Rat.mul_nonneg (show 0 ≤ 1 - eps by grind) (Rat.le_of_lt hp)
    grind

#print axioms marginLossesModel
#print axioms rdpo_below_any_bound
#print axioms rdpo_unbounded_below
#print axioms clean_dpo_positive
#print axioms cdpo_positive

end RDPOUnbounded
