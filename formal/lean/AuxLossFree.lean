import Std

/- # Auxiliary-Loss-Free Load Balancing (arXiv:2408.15664, Algorithm 1)
Verdict: FALSE claim (cumulative balance does NOT imply per-step balance). -/

namespace AuxLossFree

def stepLoadA (s0 s1 bias : Rat) : Nat :=
  (if 1 - s0 < s0 + 2 * bias then 1 else 0) +
  (if 1 - s1 < s1 + 2 * bias then 1 else 0)

def updateBias (bias u : Rat) (loadA : Nat) : Rat :=
  if loadA > 1 then bias - u else if loadA < 1 then bias + u else bias

def trace2 (s0 s1 u : Rat) : Nat × Nat :=
  let a0 := stepLoadA s0 s1 0
  let b1 := updateBias 0 u a0
  let a1 := stepLoadA s0 s1 b1
  (a0, a1)

/-- Claim: equal 2-step cumulative load implies balanced load (1) at each step. -/
def CumulativeBalancedImpliesPerStep : Prop :=
  ∀ s0 s1 u : Rat, 0 < u →
    let r := trace2 s0 s1 u
    r.1 + r.2 = 2 → r.1 = 1 ∧ r.2 = 1

theorem oscillation_counterexample : ¬ CumulativeBalancedImpliesPerStep := by
  intro h
  have h1 := h (51/100) (51/100) (2/100) (by grind) (by
    simp only [trace2, stepLoadA, updateBias]; grind)
  simp only [trace2, stepLoadA, updateBias] at h1
  grind

/-- Corrected theorem: balanced per-step scores preserve load=1 and bias=0. -/
theorem balanced_scores_stay_balanced (s0 s1 u : Rat)
    (h0 : 1 - s0 < s0) (h1 : s1 ≤ 1 - s1) :
    trace2 s0 s1 u = (1, 1) := by
  simp only [trace2, stepLoadA, updateBias]
  split <;> split <;> grind

#print axioms oscillation_counterexample
#print axioms balanced_scores_stay_balanced

end AuxLossFree
