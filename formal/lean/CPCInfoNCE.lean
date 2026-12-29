import Std

/- # CPC InfoNCE justification-sentence counterexample (arXiv:1807.03748v1 App. A.1)
Verdict: COUNTEREXAMPLE PROVEN. The v1 appendix justifies the >= step of Equation (12)
with "p(x_{t+k}|c_t) >= p(x_{t+k}) when x_{t+k} and c_t are sampled from their joint
distribution." A noisy-copy channel refutes this pointwise: with X ~ Bernoulli(1/2)
and p(c = x) = 9/10, the sampled outcome (x=1, c=0) has probability 1/20 > 0 while
p(x=1|c=0) = 1/10 < 1/2 = p(x=1). The claim fails on an event of probability 1/10.
Matched control: the noiseless copy channel satisfies the claim on every
positive-probability outcome, and the mixture identity pC(0)*p(x|c=0) + pC(1)*p(x|c=1)
= p(x) (the true expectation-level statement) holds exactly. v2 silently deleted
the false sentence; the final bound I(x;c) >= log(N) - L_N^opt remains true
(Poole et al., arXiv:1905.06922 eq. (15)). -/

namespace CPCInfoNCE

/-- Joint distribution of (x, c) for X ~ Bernoulli(1/2) passed through a noisy-copy
channel with p(c = x) = 9/10. -/
def joint : Bool → Bool → Rat
  | true,  false => 1/20
  | true,  true  => 9/20
  | false, false => 9/20
  | false, true  => 1/20

/-- Marginal p(x). -/
def pX (x : Bool) : Rat := joint x false + joint x true

/-- Marginal p(c). -/
def pC (c : Bool) : Rat := joint false c + joint true c

/-- Conditional p(x | c). -/
def pXgivenC (x c : Bool) : Rat := joint x c / pC c

/-- The four cells form a probability distribution (both marginals sum to 1). -/
theorem joint_is_distribution :
    pX true + pX false = 1 ∧ pC true + pC false = 1 ∧
    joint true false + joint true true + joint false false + joint false true = 1 := by
  decide +kernel

theorem marginals :
    pX true = 1/2 ∧ pX false = 1/2 ∧ pC false = 1/2 ∧ pC true = 1/2 := by decide +kernel

/-- The violated outcome is sampled with positive probability 1/20. -/
theorem violated_outcome_positive :
    0 < joint true false ∧ joint true false = 1/20 := by decide +kernel

/-- At that outcome, p(x=1|c=0) = 1/10. -/
theorem conditional_at_violated_outcome :
    pXgivenC true false = 1/10 := by decide +kernel

/-- The v1 sentence fails at the sampled outcome (x=1, c=0). -/
theorem pointwise_claim_violated :
    pXgivenC true false < pX true := by decide +kernel

/-- The full v1 sentence is false for this joint distribution: it fails on some
positive-probability sampled outcome. -/
theorem v1_claim_false :
    ¬ (∀ x c, 0 < joint x c → pX x ≤ pXgivenC x c) := by decide +kernel

/-- The claim fails on both channel-flip outcomes, an event of probability 1/10. -/
theorem violated_event_probability :
    joint true false + joint false true = 1/10 ∧
    0 < joint true false + joint false true ∧
    pXgivenC true false < pX true ∧ pXgivenC false true < pX false := by decide +kernel

/-! ### Controls -/

/-- The noiseless copy channel (p(c = x) = 1): every positive-probability outcome
satisfies the pointwise claim, so the failure comes from finite channel noise. -/
def jointCopy : Bool → Bool → Rat
  | true,  true  => 1/2
  | false, false => 1/2
  | _,     _     => 0

def pXCopy (x : Bool) : Rat := jointCopy x false + jointCopy x true

def pCCopy (c : Bool) : Rat := jointCopy false c + jointCopy true c

theorem copy_channel_control :
    ∀ x c, 0 < jointCopy x c → pXCopy x ≤ jointCopy x c / pCCopy c := by decide +kernel

/-- The true expectation-level statement the sentence confuses with the pointwise
claim: the mixture identity pC(false)*p(x|c=false) + pC(true)*p(x|c=true) = p(x)
holds exactly for both values of x. -/
theorem mixture_identity_holds :
    pC false * pXgivenC true false + pC true * pXgivenC true true = pX true ∧
    pC false * pXgivenC false false + pC true * pXgivenC false true = pX false := by
  decide +kernel

#print axioms joint_is_distribution
#print axioms marginals
#print axioms violated_outcome_positive
#print axioms conditional_at_violated_outcome
#print axioms pointwise_claim_violated
#print axioms v1_claim_false
#print axioms violated_event_probability
#print axioms copy_channel_control
#print axioms mixture_identity_holds

end CPCInfoNCE
