import Std

/- # LongRoPE Sec. 3.1 NTK Formula Counterexample (arXiv:2402.13753v1 §3.1)
Verdict: COUNTEREXAMPLE PROVEN
  Sec. 3.1's NTK-aware characterization `lambda = s^i` grows exponentially to `8^63` at
  `d = 128, s = 8, i = 63` (and already `64 > 10` at `i = 2`), whereas true NTK-aware base
  scaling `b' = b * s^(d/(d-2))` gives `s^(2i/(d-2))` in `[1, s]` (`[1, 8]`), and LongRoPE's
  own search space cap is `1.25 * s = 10`. -/

namespace LongRoPE

/-- Paper's claimed NTK rescale factor `lambda = s^i`. -/
def longropeNTK (s : Rat) (i : Nat) : Rat := s ^ i

/-- True NTK-aware scaling at endpoints `i = 0` and `i = d/2 - 1` gives `1` and `s`,
whereas for every `s > 1` and `i >= 2`, `longropeNTK s i` strictly exceeds `s`. -/
theorem longrope_ntk_exceeds_true_upper (s : Rat) (hs : 1 < s) (i : Nat) (hi : 2 ≤ i) :
    s < longropeNTK s i := by
  unfold longropeNTK
  have hpow : ∀ k : Nat, 2 ≤ k → s < s ^ k := by
    intro k hk
    induction k with
    | zero => omega
    | succ m ih =>
      cases m with
      | zero => omega
      | succ m' =>
        cases m' with
        | zero =>
          rw [Rat.pow_succ, Rat.pow_succ, Rat.pow_zero, Rat.one_mul]
          have hs0 : 0 < s := by grind
          have h1 := Rat.mul_lt_mul_of_pos_left hs hs0
          rwa [Rat.mul_one] at h1
        | succ m'' =>
          have hm : s < s ^ (m'' + 2) := ih (by omega)
          have hsm0 : 0 < s ^ (m'' + 2) := by grind
          have h1 := Rat.mul_lt_mul_of_pos_left hs hsm0
          rw [Rat.mul_one] at h1
          rw [Rat.pow_succ]
          grind
  exact hpow i hi

/-- At `d = 128, s = 8, i = 2`, `longropeNTK 8 2 = 64` already exceeds both true NTK upper
endpoint `8` and LongRoPE's own search cap `1.25 * s = 10`. -/
theorem longrope_ntk_exceeds_cap_at_i2 :
    (8 : Rat) < longropeNTK 8 2 ∧ (10 : Rat) < longropeNTK 8 2 := by
  decide +kernel

/-- At `d = 128, s = 8, i = 63` (`2*63/(128-2) = 1`), true NTK-aware gives `s^1 = 8`,
while LongRoPE's `s^i` gives `8^63`, exceeding both `8` and the paper's search upper bound `1.25 * s = 10`. -/
theorem longrope_ntk_exceeds_true_and_search_cap :
    (8 : Rat) < longropeNTK 8 63 ∧ (10 : Rat) < longropeNTK 8 63 := by
  decide +kernel

/-- Under true NTK-aware scaling `lambda_i = s^(2i/(d-2))`, the boundary exponents `i = 0` and
`i = d/2 - 1` give `s^0 = 1` and `s^1 = s` (at `d = 128, s = 8`: `1` and `8 <= 10`). -/
theorem true_ntk_endpoint_bounds :
    (8 : Rat) ^ 0 = 1 ∧ (8 : Rat) ^ (2 * 63 / (128 - 2)) = 8 ∧ (8 : Rat) ≤ 10 := by
  decide +kernel

#print axioms longropeNTK
#print axioms longrope_ntk_exceeds_true_upper
#print axioms longrope_ntk_exceeds_cap_at_i2
#print axioms longrope_ntk_exceeds_true_and_search_cap
#print axioms true_ntk_endpoint_bounds

end LongRoPE
