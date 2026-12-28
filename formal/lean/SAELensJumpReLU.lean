import Std

/- # SAELens JumpReLU Missing ReLU Pre-Activation
Verdict: IMPLEMENTATION MISMATCH (omitting `relu(x)` before step window zeros gradient at x < 0 vs x_relu = 0). -/

namespace SAELensJumpReLU

/-- Rectangular KDE window indicator: `|u - theta| < bw/2`. -/
def inWindow (u theta bw : Rat) : Prop :=
  theta - bw / 2 < u ∧ u < theta + bw / 2

/-- Paper applies ReLU pre-activation `max 0 x` before threshold check. -/
def relu (x : Rat) : Rat := if 0 ≤ x then x else 0

def RawMatchesReluWindow : Prop :=
  ∀ x theta bw : Rat, 0 < bw →
    (inWindow x theta bw ↔ inWindow (relu x) theta bw)

/-- Defaults theta = 0.01, bw = 0.05 at x = -0.02: raw x is outside the window, relu(x) = 0 inside. -/
theorem missing_relu_drops_window_grad : ¬ RawMatchesReluWindow := by
  intro h
  have hiff := h (-2/100) (1/100) (5/100) (by grind)
  have hrelu : inWindow (relu (-2/100)) (1/100) (5/100) := by
    simp only [relu, inWindow]; split <;> grind
  have hraw := hiff.mpr hrelu
  simp only [inWindow] at hraw
  grind

/-- Corrected theorem: for non-negative `x >= 0`, `relu x = x` so both windows agree identically. -/
theorem nonneg_inputs_agree (x theta bw : Rat) (hx : 0 ≤ x) :
    inWindow x theta bw ↔ inWindow (relu x) theta bw := by
  simp only [relu, hx, ↓reduceIte]

#print axioms missing_relu_drops_window_grad
#print axioms nonneg_inputs_agree

end SAELensJumpReLU
