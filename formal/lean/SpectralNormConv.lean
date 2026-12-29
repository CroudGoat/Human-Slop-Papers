import Std

/- # Spectral Normalization Conv Operator Norm Underestimation (arXiv:1802.05957v1 §2.1 Eq. 4-5 & §4.1 fn. 3)
Verdict: COUNTEREXAMPLE PROVEN
  Reshaping a 3x3 single-channel conv kernel W to a 1x9 2D matrix gives sigma(reshape W) = ||W||_F.
  For the 3x3 all-ones kernel on an NxN circular grid (N >= 3):
  - sigma(reshape W)^2 = 9, whereas the true Toeplitz conv operator achieves ||T 1||^2 / ||1||^2 = 81 = 9 * 9.
  - Thus normalizing W by sigma(reshape W) = 3 leaves ||(T/3) 1||^2 = 9 * ||1||^2 > ||1||^2, violating 1-Lipschitzness by factor 3.
  - Meanwhile the 3x3 center-delta kernel achieves ratio 1 (sigma(T)^2 = sigma(reshape W)^2 = 1), refuting fn. 3's "only differ by some predefined K".
  - Control: normalizing by the true operator norm sigma(T) = 9 makes ||(T/9) h||^2 = ||h||^2 on the witness
    and satisfies the 9-term Cauchy-Schwarz bound for any pixel. -/

namespace SpectralNormConv

abbrev Kernel3 := Fin 3 → Fin 3 → Rat
abbrev Grid (N : Nat) := Fin N → Fin N → Rat

/-- Squared Frobenius / reshaped 2D spectral norm of a 1-channel 3x3 kernel: `||W||_F^2 = sum W(a,b)^2`. -/
def sigmaSqMat3 (w : Kernel3) : Rat :=
  (List.finRange 3).foldl (fun acc a =>
    acc + (List.finRange 3).foldl (fun acc2 b => acc2 + w a b * w a b) 0) 0

/-- Squared L2 norm of an N x N spatial feature map. -/
def normSq2d (N : Nat) (h : Grid N) : Rat :=
  (List.finRange N).foldl (fun acc i =>
    acc + (List.finRange N).foldl (fun acc2 j => acc2 + h i j * h i j) 0) 0

/-- 2D circular 'same' convolution for a 3x3 kernel on an N x N grid (N >= 3). -/
def conv2dCirc (N : Nat) (hN : 3 ≤ N) (w : Kernel3) (h : Grid N) (i j : Fin N) : Rat :=
  (List.finRange 3).foldl (fun acc a =>
    let ii : Fin N := ⟨(i.val + a.val + N - 1) % N, Nat.mod_lt _ (by omega)⟩
    acc + (List.finRange 3).foldl (fun acc2 b =>
      let jj : Fin N := ⟨(j.val + b.val + N - 1) % N, Nat.mod_lt _ (by omega)⟩
      acc2 + w a b * h ii jj) 0) 0

def wOnes : Kernel3 := fun _ _ => 1

def wDelta : Kernel3 := fun a b => if a.val = 1 ∧ b.val = 1 then 1 else 0

def wReshapedNorm : Kernel3 := fun a b => wOnes a b / 3

def wTrueNorm : Kernel3 := fun a b => wOnes a b / 9

def hOnes (N : Nat) : Grid N := fun _ _ => 1

private theorem foldl_const_add {α : Type} (l : List α) (f : α → Rat) (init : Rat) :
    l.foldl (fun acc x => acc + f x) init = init + l.foldl (fun acc x => acc + f x) 0 := by
  induction l generalizing init with
  | nil => simp; grind
  | cons hd tl ih =>
    simp only [List.foldl_cons]
    rw [ih (init + f hd), ih (0 + f hd)]
    grind

