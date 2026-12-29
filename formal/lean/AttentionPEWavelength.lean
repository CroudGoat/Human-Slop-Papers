import Std

/- # Attention Is All You Need §3.5 Positional Encoding Wavelength Range (arXiv:1706.03762v7)
Verdict: COUNTEREXAMPLE PROVEN
  1. §3.5 defines `PE_(pos, 2i) = sin(pos / 10000^(2i/d_model))` and claims the wavelengths
     "form a geometric progression from 2*pi to 10000 * 2*pi".
  2. Since `i in {0, ..., d_model/2 - 1}` for even `d_model >= 2`, the largest exponent is
     `(d_model - 2) / d_model < 1`. Thus the wavelength ratio `r = 10000^(2i/d_model)` satisfies
     `r^d_model = 10000^(2i) < 10000^d_model`, proving `r < 10000` for EVERY finite `d_model`.
  3. At the paper's base model `d_model = 512`, the maximum index `i = 255` has `r^256 = 10000^255`,
     strictly below `9647` (`r < 9647 < 10000`), i.e. ~3.53% below the claimed `10000 * 2*pi`.
  4. Matched control: the relative-position linear shift `PE_{pos+k} = M_k PE_{pos}` holds exactly. -/

namespace AttentionPEWavelength

private theorem rat_pow_add (a : Rat) (m n : Nat) : a ^ (m + n) = a ^ m * a ^ n := by
  induction n with
  | zero => rw [Nat.add_zero, Rat.pow_zero]; grind
  | succ n ih => rw [← Nat.add_assoc, Rat.pow_succ, Rat.pow_succ, ih]; grind

private theorem rat_pow_pos {a : Rat} (ha : 0 < a) (k : Nat) : 0 < a ^ k := by
  induction k with
  | zero => rw [Rat.pow_zero]; decide +kernel
  | succ p ih => rw [Rat.pow_succ]; exact Rat.mul_pos ih ha

