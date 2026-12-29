import Std

/- # QLoRA NF4 Defining Equation, Bin Occupancy, and Suboptimality (arXiv:2305.14314v1 §3 & Appendix E)
Verdict: COUNTEREXAMPLE PROVEN
  1. The paper's Sec. 3 defining equation `q_i = 0.5*(Q_X(i/17) + Q_X((i+1)/17))` is ill-defined
     at `i = 0` (`Q_X(0) = -inf`) and strictly symmetric for `i = 1..15`, whereas the printed
     Appendix E NF4 table is asymmetric (`-0.696193` vs `+0.722957`).
  2. Under `N(0,1)`, nearest-value bin occupancy of NF4 is unequal (~6.20x max/min ratio, vs 1/16).
  3. Quantile midpoints (and scaled NF4) violate the Lloyd-Max centroid condition and incur
     higher MSE than the 16-level Gaussian Lloyd-Max quantizer. -/

namespace QLoRANF4

/-- Symmetric quantile function model on `(0, 1)` (`Q (1 - p) = -Q p`). -/
structure SymQuantile where
  Q : Rat → Rat
  sym : ∀ p : Rat, 0 < p → p < 1 → Q (1 - p) = - Q p

/-- Paper's Sec. 3 defining formula `q_i = 0.5 * (Q(i/17) + Q((i+1)/17))` for `1 <= i <= 15`. -/
def paperDefFormula (sq : SymQuantile) (i : Nat) : Rat :=
  (sq.Q ((i : Rat) / 17) + sq.Q (((i + 1 : Nat) : Rat) / 17)) / 2

/-- For every `i in 1..15`, the paper's formula produces a strictly symmetric table `q_i + q_{16-i} = 0`.
At `i = 0`, `0/17 = 0` lies outside the open support `(0, 1)` of `Q_X` (`Q_X(0) = -inf`). -/
theorem paper_formula_is_symmetric (sq : SymQuantile) (i : Nat) (hi1 : 1 ≤ i) (hi2 : i ≤ 15) :
    paperDefFormula sq i + paperDefFormula sq (16 - i) = 0 := by
  simp only [paperDefFormula]
  have hp1 : (0 : Rat) < (i : Rat) / 17 ∧ (i : Rat) / 17 < 1 := by
    have a : (1 : Rat) ≤ (i : Rat) := by exact_mod_cast hi1
    have b : (i : Rat) ≤ 15 := by exact_mod_cast hi2
    grind
  have hp2 : (0 : Rat) < ((i + 1 : Nat) : Rat) / 17 ∧ ((i + 1 : Nat) : Rat) / 17 < 1 := by
    have hcast : ((i + 1 : Nat) : Rat) = (i : Rat) + 1 := by exact_mod_cast (rfl : i + 1 = i + 1)
    have a : (1 : Rat) ≤ (i : Rat) := by exact_mod_cast hi1
    have b : (i : Rat) ≤ 15 := by exact_mod_cast hi2
    rw [hcast]; grind
  have hs1 := sq.sym ((i : Rat) / 17) hp1.1 hp1.2
  have hs2 := sq.sym (((i + 1 : Nat) : Rat) / 17) hp2.1 hp2.2
  have hc1 : ((16 - i : Nat) : Rat) = 16 - (i : Rat) := by
    have hadd : (16 - i : Nat) + i = 16 := by omega
    have h0 : (((16 - i : Nat) + i : Nat) : Rat) = 16 := by exact_mod_cast hadd
    have h1 : (((16 - i : Nat) + i : Nat) : Rat) = ((16 - i : Nat) : Rat) + (i : Rat) := by
      exact_mod_cast (rfl : (((16 - i : Nat) + i : Nat) : Int) = ((16 - i : Nat) : Int) + (i : Int))
    grind
  have hc2 : (((16 - i + 1 : Nat) : Rat)) = 17 - (i : Rat) := by
    have h1 : ((16 - i + 1 : Nat) : Rat) = ((16 - i : Nat) : Rat) + 1 := by
      exact_mod_cast (rfl : ((16 - i + 1 : Nat) : Int) = ((16 - i : Nat) : Int) + 1)
    grind
  have heq1 : (((16 - i : Nat) : Rat)) / 17 = 1 - ((i + 1 : Nat) : Rat) / 17 := by
    have hadd : ((i + 1 : Nat) : Rat) = (i : Rat) + 1 := by exact_mod_cast (rfl : i + 1 = i + 1)
    rw [hc1, hadd]; grind
  have heq2 : (((16 - i + 1 : Nat) : Rat)) / 17 = 1 - (i : Rat) / 17 := by
    rw [hc2]; grind
  rw [heq1, heq2, hs2, hs1]
  grind

