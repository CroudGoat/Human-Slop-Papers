import Std

/- # Autoformer Batch-Averaged Lag Selection (arXiv:2106.13008)
Verdict: IMPLEMENTATION MISMATCH (train batch-mean lag differs from per-series inference lag). -/

namespace Autoformer

abbrev Vec3 := Rat × Rat × Rat

def avg3 (u v : Vec3) : Vec3 := ((u.1 + v.1) / 2, (u.2.1 + v.2.1) / 2, (u.2.2 + v.2.2) / 2)

/-- Argmax index over 3 entries (tie breaks toward smaller index). -/
def argmax3 (x : Vec3) : Nat :=
  if x.2.1 > x.1 ∧ x.2.1 ≥ x.2.2 then 1
  else if x.2.2 > x.1 ∧ x.2.2 > x.2.1 then 2
  else 0

def BatchIndependentLag : Prop :=
  ∀ u v : Vec3, argmax3 (avg3 u v) = argmax3 u

theorem batch_lag_depends_on_peer : ¬ BatchIndependentLag := by
  intro h
  have h1 := h (2, 1, 0) (0, 4, 0)
  simp only [avg3, argmax3] at h1
  grind

/-- Corrected theorem: homogeneous batch preserves per-series lag selection. -/
theorem homog_batch_preserves_lag (u : Vec3) :
    avg3 u u = u ∧ argmax3 (avg3 u u) = argmax3 u := by
  have heq : avg3 u u = u := by
    simp only [avg3]; cases u with | mk a bc => cases bc with | mk b c => simp; grind
  exact ⟨heq, by rw [heq]⟩

#print axioms batch_lag_depends_on_peer
#print axioms homog_batch_preserves_lag

end Autoformer
