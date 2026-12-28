import Std

/- # FP16 Global Gradient Clipping Sum-of-Squares Range Model (arXiv:1211.5063)
Verdict: NUMERIC BOUNDARY MODEL (finite true norm 65,408 has a sum of squares above FP16 max).
Scope: range arithmetic only. It does not identify which PyTorch operation overflowed in the
recorded 1-chunk run, and it makes no prediction about the recorded 4-chunk control. -/

namespace GradientClipping

def fp16Max : Rat := 65504

/-- Largest finite FP32 value, `(2 - 2^-23) * 2^127`. -/
def fp32Max : Rat := (2 ^ 24 - 1) * 2 ^ 104

def sumTo : Nat → (Nat → Rat) → Rat
  | 0, _ => 0
  | n + 1, f => sumTo n f + f n

def sumSq (n : Nat) (x : Nat → Rat) : Rat := sumTo n (fun i => x i * x i)

/-- `N` is the exact L2 norm of the first `n` entries of `x`. -/
def IsNorm (n : Nat) (x : Nat → Rat) (N : Rat) : Prop := 0 ≤ N ∧ N * N = sumSq n x

theorem sumTo_const (n : Nat) (c : Rat) : sumTo n (fun _ => c) = (n : Rat) * c := by
  induction n with
  | zero => simp [sumTo]
  | succ n ih =>
    have hcast : ((n + 1 : Nat) : Rat) = (n : Rat) + 1 := by exact_mod_cast rfl
    rw [sumTo, ih, hcast]; grind

theorem sumTo_le (n : Nat) (f g : Nat → Rat) (h : ∀ i, i < n → f i ≤ g i) :
    sumTo n f ≤ sumTo n g := by
  induction n with
  | zero => simp [sumTo]
  | succ n ih =>
    have h1 := ih (fun i hi => h i (by omega))
    have h2 := h n (by omega)
    simp only [sumTo]; grind

theorem sumTo_mul (n : Nat) (c : Rat) (f : Nat → Rat) :
    sumTo n (fun i => c * f i) = c * sumTo n f := by
  induction n with
  | zero => simp [sumTo]
  | succ n ih => simp only [sumTo, ih]; grind

theorem sq_le_sq {a b : Rat} (ha : 0 ≤ a) (hab : a ≤ b) : a * a ≤ b * b := by
  have h1 := Rat.mul_le_mul_of_nonneg_left hab ha
  have h2 := Rat.mul_le_mul_of_nonneg_right hab (Rat.le_trans ha hab)
  grind

theorem le_of_sq_le_sq {a b : Rat} (hb : 0 ≤ b) (h : a * a ≤ b * b) : a ≤ b := by
  apply Rat.not_lt.mp
  intro hlt
  have h1 := Rat.mul_lt_mul_of_pos_left hlt (by grind : 0 < a)
  have h2 := Rat.mul_le_mul_of_nonneg_right (Rat.le_of_lt hlt) hb
  grind

/-- The constant 4096² tensor of 15.96875 has exact norm 65,408, within FP16 range. -/
theorem true_norm_fits_fp16 :
    IsNorm (4096 * 4096) (fun _ => 1596875 / 100000) 65408 ∧ (65408 : Rat) ≤ fp16Max := by
  refine ⟨⟨by decide +kernel, ?_⟩, by decide +kernel⟩
  rw [sumSq, sumTo_const]; decide +kernel

def SumSqFitsWhenNormFits : Prop :=
  ∀ (n : Nat) (x : Nat → Rat) (N : Rat), IsNorm n x N → N ≤ fp16Max → sumSq n x ≤ fp16Max

theorem sum_sq_exceeds_fp16 : ¬ SumSqFitsWhenNormFits := by
  intro h
  have h1 := h _ _ _ true_norm_fits_fp16.1 true_norm_fits_fp16.2
  rw [← true_norm_fits_fp16.1.2] at h1
  exact absurd h1 (by decide +kernel)

/-- Splitting a constant tensor into `k` equal chunks divides each sum of squares by `k`. -/
theorem chunk_sum_sq (k m : Nat) (c : Rat) (hk : 0 < k) :
    sumSq m (fun _ => c) = sumSq (k * m) (fun _ => c) / (k : Rat) := by
  have hk' : (k : Rat) ≠ 0 := by
    intro h; have : k = 0 := by exact_mod_cast h
    omega
  have hcast : ((k * m : Nat) : Rat) = (k : Rat) * (m : Rat) := by exact_mod_cast rfl
  simp only [sumSq, sumTo_const, hcast]; grind

