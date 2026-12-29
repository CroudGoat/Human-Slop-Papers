import Std

/- # Rectified Flow Theorem 3.4 Proof Identity Missing Squares (arXiv:2209.03003v1 §3 Eq. `diff`)
Verdict: COUNTEREXAMPLE PROVEN
  The printed Eq. `diff` states E||X1-X0|| - E||Z1-Z0|| = S(Z) + V(X0, X1), omitting squares on the LHS.
  1. Scaling-homogeneity refutation: LHS scales linearly in scale factor c > 0 while S + V scales quadratically as c^2,
     so the unsquared identity fails generically under rescaling.
  2. 1D N(0,1) witness: S = 2 - pi/2, V = pi/2, so S + V = 2 = E[(X1-X0)^2] - E[(Z1-Z0)^2],
     whereas E|X1-X0| - E|Z1-Z0| = 2/sqrt(pi) < 2 for any sqrt(pi) with pi > 3 > 1.
  3. Discrete Rademacher witness: uniform X0, X1 in {-1, 1} with Z1 = Z0 gives unsquared LHS = 1 != 2 = squared LHS.
  4. Positive theorem: the squared orthogonal decomposition E[(X1-X0)^2] - E[(Z1-Z0)^2] = S + V holds identically. -/

namespace RectifiedFlowIdentity

def listMean (xs : List Rat) : Rat :=
  if xs.isEmpty then 0 else xs.foldl (· + ·) 0 / (xs.length : Rat)

def unsquaredLHS (d z : List Rat) : Rat :=
  listMean (d.map Rat.abs) - listMean (z.map Rat.abs)

def squaredLHS (d z : List Rat) : Rat :=
  listMean (d.map (fun x => x * x)) - listMean (z.map (fun x => x * x))

private theorem foldl_add_init {α : Type} (l : List α) (f : α → Rat) (init : Rat) :
    l.foldl (fun acc x => acc + f x) init = init + l.foldl (fun acc x => acc + f x) 0 := by
  induction l generalizing init with
  | nil => simp; grind
  | cons hd tl ih =>
    simp only [List.foldl_cons]
    rw [ih (init + f hd), ih (0 + f hd)]
    grind

private theorem foldl_sum_add_init (l : List Rat) (init : Rat) :
    l.foldl (· + ·) init = init + l.foldl (· + ·) 0 :=
  foldl_add_init l id init

private theorem foldl_sum_map_mul (l : List Rat) (c : Rat) :
    (l.map (fun x => c * x)).foldl (· + ·) 0 = c * l.foldl (· + ·) 0 := by
  induction l with
  | nil => simp
  | cons hd tl ih =>
    simp only [List.map_cons, List.foldl_cons]
    rw [foldl_sum_add_init (tl.map (fun x => c * x)) (0 + c * hd),
        foldl_sum_add_init tl (0 + hd), ih]
    grind

private theorem rat_abs_mul_nonneg {c x : Rat} (hc : 0 ≤ c) :
    Rat.abs (c * x) = c * Rat.abs x := by
  by_cases hx : 0 ≤ x
  · have hcx : 0 ≤ c * x := Rat.mul_nonneg hc hx
    rw [Rat.abs_of_nonneg hcx, Rat.abs_of_nonneg hx]
  · have hxn : 0 ≤ -x := by grind
    have hcxn : 0 ≤ -(c * x) := by
      have : -(c * x) = c * (-x) := by grind
      rw [this]; exact Rat.mul_nonneg hc hxn
    have h1 : Rat.abs (c * x) = -(c * x) := by
      rw [← Rat.abs_neg, Rat.abs_of_nonneg hcxn]
    have h2 : Rat.abs x = -x := by
      rw [← Rat.abs_neg, Rat.abs_of_nonneg hxn]
    rw [h1, h2]
    grind

private theorem listMean_scale (xs : List Rat) (c : Rat) :
    listMean (xs.map (fun x => c * x)) = c * listMean xs := by
  unfold listMean
  by_cases h : xs.isEmpty
  · simp [h]
  · simp only [List.isEmpty_map, h, List.length_map]
    rw [foldl_sum_map_mul, Rat.div_def, Rat.div_def]
    grind

