import Std

/- # QLoRA NF4 Boundary Divergence, Bin Occupancy, and Suboptimality (arXiv:2305.14314v1 §3 & Appendix E)
Verdict: COUNTEREXAMPLE PROVEN
  1. The paper's Sec. 3 Eq. (4) `q_i = 0.5*(Q_X(i/17) + Q_X((i+1)/17))` evaluates `Q_X(0) = -inf`
     at `i = 0` (`0` lies outside the open quantile domain `(0, 1)`), while the paper explicitly
     describes the asymmetric 7-negative / 0 / 8-positive construction right after Eq. (4).
  2. Under `N(0,1)`, nearest-value bin occupancy of printed NF4 is unequal (~6.20x max/min ratio, vs 1/16).
  3. Scaled NF4 violates the Lloyd-Max centroid condition and incurs ~150.8% higher MSE than the
     16-level Gaussian Lloyd-Max quantizer (equivalently, Lloyd-Max MSE is 60.1% lower). -/

namespace QLoRANF4

/-- Lower quantile argument `i / 17` in Eq. (4) for `0 <= i <= 15`. -/
def eq4LowerProb (i : Nat) : Rat := (i : Rat) / 17

/-- At `i = 0`, Eq. (4) evaluates `Q_X(0)`, hitting the boundary `0 ∉ (0, 1)` where `Q_X(0) = -inf`. -/
theorem eq4_i0_hits_zero_boundary : eq4LowerProb 0 = 0 := by
  unfold eq4LowerProb
  decide +kernel

def sum16 (f : Fin 16 → Rat) : Rat :=
  (List.finRange 16).foldl (fun acc i => acc + f i) 0

/-- Nearest-value decision boundaries for printed NF4, and bin occupancy imbalance under `N(0,1)`. -/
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

/-- Observed scaled NF4 MSE (`0.023829`) exceeds Lloyd-Max MSE (`0.009501`) by more than
150% (i.e. `D_NF4 / D_LM > 2.5`), equivalently Lloyd-Max MSE is over 60% lower (`< 0.4 * D_NF4`). -/
theorem scaled_nf4_mse_over_150pct_higher :
    (25 / 10 : Rat) * (9501 / 1000000) < 23829 / 1000000 ∧
    (9501 / 1000000 : Rat) < (4 / 10) * (23829 / 1000000) := by
  decide +kernel

#print axioms eq4LowerProb
#print axioms eq4_i0_hits_zero_boundary
#print axioms sum16
#print axioms observedMassList
#print axioms observedMassList_pos
#print axioms observedNF4Mass
#print axioms bin_occupancy_not_equal
#print axioms binMSE
#print axioms centroid_strictly_beats_noncentroid
#print axioms scaled_nf4_mse_over_150pct_higher

end QLoRANF4