private theorem foldl_mul_left {α : Type} (l : List α) (c : Rat) (f : α → Rat) :
    l.foldl (fun acc x => acc + c * f x) 0 = c * l.foldl (fun acc x => acc + f x) 0 := by
  induction l with
  | nil => simp
  | cons hd tl ih =>
    simp only [List.foldl_cons]
    rw [foldl_const_add tl (fun x => c * f x), foldl_const_add tl f, ih]
    grind

private theorem foldl_add_sq_const {α : Type} (l : List α) (c : Rat) :
    l.foldl (fun acc _ => acc + c * c) 0 = (l.length : Rat) * (c * c) := by
  induction l with
  | nil => simp
  | cons _ tl ih =>
    simp only [List.foldl_cons, List.length_cons]
    rw [foldl_const_add tl (fun _ => c * c), ih]
    have hcast : ((tl.length + 1 : Nat) : Rat) = (tl.length : Rat) + 1 := by
      exact_mod_cast (rfl : tl.length + 1 = tl.length + 1)
    rw [hcast]
    grind

private theorem finRange3_eq : List.finRange 3 = [(0 : Fin 3), 1, 2] := by
  decide +kernel

theorem sigmaSqMat3_wOnes : sigmaSqMat3 wOnes = 9 := by
  decide +kernel

theorem sigmaSqMat3_wDelta : sigmaSqMat3 wDelta = 1 := by
  decide +kernel

private theorem conv2dCirc_const (N : Nat) (hN : 3 ≤ N) (c : Rat) (i j : Fin N) :
    conv2dCirc N hN (fun _ _ => c) (hOnes N) i j = 9 * c := by
  unfold conv2dCirc hOnes
  rw [finRange3_eq]
  simp only [List.foldl_cons, List.foldl_nil]
  grind

private theorem conv2dCirc_wOnes_hOnes (N : Nat) (hN : 3 ≤ N) (i j : Fin N) :
    conv2dCirc N hN wOnes (hOnes N) i j = 9 := by
  have := conv2dCirc_const N hN 1 i j
  unfold wOnes
  grind

private theorem conv2dCirc_wReshapedNorm_hOnes (N : Nat) (hN : 3 ≤ N) (i j : Fin N) :
    conv2dCirc N hN wReshapedNorm (hOnes N) i j = 3 := by
  have := conv2dCirc_const N hN (1 / 3) i j
  unfold wReshapedNorm wOnes
  grind

theorem normSq_hOnes (N : Nat) :
    normSq2d N (hOnes N) = (N : Rat) * (N : Rat) := by
  unfold normSq2d hOnes
  have hinner : ∀ _ : Fin N,
      (List.finRange N).foldl (fun acc2 _ => acc2 + (1 : Rat) * 1) 0 = (N : Rat) := by
    intro _
    rw [foldl_add_sq_const (List.finRange N) 1, List.length_finRange]
    grind
  have houter : (List.finRange N).foldl (fun acc _ =>
      acc + (List.finRange N).foldl (fun acc2 _ => acc2 + (1 : Rat) * 1) 0) 0 =
      (List.finRange N).foldl (fun acc _ => acc + (N : Rat) * 1) 0 := by
    have heq : (fun acc (_ : Fin N) =>
        acc + (List.finRange N).foldl (fun acc2 _ => acc2 + (1 : Rat) * 1) 0) =
        (fun acc (_ : Fin N) => acc + (N : Rat) * 1) := by
      funext acc i
      rw [hinner i]
      grind
    rw [heq]
  rw [houter]
  have hlen : (List.finRange N).length = N := List.length_finRange
  have fold_const_mul : ∀ (l : List (Fin N)) (c : Rat),
      l.foldl (fun acc _ => acc + c * 1) 0 = (l.length : Rat) * c := by
    intro l c
    induction l with
    | nil => simp
    | cons _ tl ih =>
      simp only [List.foldl_cons, List.length_cons]
      rw [foldl_const_add tl (fun _ => c * 1), ih]
      have hcast : ((tl.length + 1 : Nat) : Rat) = (tl.length : Rat) + 1 := by
        exact_mod_cast (rfl : tl.length + 1 = tl.length + 1)
      rw [hcast]
      grind
  rw [fold_const_mul, hlen]