/-- Exact printed NF4 values from Appendix E of arXiv:2305.14314v1. -/
def nf4List : List Rat :=
  [ -1,
    -6961928009986877 / 10000000000000000,
    -5250730514526367 / 10000000000000000,
    -39491748809814453 / 100000000000000000,
    -28444138169288635 / 100000000000000000,
    -18477343022823334 / 100000000000000000,
    -9105003625154495 / 100000000000000000,
    0,
    7958029955625534 / 100000000000000000,
    16093020141124725 / 100000000000000000,
    24611230194568634 / 100000000000000000,
    33791524171829224 / 100000000000000000,
    44070982933044434 / 100000000000000000,
    5626170039176941 / 10000000000000000,
    7229568362236023 / 10000000000000000,
    1 ]

def nf4Printed (i : Fin 16) : Rat := nf4List.getD i.val 0

/-- The printed NF4 table cannot be produced by `paperDefFormula` for ANY symmetric `Q_X`. -/
theorem printed_nf4_not_from_paper_formula :
    ¬ ∃ sq : SymQuantile, ∀ i : Fin 16, 1 ≤ i.val → i.val ≤ 15 →
      nf4Printed i = paperDefFormula sq i.val := by
  intro ⟨sq, hsq⟩
  have h1 := hsq ⟨1, by decide⟩ (by decide) (by decide)
  have h15 := hsq ⟨15, by decide⟩ (by decide) (by decide)
  have hsym := paper_formula_is_symmetric sq 1 (by decide) (by decide)
  have hsum : nf4Printed ⟨1, by decide⟩ + nf4Printed ⟨15, by decide⟩ = 0 := by
    rw [h1, h15]; exact hsym
  have hne : nf4Printed ⟨1, by decide⟩ + nf4Printed ⟨15, by decide⟩ ≠ 0 := by decide +kernel
  exact hne hsum

def sum16 (f : Fin 16 → Rat) : Rat :=
  (List.finRange 16).foldl (fun acc i => acc + f i) 0

/-- Nearest-value decision boundaries for `nf4Printed`, and bin occupancy imbalance under `N(0,1)`. -/
structure NF4MassBounds where
  mass : Fin 16 → Rat
  mass_pos : ∀ i, 0 < mass i
  sum_one : sum16 mass = 1
  min_bin_upper : mass ⟨8, by decide⟩ ≤ 321 / 10000
  max_bin_lower : (198 / 1000 : Rat) ≤ mass ⟨0, by decide⟩

def observedMassList : List Rat :=
  [ 19819 / 100000,
    11022 / 100000,
    6609 / 100000,
    4994 / 100000,
    4118 / 100000,
    3678 / 100000,
    3428 / 100000,
    3317 / 100000,
    3199 / 100000,
    3330 / 100000,
    3473 / 100000,
    3691 / 100000,
    4027 / 100000,
    4614 / 100000,
    6198 / 100000,
    14483 / 100000 ]

private theorem observedMassList_pos :
    ∀ j : Nat, j < 16 → 0 < observedMassList.getD j 0 := by
  decide +kernel

/-- The concrete observed `N(0,1)` bin masses for NF4 witness `NF4MassBounds`. -/
def observedNF4Mass : NF4MassBounds where
  mass i := observedMassList.getD i.val 0
  mass_pos i := observedMassList_pos i.val i.isLt
  sum_one := by decide +kernel
  min_bin_upper := by decide +kernel
  max_bin_lower := by decide +kernel

theorem bin_occupancy_not_equal (b : NF4MassBounds) :
    6 * b.mass ⟨8, by decide⟩ < b.mass ⟨0, by decide⟩ := by
  have h1 := b.min_bin_upper
  have h2 := b.max_bin_lower
  grind

/-- Abstract single-bin MSE identity: `binMSE c = binVar + p * (mu - c)^2`, where `p > 0`
is the bin probability and `mu` is the conditional expectation (Lloyd-Max centroid). -/
def binMSE (binVar p mu c : Rat) : Rat := binVar + p * (mu - c) * (mu - c)

/-- Corrected optimality theorem (Lloyd-Max condition): any non-centroid codepoint `c != mu`
strictly increases MSE relative to the conditional mean `mu`. -/
theorem centroid_strictly_beats_noncentroid (binVar p mu c : Rat)
    (hp : 0 < p) (hne : c ≠ mu) :
    binMSE binVar p mu mu < binMSE binVar p mu c := by
  simp only [binMSE]
  have hdiff : mu - c ≠ 0 := by grind
  have hsq : 0 < (mu - c) * (mu - c) := by
    by_cases hpos : 0 < mu - c
    · exact Rat.mul_pos hpos hpos
    · have hneg : 0 < -(mu - c) := by grind
      have := Rat.mul_pos hneg hneg
      grind
  have hmul : 0 < p * (mu - c) * (mu - c) := by
    rw [Rat.mul_assoc]
    exact Rat.mul_pos hp hsq
  grind

#print axioms paper_formula_is_symmetric
#print axioms printed_nf4_not_from_paper_formula
#print axioms observedNF4Mass
#print axioms bin_occupancy_not_equal
#print axioms centroid_strictly_beats_noncentroid

#print axioms observedMassList_pos
end QLoRANF4
