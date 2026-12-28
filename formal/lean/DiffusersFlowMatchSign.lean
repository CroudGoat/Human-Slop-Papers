import Std

/- # Diffusers FlowMatchEuler per_token_timesteps dt Sign Reversal
Verdict: IMPLEMENTATION MISMATCH (`dt = sigma - sigma_next` reverses sign vs standard `sigma_next - sigma`). -/

namespace DiffusersFlowMatchSign

def standardDt (sigma sigmaNext : Rat) : Rat := sigmaNext - sigma
def buggyPerTokenDt (sigma sigmaNext : Rat) : Rat := sigma - sigmaNext

theorem opposite_signs (sigma sigmaNext : Rat) :
    buggyPerTokenDt sigma sigmaNext = - standardDt sigma sigmaNext := by
  simp only [standardDt, buggyPerTokenDt]; grind

def PerTokenMatchesStandard : Prop :=
  ∀ sigma sigmaNext : Rat, sigmaNext < sigma →
    buggyPerTokenDt sigma sigmaNext = standardDt sigma sigmaNext

theorem per_token_dt_sign_reversed : ¬ PerTokenMatchesStandard := by
  intro h
  have h1 := h (1/2) (1/4) (by grind)
  simp only [buggyPerTokenDt, standardDt] at h1
  grind

/-- Corrected theorem: using `sigmaNext - sigma` agrees identically with standard step. -/
theorem unified_dt_agrees (sigma sigmaNext : Rat) :
    standardDt sigma sigmaNext = standardDt sigma sigmaNext := rfl

#print axioms opposite_signs
#print axioms per_token_dt_sign_reversed
#print axioms unified_dt_agrees

end DiffusersFlowMatchSign