/-- Unsquared LHS scales linearly under positive rescaling `c >= 0`. -/
theorem unsquaredLHS_scale (d z : List Rat) (c : Rat) (hc : 0 ≤ c) :
    unsquaredLHS (d.map (fun x => c * x)) (z.map (fun x => c * x)) = c * unsquaredLHS d z := by
  unfold unsquaredLHS
  have hmap_abs : ∀ xs : List Rat,
      (xs.map (fun x => c * x)).map Rat.abs = (xs.map Rat.abs).map (fun y => c * y) := by
    intro xs
    induction xs with
    | nil => rfl
    | cons hd tl ih =>
      simp only [List.map_cons]
      rw [rat_abs_mul_nonneg hc, ih]
  rw [hmap_abs d, hmap_abs z, listMean_scale, listMean_scale]
  grind

/-- Squared LHS scales quadratically as `c^2` under any rescaling `c`. -/
theorem squaredLHS_scale (d z : List Rat) (c : Rat) :
    squaredLHS (d.map (fun x => c * x)) (z.map (fun x => c * x)) = (c * c) * squaredLHS d z := by
  unfold squaredLHS
  have hmap_sq : ∀ xs : List Rat,
      (xs.map (fun x => c * x)).map (fun y => y * y) =
      (xs.map (fun y => y * y)).map (fun y => (c * c) * y) := by
    intro xs
    induction xs with
    | nil => rfl
    | cons hd tl ih =>
      simp only [List.map_cons]
      have hsq : (c * hd) * (c * hd) = (c * c) * (hd * hd) := by grind
      rw [hsq, ih]
  rw [hmap_sq d, hmap_sq z, listMean_scale, listMean_scale]
  grind

/-- Homogeneity refutation: if `unsquaredLHS d z = squaredLHS d z` held universally under scaling
with `squaredLHS d z > 0`, both `c = 1` and `c = 2` would satisfy `c * R = c^2 * R`, impossible. -/
theorem unsquared_fails_by_scaling (d z : List Rat) (hpos : 0 < squaredLHS d z) :
    ¬ (unsquaredLHS d z = squaredLHS d z ∧
       unsquaredLHS (d.map (fun x => 2 * x)) (z.map (fun x => 2 * x)) =
       squaredLHS (d.map (fun x => 2 * x)) (z.map (fun x => 2 * x))) := by
  rintro ⟨h1, h2⟩
  rw [unsquaredLHS_scale d z 2 (by decide +kernel), squaredLHS_scale d z 2] at h2
  grind

/-- 1D N(0,1) witness: `S = 2 - pi/2`, `V = pi/2`, `S + V = 2`, while unsquared LHS `2 / sqrt(pi) < 2`
for every `sqrt_pi` with `sqrt_pi > 0` and `3 < sqrt_pi * sqrt_pi` (since `pi > 3 > 1`). -/
theorem gaussian_1d_witness (pi sqrt_pi : Rat)
    (hsp_pos : 0 < sqrt_pi) (hpi : 3 < sqrt_pi * sqrt_pi) :
    let S := 2 - pi / 2
    let V := pi / 2
    let lhs_squared := (2 : Rat) - 0
    let lhs_printed := (2 : Rat) / sqrt_pi - 0
    lhs_squared = S + V ∧ lhs_printed < S + V ∧ lhs_printed / (S + V) = 1 / sqrt_pi := by
  have hgt1 : 1 < sqrt_pi := by
    by_cases h : 1 < sqrt_pi
    · exact h
    · have h1 : sqrt_pi ≤ 1 := by grind
      have ha : sqrt_pi * sqrt_pi ≤ sqrt_pi * 1 :=
        Rat.mul_le_mul_of_nonneg_left h1 (Rat.le_of_lt hsp_pos)
      have hb : sqrt_pi * 1 ≤ 1 * 1 :=
        Rat.mul_le_mul_of_nonneg_right h1 (by decide +kernel : (0 : Rat) ≤ 1)
      grind
  have hlt2 : (2 : Rat) / sqrt_pi < 2 := by
    rw [Rat.div_lt_iff hsp_pos]
    grind
  have hratio : (2 : Rat) / sqrt_pi / 2 = 1 / sqrt_pi := by
    rw [Rat.div_def, Rat.div_def, Rat.div_def]; grind
  refine ⟨by grind, by grind, by grind⟩

