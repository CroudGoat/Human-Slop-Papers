import Std

/- # GAT Eq. (1)-(2) computes STATIC attention (arXiv:1710.10903v3)
Verdict: COUNTEREXAMPLE / KNOWN LIMITATION (proven; Brody et al., ICLR 2022, arXiv:2105.14491).
  GAT Sec. 2.2 Eq. (1)-(2) prints
    e_ij = LeakyReLU(a^T [W h_i || W h_j]) = LeakyReLU(a1.(W h_i) + a2.(W h_j))
  with negative slope 0.2. Writing q_i = a1.(W h_i) and s_j = a2.(W h_j), the score is
  `lru (q_i + s_j)` where `lru` is STRICTLY INCREASING, so the ordering of the scores
  e_ij over keys j equals the ordering of the key scores s_j for EVERY query i.
  The paper's claim that this "implicitely assigns different importances to nodes of a
  same neighborhood" cannot hold: the 2-key dynamic-ranking task (query q1 must rank
  key k1 first while query q2 ranks key k2 first) is unsatisfiable. -/

namespace GATStaticAttention

/-- GAT LeakyReLU with the paper's negative slope 0.2, on Rat. -/
def lru (x : Rat) : Rat := if 0 ≤ x then x else (1 / 5) * x

/-- Non-negative inputs pass through unchanged. -/
theorem lru_of_nonneg (x : Rat) (hx : 0 ≤ x) : lru x = x := by
  unfold lru
  split
  · rfl
  · next hcontra => exact absurd hx hcontra

/-- Negative inputs are scaled by the slope 1/5. -/
theorem lru_of_neg (x : Rat) (hx : ¬0 ≤ x) : lru x = (1 / 5) * x := by
  unfold lru
  split
  · next hcontra => exact absurd hcontra hx
  · rfl

/-- `lru` is strictly increasing on Rat. -/
theorem lru_strict_mono (x y : Rat) (h : x < y) : lru x < lru y := by
  by_cases hx : 0 ≤ x
  · have hy : 0 ≤ y := by grind
    rw [lru_of_nonneg x hx, lru_of_nonneg y hy]
    exact h
  · have hxn : x < 0 := by grind
    by_cases hy : 0 ≤ y
    · rw [lru_of_neg x (by grind), lru_of_nonneg y hy]
      have h53 : (0 : Rat) < 1 / 5 := by decide +kernel
      have hx5 : (1 / 5) * x < 0 := by
        have := Rat.mul_lt_mul_of_pos_left hxn h53
        rw [Rat.mul_zero] at this
        exact this
      grind
    · rw [lru_of_neg x (by grind), lru_of_neg y (by grind)]
      have h53 : (0 : Rat) < 1 / 5 := by decide +kernel
      exact Rat.mul_lt_mul_of_pos_left h h53

/-- Strictly increasing functions reflect order: lru a ≤ lru b implies a ≤ b. -/
theorem lru_order_reflects (a b : Rat) (h : lru a ≤ lru b) : a ≤ b := by
  by_cases hab : a ≤ b
  · exact hab
  · have hlt : b < a := by grind
    have := lru_strict_mono b a hlt
    grind

/-- Static ranking (GATv2 Theorem 1): if key score s1 < s2, then EVERY query q
ranks key 2 above key 1: `lru (q + s1) < lru (q + s2)`. -/
theorem static_ranking_all_queries (q s1 s2 : Rat) (h : s1 < s2) :
    lru (q + s1) < lru (q + s2) :=
  lru_strict_mono (q + s1) (q + s2) (by grind)

/-- Strictly increasing functions reflect strict order: lru a < lru b implies a < b. -/
theorem lru_order_reflects_lt (a b : Rat) (h : lru a < lru b) : a < b := by
  by_cases hab : a < b
  · exact hab
  · have hle : b ≤ a := by grind
    by_cases heq : b = a
    · rw [heq] at h
      grind
    · have := lru_strict_mono b a (by grind)
      grind

/-- The key ranking is identical across ALL queries: for any two queries q, q'
the comparison of e(q, k1) vs e(q, k2) agrees with e(q', k1) vs e(q', k2). -/
theorem ranking_identical_across_queries (q q' s1 s2 : Rat) :
    lru (q + s1) < lru (q + s2) ↔ lru (q' + s1) < lru (q' + s2) := by
  constructor
  · intro h
    have hs : s1 < s2 := by
      have := lru_order_reflects_lt (q + s1) (q + s2) h
      grind
    exact static_ranking_all_queries q' s1 s2 hs
  · intro h
    have hs : s1 < s2 := by
      have := lru_order_reflects_lt (q' + s1) (q' + s2) h
      grind
    exact static_ranking_all_queries q s1 s2 hs

/-- Main impossibility theorem: the 2-key dynamic-ranking task (query q1 ranks key 1
first while query q2 ranks key 2 first) is unsatisfiable for ANY parameters, because
both rankings are governed by the single fixed comparison of the key scores s1, s2. -/
theorem two_key_dynamic_impossible (q1 q2 s1 s2 : Rat) :
    ¬(lru (q1 + s1) > lru (q1 + s2) ∧ lru (q2 + s2) > lru (q2 + s1)) := by
  intro ⟨h1, h2⟩
  have hs1 : s2 < s1 := by
    by_cases hc : s1 < s2
    · exact absurd (static_ranking_all_queries q1 s1 s2 hc) (by grind)
    · by_cases hc2 : s2 < s1
      · exact hc2
      · have heq : s1 = s2 := by
          by_cases hle : s1 ≤ s2
          · grind
          · grind
        grind
  have := static_ranking_all_queries q2 s2 s1 hs1
  grind

/-- Concrete instance (matched to the reproducer): W = I, a1 = a2 = (1,0),
keys k1 = (1,0), k2 = (0,1), queries q1 = k1, q2 = k2 give key scores
s1 = 1 > s2 = 0, so BOTH queries rank k1 first: e(q1,k1)=2 > e(q1,k2)=1 and
e(q2,k1)=1 > e(q2,k2)=0. The task needs q2 to rank k2 first. -/
theorem concrete_instance_static :
    lru (1 + 1) > lru (1 + 0) ∧ lru (0 + 1) > lru (0 + 0) := by
  decide +kernel

/-- Matched control: a trivial DYNAMIC scorer (dot product) solves the 2-key task:
q1.k1 = 1 > q1.k2 = 0 while q2.k2 = 1 > q2.k1 = 0. -/
theorem dynamic_scorer_solves_task :
    (1 : Rat) * 1 + 0 * 0 > 1 * 0 + 0 * 1 ∧ (0 : Rat) * 0 + 1 * 1 > 0 * 1 + 1 * 0 := by
  decide +kernel

#print axioms lru_of_nonneg
#print axioms lru_of_neg
#print axioms lru_strict_mono
#print axioms lru_order_reflects
#print axioms lru_order_reflects_lt
#print axioms static_ranking_all_queries
#print axioms ranking_identical_across_queries
#print axioms two_key_dynamic_impossible
#print axioms concrete_instance_static
#print axioms dynamic_scorer_solves_task

end GATStaticAttention
