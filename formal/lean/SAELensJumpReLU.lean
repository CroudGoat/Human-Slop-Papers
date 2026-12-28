import Std

/- # SAELens JumpReLU Missing ReLU Pre-Activation
Verdict: IMPLEMENTATION MISMATCH (omitting `relu(x)` before step window zeros gradient at x < 0 vs x_relu = 0). -/

namespace SAELensJumpReLU

/-- Rectangular KDE window indicator: `|u - theta| < bw/2`. -/
def inWindow (u theta halfBw : Rat) : Prop :=
  theta - halfBw < u ∧ u < theta + halfBw

/-- Paper applies ReLU pre-activation `max 0 x` before threshold check. -/
def relu (x : Rat) : Rat := if 0 ≤ x then x else 0

def RawMatchesReluWindow : Prop :=
  ∀ x theta halfBw : Rat, 0 < halfBw →
    (inWindow x theta halfBw ↔ inWindow (relu x) theta halfBw)

/-- Witness: x = -2/100, theta = 1/1000, halfBw = 1/100 -> raw x is outside window while relu(x)=0 is inside. -/
theorem missing_relu_drops_window_grad : ¬ RawMatchesReluWindow := by
  intro h
  have hiff := h (-2/100) (1/1000) (1/100) (by grind)
  have hrelu : inWindow (relu (-2/100)) (1/1000) (1/100) := by
    simp only [relu, inWindow]; split <;> grind
  have hraw := hiff.mpr hrelu
  simp only [inWindow] at hraw
  grind

/-- Corrected theorem: for non-negative `x >= 0`, `relu x = x` so both windows agree identically. -/
theorem nonneg_inputs_agree (x theta halfBw : Rat) (hx : 0 ≤ x) :
    inWindow x theta halfBw ↔ inWindow (relu x) theta halfBw := by
  simp only [relu, hx, ↓reduceIte]

#print axioms missing_relu_drops_window_grad
#print axioms nonneg_inputs_agree

end SAELensJumpReLU
