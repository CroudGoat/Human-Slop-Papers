import Std

/- # Diffusers FlowMatchEuler per_token_timesteps dt Sign Reversal
Verdict: IMPLEMENTATION MISMATCH (`dt = sigma - sigma_next` reverses sign vs standard `sigma_next - sigma`). -/

namespace DiffusersFlowMatchSign

def standardDt (sigma sigmaNext : Rat) : Rat := sigmaNext - sigma

/-- `per_token_timesteps` branch: `dt = current_sigma - next_sigma`. -/
def perTokenDt_buggy (sigma sigmaNext : Rat) : Rat := sigma - sigmaNext

/-- Per-token branch with the operands swapped, stated as the negated buggy value. -/
def fixedPerTokenDt (sigma sigmaNext : Rat) : Rat := -(perTokenDt_buggy sigma sigmaNext)

def eulerStep (sample dt modelOutput : Rat) : Rat := sample + dt * modelOutput

theorem standard_dt_negative (sigma sigmaNext : Rat) (h : sigmaNext < sigma) :
    standardDt sigma sigmaNext < 0 := by
  simp only [standardDt]; grind

/-- On every denoising step the per-token `dt` is the negated standard `dt`, hence positive. -/
theorem per_token_dt_opposite_and_positive (sigma sigmaNext : Rat) (h : sigmaNext < sigma) :
    perTokenDt_buggy sigma sigmaNext = -standardDt sigma sigmaNext ∧
    0 < perTokenDt_buggy sigma sigmaNext := by
  simp only [standardDt, perTokenDt_buggy]; grind

def PerTokenMatchesStandard : Prop :=
  ∀ sigma sigmaNext : Rat, sigmaNext < sigma →
    perTokenDt_buggy sigma sigmaNext = standardDt sigma sigmaNext

theorem per_token_dt_sign_reversed : ¬ PerTokenMatchesStandard := by
  intro h
  have h1 := h (1/2) (1/4) (by grind)
  simp only [perTokenDt_buggy, standardDt] at h1
  grind

/-- For positive model output the standard step lowers the sample and the buggy step raises it. -/
theorem euler_steps_diverge (sigma sigmaNext sample out : Rat) (h : sigmaNext < sigma)
    (hout : 0 < out) :
    eulerStep sample (standardDt sigma sigmaNext) out < sample ∧
    sample < eulerStep sample (perTokenDt_buggy sigma sigmaNext) out := by
  have hpos := Rat.mul_pos (per_token_dt_opposite_and_positive sigma sigmaNext h).2 hout
  simp only [eulerStep, standardDt, perTokenDt_buggy] at *
  constructor <;> grind

/-- Corrected theorem: the fixed order is strictly negative and equals the standard `dt`. -/
theorem fixed_dt_negative_and_agrees (sigma sigmaNext : Rat) (h : sigmaNext < sigma) :
    fixedPerTokenDt sigma sigmaNext < 0 ∧
    fixedPerTokenDt sigma sigmaNext = standardDt sigma sigmaNext := by
  simp only [fixedPerTokenDt, perTokenDt_buggy, standardDt]; grind

#print axioms standard_dt_negative
#print axioms per_token_dt_opposite_and_positive
#print axioms per_token_dt_sign_reversed
#print axioms euler_steps_diverge
#print axioms fixed_dt_negative_and_agrees

end DiffusersFlowMatchSign
