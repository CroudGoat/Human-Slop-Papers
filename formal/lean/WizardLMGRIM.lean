import Std

/- # WizardLM GRIM Test on GSM8K N=1319 (arXiv:2304.12244)
Verdict: BENCHMARK/TABLE BUG (35.81% is unattainable by any integer k/1319 under 2-decimal rounding). -/

namespace WizardLMGRIM

/-- Whether integer count `k` out of 1319 rounds to percentage `pct` (e.g. 3581/100) within ±0.005%. -/
def RoundsToPct (k : Nat) (pct : Rat) : Prop :=
  pct - 5/1000 ≤ (Nat.cast k : Rat) * 100 / 1319 ∧
  (Nat.cast k : Rat) * 100 / 1319 ≤ pct + 5/1000

/-- 35.81% straddles 472/1319 (35.7847%) and 473/1319 (35.8605%): no integer k exists. -/
theorem pct_3581_unattainable : ∀ k : Nat, ¬ RoundsToPct k (3581/100) := by
  intro k ⟨hlo, hhi⟩
  by_cases hle : k ≤ 472
  · have hr : (Nat.cast k : Rat) ≤ 472 := by exact_mod_cast hle
    grind
  · have hge : 473 ≤ k := by omega
    have hr : (473 : Rat) ≤ (Nat.cast k : Rat) := by exact_mod_cast hge
    grind

/-- Control: 37.15% is attainable by k = 490 (490/1319 = 37.14935...%). -/
theorem pct_3715_attainable : RoundsToPct 490 (3715/100) := by
  simp only [RoundsToPct]; grind

#print axioms pct_3581_unattainable
#print axioms pct_3715_attainable

end WizardLMGRIM
