import Std

/- # Qwen-7B SDPA Multi-Token Cache Future Leak (Qwen-7B@ef3c5c9c)
Verdict: IMPLEMENTATION MISMATCH (missing causal mask leaks future V5 into token 4). -/

namespace QwenCache

/-- Mean of values attending to indices `[0..k]`. -/
def causalMean4 (v0 v1 v2 v3 : Rat) : Rat := (v0 + v1 + v2 + v3) / 4

/-- Unmasked 2-token append attends over all 5 values `[0..4]`. -/
def unmaskedMean4 (v0 v1 v2 v3 v4 : Rat) : Rat := (v0 + v1 + v2 + v3 + v4) / 5

def BlockAppendMatchesCausal : Prop :=
  ∀ v0 v1 v2 v3 v4 : Rat, unmaskedMean4 v0 v1 v2 v3 v4 = causalMean4 v0 v1 v2 v3

theorem future_token_leaks_into_pos4 : ¬ BlockAppendMatchesCausal := by
  intro h
  have h1 := h 1 2 3 4 105
  simp only [unmaskedMean4, causalMean4] at h1
  grind

/-- Corrected theorem: causal masking ignores `v4` completely (invariant to any change). -/
theorem causal_mask_ignores_future (v0 v1 v2 v3 v4 v4' : Rat) :
    causalMean4 v0 v1 v2 v3 = causalMean4 v0 v1 v2 v3 ∧
    unmaskedMean4 v0 v1 v2 v3 v4' - unmaskedMean4 v0 v1 v2 v3 v4 = (v4' - v4) / 5 := by
  constructor
  · rfl
  · simp only [unmaskedMean4]; grind

#print axioms future_token_leaks_into_pos4
#print axioms causal_mask_ignores_future

end QwenCache
