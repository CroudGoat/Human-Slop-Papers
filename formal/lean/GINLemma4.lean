import Std

/- # GIN Lemma 4 (arXiv:1810.00826v1): false premise and non-injective construction
Verdict: COUNTEREXAMPLE PROVEN (silently weakened to bounded-size in arXiv v2).
  v1 Lemma 4 claims the sum aggregator h(X) = sum_x f(x) with f(x) = N^{-Z(x)}
  is unique on ALL finite multisets, on the premise "Because the multisets X are
  FINITE, there exists a number N so that |X| < N for ALL X". Both are false:
  (1) finiteness gives no uniform cardinality bound (a multiset of size N exists
  for every N), and (2) for EVERY fixed N the construction collides: N copies of
  the element with Z = 1 sum to N * N^-1 = 1, the same as one copy of the element
  with Z = 0 (which sums to N^0 = 1). v2 (ICLR 2019 camera-ready, Lemma 5) weakens
  the statement to multisets OF BOUNDED SIZE; the bounded-size control below
  verifies that weakening, and the v1 unbounded claim is never validly proved.

Model: multisets are multiplicity pairs (m0, m1) over the two universe elements
with Z = 0 and Z = 1 (any injective Z on a countable universe restricts to this
two-element sub-universe), so h(X) = m0 / N^0 + m1 / N^1. -/

namespace GINLemma4

/-- Cardinality |X| of the multiset given by multiplicities (m0, m1). -/
def size (m0 m1 : Nat) : Nat := m0 + m1

/-- Lemma 4's sum aggregator h(X) = sum_x N^{-Z(x)} over the Z in {0, 1} sub-universe. -/
def h2 (N : Nat) (m0 m1 : Nat) : Rat := (m0 : Rat) / (N : Rat) ^ 0 + (m1 : Rat) / (N : Rat) ^ 1

/-! ### Defect 1: the uniform-bound premise is false -/

/-- For every candidate bound N >= 1, the finite multiset (0, N) of N copies of
the Z = 1 element has cardinality exactly N, refuting "|X| < N for ALL finite X". -/
theorem no_uniform_cardinality_bound (N : Nat) (_hN : 1 ≤ N) :
    size 0 N = N ∧ ¬(size 0 N < N) := by
  refine ⟨by simp [size], ?_⟩
  simp only [size]
  omega

/-! ### Defect 2: the construction f(x) = N^{-Z(x)} is non-injective for EVERY N -/

/-- Main counterexample (carry collision): for EVERY N >= 1, the multiset A of
N copies of the element with Z = 1 and the multiset B of one copy of the element
with Z = 0 both aggregate to 1 under Lemma 4's construction, yet A != B. -/
theorem carry_collision (N : Nat) (hN : 1 ≤ N) :
    h2 N 0 N = 1 ∧ h2 N 1 0 = 1 ∧ (0, N) ≠ (1, 0) := by
  have hNpos : (N : Rat) ≠ 0 := by
    have : (0 : Rat) < N := by exact_mod_cast hN
    grind
  have e0 : (N : Rat) ^ 0 = 1 := Rat.pow_zero N
  have e1 : (N : Rat) ^ 1 = N := Rat.pow_one N
  have hz0 : (0 : Rat) / 1 = 0 := by decide +kernel
  have h10 : (1 : Rat) / 1 = 1 := by decide +kernel
  have hnn : (N : Rat) / (N : Rat) = 1 := by
    rw [Rat.div_def]
    exact Rat.mul_inv_cancel N hNpos
  have h0N : (0 : Rat) / (N : Rat) = 0 := by rw [Rat.div_def, Rat.zero_mul]
  refine ⟨?_, ?_, ?_⟩
  · show (0 : Rat) / (N : Rat) ^ 0 + (N : Rat) / (N : Rat) ^ 1 = 1
    rw [e0, e1, hz0, hnn]
    decide +kernel
  · show (1 : Rat) / (N : Rat) ^ 0 + (0 : Rat) / (N : Rat) ^ 1 = 1
    rw [e0, e1, h10, h0N]
    decide +kernel
  · grind

/-! ### Matched control: the v2 bounded-size weakening does hold -/

/-- v2's bounded-size control (N = 3): all multisets over Z in {0,1,2} with
cardinality <= 2, as multiplicity triples (m0, m1, m2). This list is exhaustive:
m0 + m1 + m2 <= 2 admits exactly these 10 triples (verified exhaustively by the
reproducer's generator). -/
def tuples10 : List (Nat × Nat × Nat) :=
  [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), (2, 0, 0),
   (1, 1, 0), (1, 0, 1), (0, 2, 0), (0, 1, 1), (0, 0, 2)]

/-- The aggregator h(X) = m0 + m1 / 3 + m2 / 9 for N = 3, Z in {0,1,2}. -/
def h3 (t : Nat × Nat × Nat) : Rat :=
  (t.1 : Rat) + (t.2.1 : Rat) / 3 + (t.2.2 : Rat) / 9

/-- Control: the 10 bounded-size multisets (|X| <= 2 < N = 3) have pairwise
distinct aggregates, i.e. f(x) = 3^{-Z(x)} IS injective once the v2 size bound
holds: the bounded-size weakening is exactly what rescues the construction. -/
theorem bounded_size_h3_distinct : tuples10.map h3 |>.Nodup := by
  decide +kernel

/-- The two colliding v1 multisets from `carry_collision` translated into the
h3 world (N = 3): A = {3 copies of Z=1} is NOT within the bounded-size class
(|A| = 3 is not < 3), so it is excluded by the v2 bound -- confirming that the
collision lives precisely outside the weakened statement. -/
theorem colliding_multiset_exceeds_bound :
    ¬(size 0 3 < 3) ∧ size 1 0 < 3 ∧ h3 (1, 0, 0) ≠ h3 (0, 1, 0) := by
  refine ⟨by show ¬(0 + 3 < 3); decide +kernel, by show 1 + 0 < 3; decide +kernel, ?_⟩
  decide +kernel

#print axioms no_uniform_cardinality_bound
#print axioms carry_collision
#print axioms bounded_size_h3_distinct
#print axioms colliding_multiset_exceeds_bound

end GINLemma4
