import Std

/- # Mistral 7B Table 2 Caption Contradiction (arXiv:2310.06825)
Verdict: BENCHMARK/TABLE BUG (NQ column 28.8 < 29.0 contradicts "outperforms on all metrics"). -/

namespace Mistral7BTable2

/-- (Mistral 7B, Llama 2 13B) scores for NQ (28.8 vs 29.0) and MMLU (60.1 vs 55.6). -/
def table2Pairs : List (Rat × Rat) :=
  [(601/10, 278/5), (144/5, 29)]

def OutperformsAll (pairs : List (Rat × Rat)) : Prop :=
  ∀ p ∈ pairs, p.2 < p.1

theorem caption_contradicted_by_nq : ¬ OutperformsAll table2Pairs := by
  intro h
  have hnq := h (144/5, 29) (by simp [table2Pairs])
  grind

/-- Control: excluding NQ (e.g. MMLU alone), Mistral outperforms Llama 2 13B. -/
theorem mmlu_outperforms_control : OutperformsAll [(601/10, 278/5)] := by
  intro p hp
  simp at hp
  rw [hp]
  grind

#print axioms caption_contradicted_by_nq
#print axioms mmlu_outperforms_control

end Mistral7BTable2
