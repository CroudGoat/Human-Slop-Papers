import Std

/- # MMLU-Pro Gold-Label-Gated Retry Option (MMLU-Pro@f418b116)
Verdict: BENCHMARK EVALUATION LEAK (stopping retries on gold label inflates blind API 1/4 -> 3/4). -/

namespace MMLUProRetry

/-- Content-blind mock API cycling A(0), B(1), C(2) on retry index `k`. -/
def mockAnswer (attempt : Nat) : Nat := attempt

/-- Whether gold label `gold` is hit within `retries + 1` attempts starting at 0. -/
def hitWithRetry (gold retries : Nat) : Bool :=
  (List.range (retries + 1)).any (fun k => mockAnswer k == gold)

def countCorrect (golds : List Nat) (retries : Nat) : Nat :=
  golds.countP (fun g => hitWithRetry g retries)

def RetryDoesNotHelpBlindApi : Prop :=
  ∀ golds : List Nat, countCorrect golds 2 = countCorrect golds 0

theorem retry_inflates_blind_api : ¬ RetryDoesNotHelpBlindApi := by
  intro h
  have h1 := h [0, 1, 2, 3]
  have : 3 = 1 := h1
  omega

/-- Corrected theorem: with `retries = 0`, only attempt 0 is evaluated (no gold-gated stopping). -/
theorem zero_retry_uses_single_attempt (gold : Nat) :
    hitWithRetry gold 0 = (mockAnswer 0 == gold) := by
  simp [hitWithRetry, List.range, List.range.loop]

#print axioms retry_inflates_blind_api
#print axioms zero_retry_uses_single_attempt

end MMLUProRetry