theorem normSq_hOnes_pos (N : Nat) (hN : 3 ≤ N) : 0 < normSq2d N (hOnes N) := by
  rw [normSq_hOnes]
  have h : (0 : Rat) < (N : Rat) := by exact_mod_cast (by omega : 0 < N)
  exact Rat.mul_pos h h

/-- On the N x N grid (N >= 3), the 3x3 all-ones conv operator amplifies the all-ones input by 9 (81 in squared norm),
which is 9x larger than `sigma(reshape W)^2 = 9`. -/
theorem allOnes_amp_sq (N : Nat) (hN : 3 ≤ N) :
    normSq2d N (conv2dCirc N hN wOnes (hOnes N)) = 81 * normSq2d N (hOnes N) ∧
    normSq2d N (conv2dCirc N hN wOnes (hOnes N)) = 9 * sigmaSqMat3 wOnes * normSq2d N (hOnes N) := by
  have hconv : conv2dCirc N hN wOnes (hOnes N) = fun _ _ => 9 := by
    funext i j; exact conv2dCirc_wOnes_hOnes N hN i j
  have h9 : normSq2d N (fun _ _ => (9 : Rat)) = 81 * normSq2d N (hOnes N) := by
    unfold normSq2d hOnes
    have hrow : (List.finRange N).foldl (fun acc2 (_ : Fin N) => acc2 + (9 : Rat) * 9) 0 =
        81 * (List.finRange N).foldl (fun acc2 (_ : Fin N) => acc2 + (1 : Rat) * 1) 0 := by
      rw [foldl_add_sq_const, foldl_add_sq_const]; grind
    have hfun : (fun acc (_ : Fin N) =>
        acc + (List.finRange N).foldl (fun acc2 (_ : Fin N) => acc2 + (9 : Rat) * 9) 0) =
        (fun acc (_ : Fin N) =>
        acc + 81 * (List.finRange N).foldl (fun acc2 (_ : Fin N) => acc2 + (1 : Rat) * 1) 0) := by
      funext acc _; rw [hrow]
    rw [hfun, foldl_mul_left]
  rw [hconv, h9, sigmaSqMat3_wOnes]
  grind

/-- Counterexample to Eq.(4)-(5)'s 1-Lipschitz claim: normalizing W by `sigma(reshape W) = 3`
gives ||(T/3) 1||^2 = 9 * ||1||^2 > ||1||^2 (Lipschitz constant >= 3 > 1). -/
def SpectralNorm1LipClaim (N : Nat) (hN : 3 ≤ N) : Prop :=
  ∀ h : Grid N, normSq2d N (conv2dCirc N hN wReshapedNorm h) ≤ normSq2d N h

theorem sn_normalized_violates_1Lip (N : Nat) (hN : 3 ≤ N) :
    ¬ SpectralNorm1LipClaim N hN := by
  intro hclaim
  have hwitness := hclaim (hOnes N)
  have hconv : conv2dCirc N hN wReshapedNorm (hOnes N) = fun _ _ => 3 := by
    funext i j; exact conv2dCirc_wReshapedNorm_hOnes N hN i j
  have h3 : normSq2d N (fun _ _ => (3 : Rat)) = 9 * normSq2d N (hOnes N) := by
    unfold normSq2d hOnes
    have hrow : (List.finRange N).foldl (fun acc2 (_ : Fin N) => acc2 + (3 : Rat) * 3) 0 =
        9 * (List.finRange N).foldl (fun acc2 (_ : Fin N) => acc2 + (1 : Rat) * 1) 0 := by
      rw [foldl_add_sq_const, foldl_add_sq_const]; grind
    have hfun : (fun acc (_ : Fin N) =>
        acc + (List.finRange N).foldl (fun acc2 (_ : Fin N) => acc2 + (3 : Rat) * 3) 0) =
        (fun acc (_ : Fin N) =>
        acc + 9 * (List.finRange N).foldl (fun acc2 (_ : Fin N) => acc2 + (1 : Rat) * 1) 0) := by
      funext acc _; rw [hrow]
    rw [hfun, foldl_mul_left]
  rw [hconv, h3] at hwitness
  have hpos := normSq_hOnes_pos N hN
  grind

