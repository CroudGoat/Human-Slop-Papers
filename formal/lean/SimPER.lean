import Std

/- # SimPER (arXiv:2502.00883v4) Theorem 3.1, Eq.(28)/(32), Appendix A
Verdict: COUNTEREXAMPLE PROVEN (minimizing L_SimPER does not minimize
TV(pi_chosen, pi_theta): the unique loss minimizer is the point mass on a
chosen token, with TV = 1/2 while the minimum TV is 0). -/

namespace SimPER

/-- Distribution over three outcomes {a, b, c}. -/
structure Dist3 where
  a : Rat
  b : Rat
  c : Rat
  nonneg : 0 ≤ a ∧ 0 ≤ b ∧ 0 ≤ c
  sum : a + b + c = 1

/-- Chosen-response distribution (1/2, 1/2, 0). -/
def piCh : Dist3 where
  a := 1/2
  b := 1/2
  c := 0
  nonneg := by decide +kernel
  sum := by decide +kernel

/-- Rejected-response distribution (1/3, 0, 2/3). -/
def piRj : Dist3 where
  a := 1/3
  b := 0
  c := 2/3
  nonneg := by decide +kernel
  sum := by decide +kernel

/-- Point mass on the chosen token b. -/
def deltaB : Dist3 where
  a := 0
  b := 1
  c := 0
  nonneg := by decide +kernel
  sum := by decide +kernel

/-- Point mass on the winner a. -/
def deltaA : Dist3 where
  a := 1
  b := 0
  c := 0
  nonneg := by decide +kernel
  sum := by decide +kernel

/-- SimPER loss (single-token responses, length normalization removed as the
paper's own analysis does): L(d) = -sum pi_ch·d + sum pi_rj·d. -/
def L (d : Dist3) : Rat :=
  -(piCh.a * d.a + piCh.b * d.b + piCh.c * d.c)
    + (piRj.a * d.a + piRj.b * d.b + piRj.c * d.c)

/-- The loss is linear with coefficients (pi_rj - pi_ch) = (-1/6, -1/2, 2/3). -/
theorem L_eq (d : Dist3) :
    L d = (-1/6) * d.a + (-1/2) * d.b + (2/3) * d.c := by
  unfold L piCh piRj
  grind

/-- Key identity: `L d + 1/2 = (1/3) a + (7/6) c >= 0` on the simplex. -/
theorem L_plus_half (d : Dist3) :
    L d + 1/2 = (1/3) * d.a + (7/6) * d.c := by
  have hsum := d.sum
  rw [L_eq]
  grind

theorem L_deltaB : L deltaB = -1/2 := by
  rw [L_eq]
  unfold deltaB
  decide +kernel

/-- delta_b is a global minimizer of L_SimPER: `L d >= -1/2` for every d. -/
theorem L_min (d : Dist3) : -1/2 ≤ L d := by
  have h := L_plus_half d
  have ⟨h1, h2, h3⟩ := d.nonneg
  grind

/-- The minimizer is unique: `L d = -1/2` forces `a = 0`, `c = 0`, hence the
point mass on b. -/
theorem argmin_unique (d : Dist3) (h : L d = -1/2) : d = deltaB := by
  obtain ⟨a, b, c, hn, hs⟩ := d
  have h2 : (1/3) * a + (7/6) * c = 0 := by
    have hL := L_plus_half ⟨a, b, c, hn, hs⟩
    rw [h] at hL
    grind
  have ha : a = 0 := by grind
  have hc : c = 0 := by grind
  have hb : b = 1 := by grind
  subst ha; subst hb; subst hc
  rfl

/-- TV distance between two distributions over {a, b, c}. -/
def TV2 (p q : Dist3) : Rat :=
  ((p.a - q.a).abs + (p.b - q.b).abs + (p.c - q.c).abs) / 2

/-- TV to the chosen distribution. -/
def TV (d : Dist3) : Rat := TV2 piCh d

theorem TV_deltaB : TV deltaB = 1/2 := by
  unfold TV TV2 piCh deltaB
  decide +kernel

theorem TV_piCh : TV piCh = 0 := by
  unfold TV TV2 piCh
  decide +kernel

/-- Main counterexample: Theorem 3.1 is false. The (unique) loss minimizer
delta_b has TV = 1/2, while pi_chosen itself attains TV = 0. -/
theorem simper_thm31_false :
    ¬ (∀ d : Dist3, L deltaB ≤ L d → TV deltaB ≤ TV d) := by
  intro h
  have hmin : L deltaB ≤ L piCh := by rw [L_deltaB]; exact L_min piCh
  have h1 := h piCh hmin
  rw [TV_piCh, TV_deltaB] at h1
  grind

/-- Eq.(32) with a point-mass chosen distribution and pi_theta = piCh:
`-pi_theta(y_w) >= TV` reads `-1/2 >= 1/2`, which is false. -/
theorem eq32_false : ¬ (-(piCh.a) ≥ TV2 deltaA piCh) := by
  intro h
  have htv : TV2 deltaA piCh = 1/2 := by
    unfold TV2 deltaA piCh
    decide +kernel
  rw [htv] at h
  simp only [piCh] at h
  grind

/- Appendix A identity: `E_y[TV(one-hot(y), pi_theta)] = -pi_theta(y_i)`
is impossible on even the smallest probability space. -/

/-- Distribution over two outcomes. -/
structure Dist2 where
  p : Rat
  q : Rat
  nonneg : 0 ≤ p ∧ 0 ≤ q
  sum : p + q = 1

theorem abs_nonpos {x : Rat} (h : x ≤ 0) : x.abs = -x := by
  rw [← Rat.abs_neg, Rat.abs_of_nonneg (by grind : 0 ≤ -x)]

/-- TV between the point mass on outcome 0 and a two-outcome distribution. -/
def tvOneHot (d : Dist2) : Rat := ((d.p - 1).abs + (d.q - 0).abs) / 2

/-- The true value of that TV distance is `1 - p`, never `-p`. -/
theorem tv_one_hot (d : Dist2) : tvOneHot d = 1 - d.p := by
  have hq : 0 ≤ d.q := d.nonneg.2
  have hp1 : d.p ≤ 1 := by
    have hq := d.nonneg.2
    have hsum := d.sum
    grind
  have h1 : (d.p - 1).abs = 1 - d.p := by
    rw [abs_nonpos (by grind : d.p - 1 ≤ 0)]
    grind
  have h2 : (d.q - 0).abs = d.q := by
    rw [Rat.sub_eq_add_neg, Rat.neg_zero, Rat.add_zero, Rat.abs_of_nonneg hq]
  have hsum := d.sum
  unfold tvOneHot
  rw [h1, h2]
  grind

/-- The Appendix A identity `TV = -pi_theta(y_i)` is impossible for every
two-outcome distribution: the true value is `1 - p`, which differs from
`-p` unconditionally. -/
theorem appA_identity_impossible (d : Dist2) :
    tvOneHot d ≠ -d.p := by
  rw [tv_one_hot]
  grind

#print axioms Dist3
#print axioms piCh
#print axioms piRj
#print axioms deltaB
#print axioms deltaA
#print axioms L
#print axioms L_eq
#print axioms L_plus_half
#print axioms L_deltaB
#print axioms L_min
#print axioms argmin_unique
#print axioms TV2
#print axioms TV
#print axioms TV_deltaB
#print axioms TV_piCh
#print axioms simper_thm31_false
#print axioms eq32_false
#print axioms Dist2
#print axioms abs_nonpos
#print axioms tvOneHot
#print axioms tv_one_hot
#print axioms appA_identity_impossible

end SimPER
