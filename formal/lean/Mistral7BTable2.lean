import Std

/- # Mistral 7B Table 2 Caption Contradiction (arXiv:2310.06825)
Verdict: BENCHMARK/TABLE BUG (NQ column 28.8 < 29.0 contradicts "outperforms on all metrics"). -/

namespace Mistral7BTable2

/-- The twelve benchmark columns of Table 2. -/
inductive Metric where
  | mmlu | hellaSwag | winoG | piqa | arcE | arcC | nq | triviaQA | humanEval | mbpp | math | gsm8k
  deriving DecidableEq, Repr

def mistral : Metric → Rat
  | .mmlu => 601/10 | .hellaSwag => 813/10 | .winoG => 753/10 | .piqa => 830/10
  | .arcE => 800/10 | .arcC => 555/10 | .nq => 288/10 | .triviaQA => 699/10
  | .humanEval => 305/10 | .mbpp => 475/10 | .math => 131/10 | .gsm8k => 522/10

def llama13b : Metric → Rat
  | .mmlu => 556/10 | .hellaSwag => 807/10 | .winoG => 729/10 | .piqa => 808/10
  | .arcE => 752/10 | .arcC => 488/10 | .nq => 290/10 | .triviaQA => 696/10
  | .humanEval => 189/10 | .mbpp => 354/10 | .math => 60/10 | .gsm8k => 343/10

/-- Caption: "Mistral 7B outperforms Llama 2 13B on all metrics". -/
def OutperformsOnAllMetrics : Prop := ∀ m, mistral m > llama13b m

theorem nq_is_lower : mistral .nq = 288/10 ∧ llama13b .nq = 29 ∧ mistral .nq < llama13b .nq := by
  decide +kernel

theorem caption_contradicted_by_nq : ¬ OutperformsOnAllMetrics := by
  intro h
  have h1 := h .nq
  have h2 := nq_is_lower.2.2
  grind

/-- Corrected theorem: Mistral 7B is ahead on a metric exactly when that metric is not NQ. -/
theorem outperforms_iff_not_nq (m : Metric) : mistral m > llama13b m ↔ m ≠ .nq := by
  cases m <;> decide +kernel

#print axioms nq_is_lower
#print axioms caption_contradicted_by_nq
#print axioms outperforms_iff_not_nq

end Mistral7BTable2
