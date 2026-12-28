import Std

/- # Differential Transformer Key-Repetition Order (arXiv:2410.05258)
Verdict: IMPLEMENTATION MISMATCH (flat repeat produces (a,a,b,b) vs paired (a,b,a,b)). -/

namespace DifferentialTransformer

def flatRepeat {α : Type} (xs : List α) (n : Nat) : List α :=
  xs.flatMap (List.replicate n)

def pairedRepeat {α : Type} (xs : List α) (n : Nat) : List α :=
  (List.replicate n xs).flatMap id

def OrdersAlwaysEqual : Prop :=
  ∀ (xs : List Nat) (n : Nat), flatRepeat xs n = pairedRepeat xs n

theorem repeat_order_differs : ¬ OrdersAlwaysEqual := by
  intro h
  have h1 := h [0, 1] 2
  have : [0, 0, 1, 1] = [0, 1, 0, 1] := h1
  simp at this

/-- Corrected theorem: when repeat factor is 1 (kv_heads == q_heads), both orders agree. -/
theorem orders_equal_when_repeat_one {α : Type} (xs : List α) :
    flatRepeat xs 1 = pairedRepeat xs 1 := by
  simp only [flatRepeat, pairedRepeat, List.replicate, List.flatMap_cons, List.flatMap_nil,
    id_eq, List.append_nil]
  induction xs with
  | nil => rfl
  | cons x rest ih =>
    simp only [List.flatMap_cons, List.singleton_append, ih]

#print axioms repeat_order_differs
#print axioms orders_equal_when_repeat_one

end DifferentialTransformer
