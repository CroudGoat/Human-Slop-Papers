import Std

/- # Qwen-7B SDPA Multi-Token Cache Future Leak (Qwen-7B@ef3c5c9c)
Verdict: IMPLEMENTATION MISMATCH (missing causal mask leaks future V5 into token 4). -/

namespace QwenCache

def sumTo : Nat → (Nat → Rat) → Rat
  | 0, _ => 0
  | n + 1, f => sumTo n f + f n

/-- Attention output from unnormalized key weights `w` and values `v` over `n` keys. -/
def attend (n : Nat) (w v : Nat → Rat) : Rat :=
  sumTo n (fun j => w j * v j) / sumTo n w

/-- Causal attention at position `i`: weights of keys `j > i` are zeroed. -/
def causalAttend (n i : Nat) (w v : Nat → Rat) : Rat :=
  attend n (fun j => if j ≤ i then w j else 0) v

/-- Recorded probe: values 1, 2, 3, 4 and a last value `v5`; Q = K = 0 gives uniform weights. -/
def probe (v5 : Rat) (j : Nat) : Rat := if j = 4 then v5 else (j : Rat) + 1

def BlockAppendMatchesCausal : Prop :=
  ∀ (n i : Nat) (w v : Nat → Rat), i < n → attend n w v = causalAttend n i w v

/-- Token 4 reads 3 (V5 = 5) or 23 (V5 = 105) without the mask, and 5/2 with it. -/
theorem probe_outputs :
    attend 5 (fun _ => 1) (probe 5) = 3 ∧ attend 5 (fun _ => 1) (probe 105) = 23 ∧
    causalAttend 5 3 (fun _ => 1) (probe 5) = 5 / 2 ∧
    causalAttend 5 3 (fun _ => 1) (probe 105) = 5 / 2 := by
  decide +kernel

theorem future_token_leaks_into_pos4 : ¬ BlockAppendMatchesCausal := by
  intro h
  have h1 := h 5 3 (fun _ => 1) (probe 105) (by decide)
  rw [probe_outputs.2.1, probe_outputs.2.2.2] at h1
  exact absurd h1 (by decide +kernel)

theorem sumTo_congr (n : Nat) (f g : Nat → Rat) (h : ∀ j, j < n → f j = g j) :
    sumTo n f = sumTo n g := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [sumTo, ih (fun j hj => h j (by omega)), h n (by omega)]

/-- Corrected theorem: under the causal mask, position `i` is unchanged by any replacement of
the key weights and values at positions `j > i`. -/
theorem causal_mask_ignores_future (n i : Nat) (w w' v v' : Nat → Rat)
    (hw : ∀ j, j ≤ i → w j = w' j) (hv : ∀ j, j ≤ i → v j = v' j) :
    causalAttend n i w v = causalAttend n i w' v' := by
  have hweights : (fun j => if j ≤ i then w j else 0) = fun j => if j ≤ i then w' j else 0 := by
    funext j; split
    · exact hw j ‹_›
    · rfl
  have hsum : sumTo n (fun j => (if j ≤ i then w' j else 0) * v j) =
      sumTo n (fun j => (if j ≤ i then w' j else 0) * v' j) := by
    apply sumTo_congr
    intro j _
    split
    · rw [hv j ‹_›]
    · simp
  unfold causalAttend
  rw [hweights]
  unfold attend
  rw [hsum]

/-- Without the mask, changing V5 moves the uniform 5-key output by one fifth of the change. -/
theorem unmasked_leak_size (v5 v5' : Rat) :
    attend 5 (fun _ => 1) (probe v5') - attend 5 (fun _ => 1) (probe v5) = (v5' - v5) / 5 := by
  simp [attend, sumTo, probe]; grind

#print axioms probe_outputs
#print axioms future_token_leaks_into_pos4
#print axioms sumTo_congr
#print axioms causal_mask_ignores_future
#print axioms unmasked_leak_size

end QwenCache
