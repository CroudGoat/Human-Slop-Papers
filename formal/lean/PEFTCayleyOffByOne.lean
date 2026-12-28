import Std

/- # PEFT OFT/PSoft Cayley-Neumann Expansion Off-By-One (peft@ffbece50)
Verdict: IMPLEMENTATION MISMATCH (`range(3, t-1)` evaluates the (t-1)-term product instead of the
t-term product). -/

namespace PEFTCayleyOffByOne

/-- Loop body `pow = pow @ Q; R += 2 pow`, run `n` times, then the final `R += pow @ Q`. -/
def loop {α : Type} [Add α] [Mul α] (q : α) : Nat → α → α → α
  | 0, pow, r => r + pow * q
  | n + 1, pow, r => loop q n (pow * q) (r + (pow * q + pow * q))

/-- PEFT code for `t ≥ 3`, with the loop range ending at `stop`. -/
def cayleyCode {α : Type} [Add α] [Mul α] (one q : α) (stop : Nat) : α :=
  loop q (stop - 3) (q * q) (one + (q + q) + (q * q + q * q))

def buggyCayley {α : Type} [Add α] [Mul α] (one q : α) (t : Nat) : α := cayleyCode one q (t - 1)
def fixedCayley {α : Type} [Add α] [Mul α] (one q : α) (t : Nat) : α := cayleyCode one q t

/-- `geom one q n = I + Q + ... + Q^n`. -/
def geom {α : Type} [Add α] [Mul α] (one q : α) : Nat → α
  | 0 => one
  | n + 1 => one + q * geom one q n

/-- Intended value for `t ≥ 1` terms: `(I + Q)(I + Q + ... + Q^(t-1))`. -/
def exactCayley {α : Type} [Add α] [Mul α] (one q : α) (t : Nat) : α :=
  (one + q) * geom one q (t - 1)

/-- At `t = 5` the code returns the 4-term product, short by `q^4 + q^5`. -/
theorem t5_polynomials (q : Rat) :
    buggyCayley 1 q 5 = 1 + 2 * q + 2 * q^2 + 2 * q^3 + q^4 ∧
    exactCayley 1 q 5 = 1 + 2 * q + 2 * q^2 + 2 * q^3 + 2 * q^4 + q^5 ∧
    exactCayley 1 q 5 - buggyCayley 1 q 5 = q^4 + q^5 := by
  simp only [buggyCayley, exactCayley, cayleyCode, loop, geom]
  grind

theorem geom_step (q : Rat) (n : Nat) : geom 1 q (n + 1) = geom 1 q n + q ^ (n + 1) := by
  induction n with
  | zero => simp only [geom]; grind
  | succ n ih =>
    have h : geom 1 q (n + 2) = 1 + q * geom 1 q (n + 1) := rfl
    have h' : geom 1 q (n + 1) = 1 + q * geom 1 q n := rfl
    rw [h, ih]
    have hp : q ^ (n + 2) = q * q ^ (n + 1) := by rw [Rat.pow_succ, Rat.mul_comm]
    rw [hp]; grind

theorem loop_closed_form (q : Rat) (n m : Nat) :
    loop q n (q ^ (m + 1)) ((1 + q) * geom 1 q m + q ^ (m + 1)) =
      (1 + q) * geom 1 q (m + n + 1) := by
  induction n generalizing m with
  | zero => rw [loop, Nat.add_zero, geom_step]; grind
  | succ n ih =>
    have hidx : m + (n + 1) + 1 = (m + 1) + n + 1 := by omega
    have hpow : q ^ (m + 1) * q = q ^ (m + 1 + 1) := (Rat.pow_succ ..).symm
    rw [loop, hidx, ← ih (m + 1), hpow, geom_step, ← hpow]
    congr 1; grind

/-- Corrected theorem: `range(3, t)` gives the intended product for every `t ≥ 3`. -/
theorem fixed_matches_exact (q : Rat) (t : Nat) (ht : 3 ≤ t) :
    fixedCayley 1 q t = exactCayley 1 q t := by
  have h := loop_closed_form q (t - 3) 1
  have hidx : 1 + (t - 3) + 1 = t - 1 := by omega
  rw [hidx] at h
  rw [fixedCayley, exactCayley, cayleyCode, ← h]
  have h2 : q ^ (1 + 1) = q * q := by grind
  rw [h2]; congr 1; simp only [geom]; grind

/-- For every `t ≥ 4` the code returns the product for `t - 1`. -/
theorem buggy_is_previous_order (q : Rat) (t : Nat) (ht : 4 ≤ t) :
    buggyCayley 1 q t = exactCayley 1 q (t - 1) :=
  fixed_matches_exact q (t - 1) (by omega)

/-- `t = 3` and `t = 4` give the same output. -/
theorem t3_eq_t4 (q : Rat) : buggyCayley 1 q 3 = buggyCayley 1 q 4 := rfl

def BuggyMatchesExact : Prop := ∀ (q : Rat) (t : Nat), 3 ≤ t → buggyCayley 1 q t = exactCayley 1 q t

theorem off_by_one_at_t5 : ¬ BuggyMatchesExact := by
  intro h
  exact absurd (h (1/10) 5 (by decide)) (by decide +kernel)

/-- 2x2 rational matrices, enough for a nonzero skew-symmetric example. -/
structure Mat2 where
  a : Rat
  b : Rat
  c : Rat
  d : Rat
  deriving DecidableEq

instance : Add Mat2 := ⟨fun x y => ⟨x.a + y.a, x.b + y.b, x.c + y.c, x.d + y.d⟩⟩
instance : Mul Mat2 := ⟨fun x y =>
  ⟨x.a * y.a + x.b * y.c, x.a * y.b + x.b * y.d, x.c * y.a + x.d * y.c, x.c * y.b + x.d * y.d⟩⟩

def identity : Mat2 := ⟨1, 0, 0, 1⟩
def skew : Mat2 := ⟨0, 1/10, -1/10, 0⟩

/-- On a skew matrix the `t = 5` code differs from the 5-term product; the fixed range does not. -/
theorem skew_matrix_t5 :
    buggyCayley identity skew 5 ≠ exactCayley identity skew 5 ∧
    buggyCayley identity skew 5 = exactCayley identity skew 4 ∧
    fixedCayley identity skew 5 = exactCayley identity skew 5 := by
  decide +kernel

#print axioms t5_polynomials
#print axioms geom_step
#print axioms loop_closed_form
#print axioms fixed_matches_exact
#print axioms buggy_is_previous_order
#print axioms t3_eq_t4
#print axioms off_by_one_at_t5
#print axioms skew_matrix_t5

end PEFTCayleyOffByOne
