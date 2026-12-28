import Std

/- # T5 Fully Masked Attention Row Value Dependence (t5-small@df1b051c)
Verdict: IMPLEMENTATION MISMATCH (finite-min mask leaves masked values active in softmax). -/

namespace T5AllMasked

/-- Uniform attention output over 3 masked positions when all logits share the same finite floor. -/
def uniformMaskedOut (v0 v1 v2 : Rat) : Rat := (v0 + v1 + v2) / 3

/-- Safe masked output when at least one unmasked token dominates (-inf on masked). -/
def maskedOutZero (_v0 _v1 _v2 : Rat) : Rat := 0

def AllMaskedIndependentOfValues : Prop :=
  ∀ v0 v1 v2 v0' v1' v2' : Rat,
    uniformMaskedOut v0 v1 v2 = uniformMaskedOut v0' v1' v2'

theorem finite_min_leaks_masked_values : ¬ AllMaskedIndependentOfValues := by
  intro h
  have h1 := h 1 2 3 1 9 12
  simp only [uniformMaskedOut] at h1
  grind

theorem zeroed_row_independent (v0 v1 v2 v0' v1' v2' : Rat) :
    maskedOutZero v0 v1 v2 = maskedOutZero v0' v1' v2' := rfl

#print axioms finite_min_leaks_masked_values
#print axioms zeroed_row_independent

end T5AllMasked
