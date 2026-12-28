import Std

/- # Switch Transformers Auxiliary Loss (arXiv:2101.03961, eqs. 4-6)
Verdict: FALSE claim (uniform routing is NOT the global minimum of L).
4-part formalization: (1) paper-matched definition, (2) exact identity,
(3) positive-softmax counterexample with vacuity proof, (4) corrected theorem. -/

namespace SwitchTransformers

/-- Auxiliary loss factor for 2 experts with token fractions `fA` and mean prob `pA`. -/
def auxLoss (fA pA : Rat) : Rat :=
  2 * (fA * pA + (1 - fA) * (1 - pA))

/-- Routing fraction for expert A on a 4-token batch with strictly positive probs. -/
def routedFrac4 (p0 p1 p2 p3 : Rat) : Rat :=
  let c (p : Rat) : Nat := if (1 : Rat) / 2 < p then 1 else 0
  Nat.cast (c p0 + c p1 + c p2 + c p3) / 4

/-- Mean probability of expert A on a 4-token batch. -/
def meanProb4 (p0 p1 p2 p3 : Rat) : Rat := (p0 + p1 + p2 + p3) / 4

/-- Valid strictly positive softmax probabilities in (0, 1). -/
def ValidProbs4 (p0 p1 p2 p3 : Rat) : Prop :=
  0 < p0 ∧ p0 < 1 ∧ 0 < p1 ∧ p1 < 1 ∧ 0 < p2 ∧ p2 < 1 ∧ 0 < p3 ∧ p3 < 1

/-- (2) Exact algebraic identity holding for all rationals. -/
theorem auxLoss_identity (fA pA : Rat) :
    auxLoss fA pA = 1 + 4 * (fA - 1 / 2) * (pA - 1 / 2) := by
  simp only [auxLoss]; grind

/-- Paper's stated claim: uniform allocation (L = 1) minimizes `auxLoss` on valid softmax probs. -/
def UniformIsGlobalMin : Prop :=
  ∀ p0 p1 p2 p3 : Rat, ValidProbs4 p0 p1 p2 p3 →
    1 ≤ auxLoss (routedFrac4 p0 p1 p2 p3) (meanProb4 p0 p1 p2 p3)

/-- (3) Witness: three narrow wins (0.51) and one decisive loss (0.01) give L = 177/200 < 1. -/
theorem witness_valid : ValidProbs4 (51/100) (51/100) (51/100) (1/100) := by
  simp only [ValidProbs4]; grind

theorem witness_loss :
    auxLoss (routedFrac4 (51/100) (51/100) (51/100) (1/100))
            (meanProb4 (51/100) (51/100) (51/100) (1/100)) = 177 / 200 := by
  simp only [auxLoss, routedFrac4, meanProb4]
  have h1 : (1 : Rat) / 2 < 51 / 100 := by grind
  have h2 : ¬ (1 : Rat) / 2 < 1 / 100 := by grind
  simp only [h1, h2, ↓reduceIte]
  grind

theorem uniform_not_global_min : ¬ UniformIsGlobalMin := by
  intro h
  have hle := h (51/100) (51/100) (51/100) (1/100) witness_valid
  rw [witness_loss] at hle
  grind

/-- (4) Corrected positive theorem: if routing fraction agrees with mean prob, L >= 1. -/
theorem auxLoss_ge_one_when_aligned (fA pA : Rat) (h : fA = pA) :
    1 ≤ auxLoss fA pA := by
  rw [auxLoss_identity, h]
  have hsq : (0 : Rat) ≤ (pA - 1 / 2) * (pA - 1 / 2) := by
    by_cases hp : (0 : Rat) ≤ pA - 1 / 2
    · exact Rat.mul_nonneg hp hp
    · have hn : (0 : Rat) ≤ -(pA - 1 / 2) := by grind
      have heq : (pA - 1 / 2) * (pA - 1 / 2) = (-(pA - 1 / 2)) * (-(pA - 1 / 2)) := by grind
      rw [heq]; exact Rat.mul_nonneg hn hn
  grind

#print axioms auxLoss_identity
#print axioms witness_valid
#print axioms witness_loss
#print axioms uniform_not_global_min
#print axioms auxLoss_ge_one_when_aligned

end SwitchTransformers