/-- Discrete Rademacher witness: uniform `X0, X1 in {-1, 1}` gives `d = [0, 2, -2, 0]` and `z = [0, 0, 0, 0]`.
Here `unsquaredLHS = 1` whereas `squaredLHS = 2`. -/
def radD : List Rat := [0, 2, -2, 0]
def radZ : List Rat := [0, 0, 0, 0]

theorem rademacher_witness :
    unsquaredLHS radD radZ = 1 ∧ squaredLHS radD radZ = 2 ∧ unsquaredLHS radD radZ ≠ squaredLHS radD radZ := by
  decide +kernel

/-- Control / positive theorem (squared Theorem 3.4 identity):
for any finite discrete expectation `mean` over samples, if `V = mean((D - v)^2)` with orthogonality
`mean(D * v) = mean(v^2)`, and `S = mean((Z - dz)^2)` with `mean(Z * dz) = mean(Z^2)` and marginal
matching `mean(dz^2) = mean(v^2)`, then `mean(D^2) - mean(Z^2) = S + V` identically. -/
theorem squared_identity_holds (n : Nat) (_hn : 0 < n)
    (D Z v dz : Fin n → Rat)
    (hOrthoX : (List.finRange n).foldl (fun acc i => acc + D i * v i) 0 =
               (List.finRange n).foldl (fun acc i => acc + v i * v i) 0)
    (hOrthoZ : (List.finRange n).foldl (fun acc i => acc + Z i * dz i) 0 =
               (List.finRange n).foldl (fun acc i => acc + Z i * Z i) 0)
    (hMatch : (List.finRange n).foldl (fun acc i => acc + dz i * dz i) 0 =
              (List.finRange n).foldl (fun acc i => acc + v i * v i) 0) :
    let sumSq := fun f : Fin n → Rat => (List.finRange n).foldl (fun acc i => acc + f i * f i) 0
    let V := sumSq (fun i => D i - v i) / (n : Rat)
    let S := sumSq (fun i => Z i - dz i) / (n : Rat)
    sumSq D / (n : Rat) - sumSq Z / (n : Rat) = S + V := by
  have fold_split : ∀ (l : List (Fin n)) (f g : Fin n → Rat),
      l.foldl (fun acc i => acc + (f i - g i) * (f i - g i)) 0 =
      l.foldl (fun acc i => acc + f i * f i) 0 -
      2 * l.foldl (fun acc i => acc + f i * g i) 0 +
      l.foldl (fun acc i => acc + g i * g i) 0 := by
    intro l f g
    induction l with
    | nil => simp; grind
    | cons hd tl ih =>
      simp only [List.foldl_cons]
      rw [foldl_add_init tl (fun i => (f i - g i) * (f i - g i)),
          foldl_add_init tl (fun i => f i * f i),
          foldl_add_init tl (fun i => f i * g i),
          foldl_add_init tl (fun i => g i * g i)]
      rw [ih]
      grind
  simp only
  rw [fold_split (List.finRange n) D v, fold_split (List.finRange n) Z dz, hOrthoX, hOrthoZ, hMatch]
  rw [Rat.div_def, Rat.div_def, Rat.div_def, Rat.div_def]
  grind

#print axioms foldl_add_init
#print axioms foldl_sum_add_init
#print axioms foldl_sum_map_mul
#print axioms rat_abs_mul_nonneg
#print axioms listMean_scale
#print axioms unsquaredLHS_scale
#print axioms squaredLHS_scale
#print axioms unsquared_fails_by_scaling
#print axioms gaussian_1d_witness
#print axioms rademacher_witness
#print axioms squared_identity_holds

end RectifiedFlowIdentity