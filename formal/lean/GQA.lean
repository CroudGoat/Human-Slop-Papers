import Std

/- # GQA Mean-Pooling Non-Invariance (arXiv:2305.13245)
Verdict: MATHEMATICAL PROPERTY (functionally equivalent sign-flipped heads diverge after averaging). -/

namespace GQA

/-- Dot-product logit of a single head `(q, k)` (strictly determines sigmoid attention). -/
def logit (q k : Rat) : Rat := q * k

/-- Pre-pooling logits match when head 2 flips both Q and K signs. -/
theorem pre_pool_equivalent (q1 k1 q2 k2 : Rat) :
    logit q1 k1 = logit (-q1) (-k1) ∧ logit q2 k2 = logit (-q2) (-k2) := by
  simp only [logit]; grind

/-- Post-pooling shared key averages K across the two heads. -/
def avgKey (k1 k2 : Rat) : Rat := (k1 + k2) / 2

def MeanPoolPreservesEquivalence : Prop :=
  ∀ q1 k1 q2 k2 : Rat,
    let kOrig := avgKey k1 k2
    let kFlip := avgKey k1 (-k2)
    logit q1 kOrig + logit q2 kOrig = logit q1 kFlip + logit (-q2) kFlip

theorem mean_pool_breaks_equivalence : ¬ MeanPoolPreservesEquivalence := by
  intro h
  have h1 := h 1 1 1 1
  simp only [avgKey, logit] at h1
  grind

/-- Corrected theorem: mean-pooling preserves equivalence when head keys are already equal. -/
theorem mean_pool_exact_when_keys_equal (q1 q2 k : Rat) :
    logit q1 (avgKey k k) + logit q2 (avgKey k k) = logit q1 k + logit q2 k := by
  simp only [avgKey, logit]; grind

#print axioms pre_pool_equivalent
#print axioms mean_pool_breaks_equivalence
#print axioms mean_pool_exact_when_keys_equal

end GQA
