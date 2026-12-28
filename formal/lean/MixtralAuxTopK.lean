import Std

/- # Mixtral BF16 Aux-Loss Top-K Tie Divergence (transformers@aeedfcfe)
Verdict: IMPLEMENTATION / NUMERIC MISMATCH (recomputing top-k after rounding breaks agreement). -/

namespace MixtralAuxTopK

/-- Whether expert `a` ranks ahead of `b`; ties go to the smaller index. -/
def ranksAhead (s : Nat → Rat) (a b : Nat) : Bool :=
  decide (s b < s a) || (decide (s a = s b) && decide (a < b))

/-- Expert `e` is in the top `k` of `n` when fewer than `k` experts rank ahead of it. -/
def inTopK (k n : Nat) (s : Nat → Rat) (e : Nat) : Bool :=
  decide ((List.range n).countP (fun a => ranksAhead s a e) < k)

def selected (k n : Nat) (s : Nat → Rat) : List Nat := (List.range n).filter (inTopK k n s)

/-- BF16 rounding (8 significant bits) for scores in `[1/32, 1/2)`. -/
def bf16 (x : Rat) : Rat :=
  let step : Rat := if x < 1/16 then 1/4096 else if x < 1/8 then 1/2048
    else if x < 1/4 then 1/1024 else 1/512
  step * ((x / step + 1/2).floor : Rat)

/-- Softmax of the recorded router logits `(1, 0, 0.002, -1, ...)` to 5 decimals. -/
def routerScores : Nat → Rat
  | 0 => 41438 / 100000
  | 1 => 15244 / 100000
  | 2 => 15275 / 100000
  | _ => 5608 / 100000

def RoundedTopKMatchesDispatch : Prop :=
  ∀ (k n : Nat) (s : Nat → Rat), selected k n (fun e => bf16 (s e)) = selected k n s

/-- Experts 1 and 2 round to one BF16 score, moving the recomputed set from {0,2} to {0,1}. -/
theorem witness_selection :
    bf16 (routerScores 1) = bf16 (routerScores 2) ∧
    selected 2 8 routerScores = [0, 2] ∧
    selected 2 8 (fun e => bf16 (routerScores e)) = [0, 1] := by
  decide +kernel

theorem bf16_tie_diverges_from_dispatch : ¬ RoundedTopKMatchesDispatch := by
  intro h
  have h1 := h 2 8 routerScores
  rw [witness_selection.2.1, witness_selection.2.2] at h1
  exact absurd h1 (by decide)

/-- Any rescoring that keeps strict order, and hence creates no ties, selects the same experts. -/
theorem order_preserving_scores_agree (k n : Nat) (s t : Nat → Rat)
    (h : ∀ a b, s a < s b ↔ t a < t b) : selected k n t = selected k n s := by
  have hr : ranksAhead t = ranksAhead s := by
    funext a b
    have hab := h a b
    have hba := h b a
    have heq : (t a = t b) ↔ (s a = s b) := by grind
    simp only [ranksAhead, ← hba, heq]
  have hk : inTopK k n t = inTopK k n s := by
    funext e; simp only [inTopK, hr]
  rw [selected, selected, hk]

/-- Scores visible to the auxiliary loss when non-dispatched experts are masked to zero. -/
def dispatchMasked (k n : Nat) (s : Nat → Rat) (e : Nat) : Rat :=
  if inTopK k n s e then s e else 0

/-- Corrected theorem: reading the router's masked scores gives the router's expert set,
for every positive score vector, including vectors with ties. -/
theorem masked_scores_select_dispatched (k n : Nat) (s : Nat → Rat) (hpos : ∀ e, 0 < s e) :
    (List.range n).filter (fun e => decide (0 < dispatchMasked k n s e)) = selected k n s := by
  have hfun : (fun e => decide (0 < dispatchMasked k n s e)) = inTopK k n s := by
    funext e
    have := hpos e
    simp only [dispatchMasked]
    split <;> simp_all
  rw [hfun, selected]

#print axioms witness_selection
#print axioms bf16_tie_diverges_from_dispatch
#print axioms order_preserving_scores_agree
#print axioms masked_scores_select_dispatched

end MixtralAuxTopK