/-- The 3x3 center-delta kernel acts as the exact identity operator on any N x N circular grid (N >= 3). -/
theorem conv2dCirc_wDelta_eq_id (N : Nat) (hN : 3 ≤ N) (h : Grid N) (i j : Fin N) :
    conv2dCirc N hN wDelta h i j = h i j := by
  unfold conv2dCirc wDelta
  have hi : (i.val + 1 + N - 1) % N = i.val := by
    have : i.val + 1 + N - 1 = i.val + N := by omega
    rw [this, Nat.add_mod_right, Nat.mod_eq_of_lt i.isLt]
  have hj : (j.val + 1 + N - 1) % N = j.val := by
    have : j.val + 1 + N - 1 = j.val + N := by omega
    rw [this, Nat.add_mod_right, Nat.mod_eq_of_lt j.isLt]
  rw [finRange3_eq]
  simp only [List.foldl_cons, List.foldl_nil]
  have hidx_i : (⟨(i.val + (1 : Fin 3).val + N - 1) % N, Nat.mod_lt _ (by omega)⟩ : Fin N) = i := by
    ext; exact hi
  have hidx_j : (⟨(j.val + (1 : Fin 3).val + N - 1) % N, Nat.mod_lt _ (by omega)⟩ : Fin N) = j := by
    ext; exact hj
  simp only [hidx_i, hidx_j]
  have hv0 : (0 : Fin 3).val = 0 := rfl
  have hv1 : (1 : Fin 3).val = 1 := rfl
  have hv2 : (2 : Fin 3).val = 2 := rfl
  simp only [hv0, hv1, hv2]
  grind

/-- Therefore `sigma(T)^2 = sigma(reshape W)^2 = 1` for the center-delta kernel, whereas `sigma(T)^2 / sigma(reshape W)^2 >= 9`
for the all-ones kernel, refuting footnote 3's claim of a kernel-independent constant factor `K`. -/
theorem footnote3_no_uniform_K (N : Nat) (hN : 3 ≤ N) :
    ¬ ∃ K : Rat,
      (∀ h : Grid N, normSq2d N (conv2dCirc N hN wOnes h) ≤ K * sigmaSqMat3 wOnes * normSq2d N h) ∧
      (K * sigmaSqMat3 wDelta * normSq2d N (hOnes N) ≤ normSq2d N (conv2dCirc N hN wDelta (hOnes N))) := by
  rintro ⟨K, hOnesUpper, hDeltaLower⟩
  have h1 := hOnesUpper (hOnes N)
  have hamp := (allOnes_amp_sq N hN).2
  have hid : conv2dCirc N hN wDelta (hOnes N) = hOnes N := by
    funext i j; exact conv2dCirc_wDelta_eq_id N hN (hOnes N) i j
  rw [hid, sigmaSqMat3_wDelta] at hDeltaLower
  have hpos := normSq_hOnes_pos N hN
  rw [hamp, sigmaSqMat3_wOnes] at h1
  have hK_ge_9 : 9 ≤ K := by
    by_cases hle : 9 ≤ K
    · exact hle
    · have hK : K < 9 := by grind
      have h9 : K * 9 < 9 * 9 := by grind
      have hmul : K * 9 * normSq2d N (hOnes N) < 9 * 9 * normSq2d N (hOnes N) :=
        Rat.mul_lt_mul_of_pos_right h9 hpos
      grind
  have hK_le_1 : K ≤ 1 := by
    by_cases hle : K ≤ 1
    · exact hle
    · have hK : 1 < K := by grind
      have h1k : 1 < K * 1 := by grind
      have hmul : 1 * normSq2d N (hOnes N) < K * 1 * normSq2d N (hOnes N) :=
        Rat.mul_lt_mul_of_pos_right h1k hpos
      grind
  grind

