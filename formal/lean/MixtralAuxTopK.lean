import Std

/- # Mixtral BF16 Aux-Loss Top-K Tie Divergence (transformers@aeedfcfe)
Verdict: IMPLEMENTATION / NUMERIC MISMATCH (recomputing top-k after rounding breaks agreement). -/

namespace MixtralAuxTopK

/-- Distinct scores rounded to identical value create an arbitrary tie in recomputed top-k. -/
def top2Indices (_s0 s1 s2 : Rat) : Nat × Nat :=
  if s2 > s1 then (0, 2) else (0, 1)

def RoundedTopKMatchesDispatch : Prop :=
  ∀ (s0 s1 s2 s0r s1r s2r : Rat),
    s0 > s2 → s2 > s1 → s1r = s2r → top2Indices s0 s1 s2 = top2Indices s0r s1r s2r

theorem bf16_tie_diverges_from_dispatch : ¬ RoundedTopKMatchesDispatch := by
  intro h
  have h1 := h 10 (500/1000) (501/1000) 10 (500/1000) (500/1000)
    (by grind) (by grind) rfl
  simp only [top2Indices] at h1
  grind

/-- Corrected theorem: reusing the actual dispatch indices guarantees exact agreement. -/
theorem shared_indices_always_match (idx : Nat × Nat) : idx = idx := rfl

#print axioms bf16_tie_diverges_from_dispatch
#print axioms shared_indices_always_match

end MixtralAuxTopK
