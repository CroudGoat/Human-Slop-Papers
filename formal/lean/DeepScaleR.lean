import Std

/- # DeepScaleR / verl Batch-Partition Gradient Dependence (verl@b76a6826)
Verdict: IMPLEMENTATION MISMATCH (response-weighted accum != token-weighted mean). -/

namespace DeepScaleR

def jointMean (sumA : Rat) (lenA : Nat) (sumB : Rat) (lenB : Nat) : Rat :=
  (sumA + sumB) / (Nat.cast lenA + Nat.cast lenB)

def splitEqualMean (sumA : Rat) (lenA : Nat) (sumB : Rat) (lenB : Nat) : Rat :=
  (sumA / Nat.cast lenA + sumB / Nat.cast lenB) / 2

def splitTokenWeighted (sumA : Rat) (lenA : Nat) (sumB : Rat) (lenB : Nat) : Rat :=
  let total : Rat := Nat.cast lenA + Nat.cast lenB
  (Nat.cast lenA / total) * (sumA / Nat.cast lenA) +
  (Nat.cast lenB / total) * (sumB / Nat.cast lenB)

def PartitionInvariant : Prop :=
  ∀ (sA : Rat) (lA : Nat) (sB : Rat) (lB : Nat),
    0 < lA → 0 < lB → splitEqualMean sA lA sB lB = jointMean sA lA sB lB

theorem partition_reverses_sign : ¬ PartitionInvariant := by
  intro h
  have h1 := h (-4) 4 2 1 (by omega) (by omega)
  simp only [splitEqualMean, jointMean] at h1
  grind

/-- Corrected theorem: weighting split means by valid token counts recovers joint mean. -/
theorem token_weighted_is_partition_invariant (sA : Rat) (lA : Nat) (sB : Rat) (lB : Nat)
    (hA : 0 < lA) (hB : 0 < lB) :
    splitTokenWeighted sA lA sB lB = jointMean sA lA sB lB := by
  simp only [splitTokenWeighted, jointMean, Rat.div_def]
  have hnA : (Nat.cast lA : Rat) ≠ 0 := by
    intro hz
    have h0 : lA = 0 := by exact_mod_cast hz
    omega
  have hnB : (Nat.cast lB : Rat) ≠ 0 := by
    intro hz
    have h0 : lB = 0 := by exact_mod_cast hz
    omega
  have cancelA : (Nat.cast lA : Rat) * (Nat.cast lA + Nat.cast lB)⁻¹ * (sA * (Nat.cast lA : Rat)⁻¹) =
      sA * (Nat.cast lA + Nat.cast lB)⁻¹ := by
    have heq : (Nat.cast lA : Rat) * (Nat.cast lA + Nat.cast lB)⁻¹ * (sA * (Nat.cast lA : Rat)⁻¹) =
        sA * (Nat.cast lA + Nat.cast lB)⁻¹ * ((Nat.cast lA : Rat) * (Nat.cast lA : Rat)⁻¹) := by grind
    rw [heq, Rat.mul_inv_cancel _ hnA, Rat.mul_one]
  have cancelB : (Nat.cast lB : Rat) * (Nat.cast lA + Nat.cast lB)⁻¹ * (sB * (Nat.cast lB : Rat)⁻¹) =
      sB * (Nat.cast lA + Nat.cast lB)⁻¹ := by
    have heq : (Nat.cast lB : Rat) * (Nat.cast lA + Nat.cast lB)⁻¹ * (sB * (Nat.cast lB : Rat)⁻¹) =
        sB * (Nat.cast lA + Nat.cast lB)⁻¹ * ((Nat.cast lB : Rat) * (Nat.cast lB : Rat)⁻¹) := by grind
    rw [heq, Rat.mul_inv_cancel _ hnB, Rat.mul_one]
  rw [cancelA, cancelB]
  grind

#print axioms partition_reverses_sign
#print axioms token_weighted_is_partition_invariant

end DeepScaleR