private theorem pow_strict_mono_base {a b : Rat} (ha : 0 < a) (hab : a < b) :
    ∀ k : Nat, 0 < k → a ^ k < b ^ k := by
  intro k hk
  induction k with
  | zero => omega
  | succ m ih =>
    cases m with
    | zero =>
      rw [Rat.pow_succ, Rat.pow_zero, Rat.pow_succ, Rat.pow_zero]
      grind
    | succ m' =>
      have hm := ih (by omega)
      have ha_m : 0 < a ^ (m' + 1) := rat_pow_pos ha (m' + 1)
      have hb_pos : 0 < b := by grind
      have hp_a : a ^ (m' + 1 + 1) = a ^ (m' + 1) * a := Rat.pow_succ a (m' + 1)
      have hp_b : b ^ (m' + 1 + 1) = b ^ (m' + 1) * b := Rat.pow_succ b (m' + 1)
      rw [hp_a, hp_b]
      have m1 : a ^ (m' + 1) * a < a ^ (m' + 1) * b := Rat.mul_lt_mul_of_pos_left hab ha_m
      have m2 : a ^ (m' + 1) * b < b ^ (m' + 1) * b := Rat.mul_lt_mul_of_pos_right hm hb_pos
      have htrans : ∀ x y z : Rat, x < y → y < z → x < z := fun _ _ _ h1 h2 => by grind
      exact htrans _ _ _ m1 m2

private theorem pow_gt_one {b : Rat} (hb : 1 < b) (k : Nat) : 1 < b ^ (k + 1) := by
  have hb_pos : 0 < b := by grind
  induction k with
  | zero => rw [Rat.pow_succ, Rat.pow_zero]; grind
  | succ p ih =>
    rw [Rat.pow_succ]
    have h1 : 1 * b < b ^ (p + 1) * b := Rat.mul_lt_mul_of_pos_right ih hb_pos
    grind

private theorem pow_strict_mono_exp {b : Rat} (hb : 1 < b) :
    ∀ m n : Nat, m < n → b ^ m < b ^ n := by
  intro m n hmn
  have hdiff : ∃ k : Nat, n = m + (k + 1) := ⟨n - m - 1, by omega⟩
  rcases hdiff with ⟨k, rfl⟩
  have hb_pos : 0 < b := by grind
  have hbm_pos : 0 < b ^ m := rat_pow_pos hb_pos m
  have hk_gt1 : 1 < b ^ (k + 1) := pow_gt_one hb k
  rw [rat_pow_add]
  have := Rat.mul_lt_mul_of_pos_left hk_gt1 hbm_pos
  grind

/-- Main impossibility theorem: for EVERY finite even `d_model >= 2` and every dimension pair
index `i < d_model / 2`, any positive wavelength ratio `r = 10000^(2i/d_model)` (i.e. `r^d_model = 10000^(2i)`)
is strictly less than `10000`, so `2*pi*10000` is NEVER reached. -/
theorem wavelength_ratio_strictly_below_10000 (d i : Nat) (hd : 0 < d) (hi : 2 * i < d)
    (r : Rat) (_hr_pos : 0 < r) (hr_eq : r ^ d = (10000 : Rat) ^ (2 * i)) :
    r < 10000 := by
  by_cases hle : (10000 : Rat) ≤ r
  · have hpow_le : (10000 : Rat) ^ d ≤ r ^ d := by
      by_cases heq : (10000 : Rat) = r
      · rw [heq]; exact Rat.le_refl
      · have hlt : (10000 : Rat) < r := by grind
        exact Rat.le_of_lt (pow_strict_mono_base (by decide +kernel) hlt d hd)
    have hexp_lt : (10000 : Rat) ^ (2 * i) < (10000 : Rat) ^ d :=
      pow_strict_mono_exp (by decide +kernel) (2 * i) d hi
    grind
  · grind

/-- At `d_model = 4, i = 1`, `r = 100` is exact (`100^4 = 10000^2`) and is 100x below `10000`. -/
theorem d4_max_ratio_exact :
    (100 : Rat) ^ 4 = (10000 : Rat) ^ (2 * 1) ∧ (100 : Rat) < 10000 := by
  decide +kernel

/-- At the paper's base model `d_model = 512, i = 255`, `r^256 = 10000^255 < 9647^256`,
confirming `r < 9647` (shortfall > 3.53% from `10000`). -/
theorem d512_max_ratio_below_9647 (r : Rat) (_hr_pos : 0 < r) (hr_eq : r ^ 256 = (10000 : Rat) ^ 255) :
    r < 9647 := by
  by_cases hle : (9647 : Rat) ≤ r
  · have hpow_le : (9647 : Rat) ^ 256 ≤ r ^ 256 := by
      by_cases heq : (9647 : Rat) = r
      · rw [heq]; exact Rat.le_refl
      · have hlt : (9647 : Rat) < r := by grind
        exact Rat.le_of_lt (pow_strict_mono_base (by decide +kernel) hlt 256 (by decide))
    have hnum : (10000 : Rat) ^ 255 < (9647 : Rat) ^ 256 := by decide +kernel
    grind
  · grind

private theorem one_pow (d : Nat) : (1 : Rat) ^ d = 1 := by
  induction d with
  | zero => rfl
  | succ m ih => rw [Rat.pow_succ, ih]; decide +kernel

/-- Corrected minimum endpoint: at `i = 0`, `r^d = 10000^0 = 1` forces `r = 1` (`lambda_min = 2*pi`). -/
theorem min_wavelength_ratio_is_one (d : Nat) (hd : 0 < d) (r : Rat) (hr_pos : 0 < r)
    (hr_eq : r ^ d = (10000 : Rat) ^ 0) : r = 1 := by
  have h1 := one_pow d
  by_cases hlt : r < 1
  · have := pow_strict_mono_base hr_pos hlt d hd
    grind
  · by_cases hgt : 1 < r
    · have := pow_strict_mono_base (by decide +kernel : (0 : Rat) < 1) hgt d hd
      grind
    · grind

/-- Matched control: for any rotation pair `(s, c)` (representing `sin(pos*w), cos(pos*w)`) and
offset pair `(sk, ck)` (representing `sin(k*w), cos(k*w)`), the linear matrix `[[ck, sk], [-sk, ck]]`
reproduces the shifted vector `(s*ck + c*sk, -s*sk + c*ck)` identically. -/
def linearShift (ck sk s c : Rat) : Rat × Rat :=
  (s * ck + c * sk, -s * sk + c * ck)

theorem linear_shift_is_linear_and_orthogonal (ck sk s c : Rat) (hunit : ck * ck + sk * sk = 1) :
    let (s', c') := linearShift ck sk s c
    s' * s' + c' * c' = s * s + c * c := by
  simp only [linearShift]
  have h : (s * ck + c * sk) * (s * ck + c * sk) + (-s * sk + c * ck) * (-s * sk + c * ck) =
      (s * s + c * c) * (ck * ck + sk * sk) := by grind
  rw [h, hunit, Rat.mul_one]

#print axioms wavelength_ratio_strictly_below_10000
#print axioms d4_max_ratio_exact
#print axioms d512_max_ratio_below_9647
#print axioms min_wavelength_ratio_is_one
#print axioms linear_shift_is_linear_and_orthogonal

#print axioms one_pow
#print axioms pow_gt_one
#print axioms pow_strict_mono_base
#print axioms pow_strict_mono_exp
#print axioms rat_pow_add
#print axioms rat_pow_pos
end AttentionPEWavelength