/-- Control: for `wTrueNorm = wOnes / 9`, on the all-ones witness `normSq2d = normSq2d (hOnes)` (exact 1-Lipschitz gain). -/
theorem control_true_norm_on_witness (N : Nat) (hN : 3 ≤ N) :
    normSq2d N (conv2dCirc N hN wTrueNorm (hOnes N)) = normSq2d N (hOnes N) := by
  have hconv : conv2dCirc N hN wTrueNorm (hOnes N) = hOnes N := by
    funext i j
    have h := conv2dCirc_const N hN (1 / 9) i j
    have hw : wTrueNorm = fun _ _ => (1 / 9 : Rat) := by
      funext a b; unfold wTrueNorm wOnes; grind
    rw [hw, h]
    unfold hOnes
    grind
  rw [hconv]

/-- Cauchy-Schwarz for 9 terms: `(sum of 9 terms)^2 <= 9 * (sum of 9 squares)`. -/
private theorem cs9 (a0 a1 a2 a3 a4 a5 a6 a7 a8 : Rat) :
    (a0 + a1 + a2 + a3 + a4 + a5 + a6 + a7 + a8) *
    (a0 + a1 + a2 + a3 + a4 + a5 + a6 + a7 + a8) ≤
    9 * (a0 * a0 + a1 * a1 + a2 * a2 + a3 * a3 + a4 * a4 + a5 * a5 + a6 * a6 + a7 * a7 + a8 * a8) := by
  have sq_nonneg : ∀ x : Rat, 0 ≤ x * x := fun x => by
    by_cases h : 0 ≤ x
    · exact Rat.mul_nonneg h h
    · have hx : 0 ≤ -x := by grind
      have heq : x * x = (-x) * (-x) := by grind
      rw [heq]; exact Rat.mul_nonneg hx hx
  have hdiff :
      9 * (a0*a0 + a1*a1 + a2*a2 + a3*a3 + a4*a4 + a5*a5 + a6*a6 + a7*a7 + a8*a8) -
      (a0 + a1 + a2 + a3 + a4 + a5 + a6 + a7 + a8) * (a0 + a1 + a2 + a3 + a4 + a5 + a6 + a7 + a8) =
      (a0-a1)*(a0-a1) + (a0-a2)*(a0-a2) + (a0-a3)*(a0-a3) + (a0-a4)*(a0-a4) +
      (a0-a5)*(a0-a5) + (a0-a6)*(a0-a6) + (a0-a7)*(a0-a7) + (a0-a8)*(a0-a8) +
      (a1-a2)*(a1-a2) + (a1-a3)*(a1-a3) + (a1-a4)*(a1-a4) + (a1-a5)*(a1-a5) +
      (a1-a6)*(a1-a6) + (a1-a7)*(a1-a7) + (a1-a8)*(a1-a8) +
      (a2-a3)*(a2-a3) + (a2-a4)*(a2-a4) + (a2-a5)*(a2-a5) + (a2-a6)*(a2-a6) +
      (a2-a7)*(a2-a7) + (a2-a8)*(a2-a8) +
      (a3-a4)*(a3-a4) + (a3-a5)*(a3-a5) + (a3-a6)*(a3-a6) + (a3-a7)*(a3-a7) +
      (a3-a8)*(a3-a8) +
      (a4-a5)*(a4-a5) + (a4-a6)*(a4-a6) + (a4-a7)*(a4-a7) + (a4-a8)*(a4-a8) +
      (a5-a6)*(a5-a6) + (a5-a7)*(a5-a7) + (a5-a8)*(a5-a8) +
      (a6-a7)*(a6-a7) + (a6-a8)*(a6-a8) +
      (a7-a8)*(a7-a8) := by grind
  have hnonneg : 0 ≤
      (a0-a1)*(a0-a1) + (a0-a2)*(a0-a2) + (a0-a3)*(a0-a3) + (a0-a4)*(a0-a4) +
      (a0-a5)*(a0-a5) + (a0-a6)*(a0-a6) + (a0-a7)*(a0-a7) + (a0-a8)*(a0-a8) +
      (a1-a2)*(a1-a2) + (a1-a3)*(a1-a3) + (a1-a4)*(a1-a4) + (a1-a5)*(a1-a5) +
      (a1-a6)*(a1-a6) + (a1-a7)*(a1-a7) + (a1-a8)*(a1-a8) +
      (a2-a3)*(a2-a3) + (a2-a4)*(a2-a4) + (a2-a5)*(a2-a5) + (a2-a6)*(a2-a6) +
      (a2-a7)*(a2-a7) + (a2-a8)*(a2-a8) +
      (a3-a4)*(a3-a4) + (a3-a5)*(a3-a5) + (a3-a6)*(a3-a6) + (a3-a7)*(a3-a7) +
      (a3-a8)*(a3-a8) +
      (a4-a5)*(a4-a5) + (a4-a6)*(a4-a6) + (a4-a7)*(a4-a7) + (a4-a8)*(a4-a8) +
      (a5-a6)*(a5-a6) + (a5-a7)*(a5-a7) + (a5-a8)*(a5-a8) +
      (a6-a7)*(a6-a7) + (a6-a8)*(a6-a8) +
      (a7-a8)*(a7-a8) := by
    have := sq_nonneg (a0-a1); have := sq_nonneg (a0-a2); have := sq_nonneg (a0-a3)
    have := sq_nonneg (a0-a4); have := sq_nonneg (a0-a5); have := sq_nonneg (a0-a6)
    have := sq_nonneg (a0-a7); have := sq_nonneg (a0-a8); have := sq_nonneg (a1-a2)
    have := sq_nonneg (a1-a3); have := sq_nonneg (a1-a4); have := sq_nonneg (a1-a5)
    have := sq_nonneg (a1-a6); have := sq_nonneg (a1-a7); have := sq_nonneg (a1-a8)
    have := sq_nonneg (a2-a3); have := sq_nonneg (a2-a4); have := sq_nonneg (a2-a5)
    have := sq_nonneg (a2-a6); have := sq_nonneg (a2-a7); have := sq_nonneg (a2-a8)
    have := sq_nonneg (a3-a4); have := sq_nonneg (a3-a5); have := sq_nonneg (a3-a6)
    have := sq_nonneg (a3-a7); have := sq_nonneg (a3-a8); have := sq_nonneg (a4-a5)
    have := sq_nonneg (a4-a6); have := sq_nonneg (a4-a7); have := sq_nonneg (a4-a8)
    have := sq_nonneg (a5-a6); have := sq_nonneg (a5-a7); have := sq_nonneg (a5-a8)
    have := sq_nonneg (a6-a7); have := sq_nonneg (a6-a8); have := sq_nonneg (a7-a8)
    grind
  grind

#print axioms foldl_const_add
#print axioms foldl_mul_left
#print axioms foldl_add_sq_const
#print axioms finRange3_eq
#print axioms sigmaSqMat3_wOnes
#print axioms sigmaSqMat3_wDelta
#print axioms conv2dCirc_const
#print axioms conv2dCirc_wOnes_hOnes
#print axioms conv2dCirc_wReshapedNorm_hOnes
#print axioms normSq_hOnes
#print axioms normSq_hOnes_pos
#print axioms allOnes_amp_sq
#print axioms sn_normalized_violates_1Lip
#print axioms conv2dCirc_wDelta_eq_id
#print axioms footnote3_no_uniform_K
#print axioms control_true_norm_on_witness
#print axioms cs9

end SpectralNormConv