/-- FP32 has room for the sum of squares of the same tensor. -/
theorem sum_sq_fits_fp32 : sumSq (4096 * 4096) (fun _ => 1596875 / 100000) ≤ fp32Max := by
  rw [← true_norm_fits_fp16.1.2]; decide +kernel

/-- Max-abs-scaled accumulator `sum((x / M)^2)`. -/
def scaledSumSq (n : Nat) (x : Nat → Rat) (M : Rat) : Rat := sumSq n (fun i => x i / M)

/-- Corrected theorem, exactness: rescaling by `M^2` recovers the sum of squares. -/
theorem scaled_sum_sq_exact (n : Nat) (x : Nat → Rat) (M : Rat) (hM : 0 < M) :
    M * M * scaledSumSq n x M = sumSq n x := by
  rw [scaledSumSq, sumSq, ← sumTo_mul, sumSq]
  have hfun : (fun i => M * M * (x i / M * (x i / M))) = fun i => x i * x i := by
    funext i; grind
  rw [hfun]

/-- Corrected theorem, range: the scaled accumulator never exceeds the element count. -/
theorem scaled_sum_sq_bounded (n : Nat) (x : Nat → Rat) (M : Rat) (hM : 0 < M)
    (hx : ∀ i, i < n → -M ≤ x i ∧ x i ≤ M) : scaledSumSq n x M ≤ (n : Rat) := by
  have h : sumSq n x ≤ sumTo n (fun _ => M * M) := by
    apply sumTo_le
    intro i hi
    have ⟨hlo, hhi⟩ := hx i hi
    by_cases h0 : 0 ≤ x i
    · exact sq_le_sq h0 hhi
    · have := sq_le_sq (a := -x i) (b := M) (by grind) (by grind)
      grind
  rw [sumTo_const, ← scaled_sum_sq_exact n x M hM] at h
  apply Rat.not_lt.mp
  intro hlt
  have := Rat.mul_lt_mul_of_pos_left hlt (Rat.mul_pos hM hM)
  grind

/-- Corrected theorem, full norm: `n ≤ R^2` entries bounded by `M` give a norm at most `R * M`. -/
theorem norm_bounded (n : Nat) (x : Nat → Rat) (M N R : Rat) (hM : 0 < M) (hR : 0 ≤ R)
    (hn : (n : Rat) ≤ R * R) (hx : ∀ i, i < n → -M ≤ x i ∧ x i ≤ M) (hN : IsNorm n x N) :
    N ≤ R * M := by
  apply le_of_sq_le_sq (Rat.mul_nonneg hR (Rat.le_of_lt hM))
  rw [hN.2, ← scaled_sum_sq_exact n x M hM]
  have h1 := Rat.le_trans (scaled_sum_sq_bounded n x M hM hx) hn
  have h2 := Rat.mul_le_mul_of_nonneg_left h1 (Rat.le_of_lt (Rat.mul_pos hM hM))
  grind

/-- For any 4096² tensor the scaled accumulator stays within FP32 range. -/
theorem scaled_sum_sq_fits_fp32 (x : Nat → Rat) (M : Rat) (hM : 0 < M)
    (hx : ∀ i, i < 4096 * 4096 → -M ≤ x i ∧ x i ≤ M) :
    scaledSumSq (4096 * 4096) x M ≤ fp32Max :=
  Rat.le_trans (scaled_sum_sq_bounded _ x M hM hx) (by decide +kernel)

#print axioms sumTo_const
#print axioms sumTo_le
#print axioms sumTo_mul
#print axioms sq_le_sq
#print axioms le_of_sq_le_sq
#print axioms true_norm_fits_fp16
#print axioms sum_sq_exceeds_fp16
#print axioms chunk_sum_sq
#print axioms sum_sq_fits_fp32
#print axioms scaled_sum_sq_exact
#print axioms scaled_sum_sq_bounded
#print axioms norm_bounded
#print axioms scaled_sum_sq_fits_fp32

end GradientClipping
