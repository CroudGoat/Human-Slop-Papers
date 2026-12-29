import Std

/- # REINFORCE++ (arXiv:2501.03262v9), Appendix A Step 3: proof-step error (two false displayed equations)
Verdict: COUNTEREXAMPLE PROVEN (this is a proof-step error — the bias conclusion of the theorem
itself is true — while Step 3 asserts
  (S3) `E[(-(1/N) sum_{j!=i} eps_j) * (1/D) | eps_i] = 0` and
  (S4) `E[A_i | eps_i] = (1 - 1/N) * eps_i * g(eps_i)`, `g(eps_i) = E[1/D | eps_i]`.
Both fail in a discrete symmetric mean-zero iid noise model with `eps_i = 1/2` fixed off-support
outside `eps_j in {-1, +1}` (matching how the proof treats `eps_i` as an arbitrary constant)
in which every premise of Step 3 holds and `D > 0` at every draw, and they fail for the paper's
own Gaussian: at N = 2 the S3 term is `-inf` (truncations -0.750, -1.862, -2.971, -4.033 at
delta = 1e-1..1e-4), the S4 right side `eps_i * E[2/|eps_i - eps_j|]` diverges, while the true
`E[A_i | eps_i] = 2*Phi(eps_i/sigma) - 1` is bounded (0.6827 at eps_i = sigma); at N = 3 the S3
term is -0.4055 (Monte Carlo, seed 0) and S4 gives 1.2826 != true 0.8771 (both within the
N = 3 pointwise bound `|A_i| <= sqrt(N-1) = sqrt(2)`).) -/

namespace ReinforcePPProof

/-- Absolute value used for the paper's `D` (the positive square root). -/
def rabs (t : Rat) : Rat := if 0 ≤ t then t else -t

/-- Sign: `1`, `-1`, or `0` at `t = 0`. -/
def sgn (t : Rat) : Rat := if 0 < t then 1 else if t < 0 then -1 else 0

/-- `x / |x| = sgn x` for `x != 0`. -/
theorem div_rabs (x : Rat) (hne : x ≠ 0) : x / rabs x = sgn x := by
  unfold rabs sgn
  by_cases h : 0 < x
  · grind
  · have hx : x < 0 := by grind
    grind

/-! ## Exact N = 2 reduction of the paper's quantities -/

/-- For N = 2 the paper's `D^2 = (1/2) sum_j (eps_j - epsbar)^2` equals `((e1 - e2)/2)^2`. -/
theorem D2_sq (e1 e2 : Rat) :
    ((e1 - (e1 + e2) / 2) ^ 2 + (e2 - (e1 + e2) / 2) ^ 2) / 2 = ((e1 - e2) / 2) ^ 2 := by
  grind

/-- Hence `D = |(e1 - e2)/2| > 0` whenever `e1 != e2`. -/
theorem D_pos (e1 e2 : Rat) (hne : e1 ≠ e2) : 0 < rabs ((e1 - e2) / 2) := by
  unfold rabs; grind

/-- The chosen `D` squares to the paper's `D^2` from `D2_sq`. -/
theorem D_sq (e1 e2 : Rat) : rabs ((e1 - e2) / 2) ^ 2 = ((e1 - e2) / 2) ^ 2 := by
  unfold rabs; grind

/-- At N = 2 the paper's advantage is exactly `A_i = sgn(e_i - e_j)` (a.e. under
continuous noise): the numerator is `(e_i - e_j)/2` and `D = |(e_i - e_j)/2|`. -/
theorem A_eq_sgn (e1 e2 : Rat) (hne : e1 ≠ e2) :
    (e1 - (e1 + e2) / 2) / rabs ((e1 - e2) / 2) = sgn (e1 - e2) := by
  have h1 : e1 - (e1 + e2) / 2 = (e1 - e2) / 2 := by grind
  have hne2 : (e1 - e2) / 2 ≠ 0 := by grind
  rw [h1, div_rabs _ hne2]
  unfold sgn; grind

/-- Pointwise `|A_i| = 1`, so the true conditional expectation stays bounded by 1. -/
theorem A_abs_one (e1 e2 : Rat) (hne : e1 ≠ e2) :
    rabs (((e1 - e2) / 2) / rabs ((e1 - e2) / 2)) = 1 := by
  have hne2 : (e1 - e2) / 2 ≠ 0 := by grind
  rw [div_rabs _ hne2]
  by_cases h : 0 < (e1 - e2) / 2
  · have hsgn : sgn ((e1 - e2) / 2) = 1 := by unfold sgn; grind
    rw [hsgn]; rfl
  · have hx : (e1 - e2) / 2 < 0 := by grind
    have hsgn : sgn ((e1 - e2) / 2) = -1 := by unfold sgn; grind
    rw [hsgn]; rfl

/-! ## Conditional counterexample model (eps_i = 1/2, N = 2) -/

/-- Symmetric mean-zero two-point law `eps in {-1, +1}` with probability `1/2` each,
used as the conditional law of `eps_j` when `eps_i` is fixed at `1/2` (a value outside
the support, exactly how the paper's proof treats `eps_i` as an arbitrary fixed constant
in Steps 2-3). Every premise Step 3 states holds: the law is symmetric about zero, has
mean 0, and `D = |eps_i - eps_j| / 2 > 0` at every draw (no tie), so every quantity
below is defined. -/
def lawE (f : Rat → Rat) : Rat := (1 / 2) * f (-1) + (1 / 2) * f 1

theorem probs_sum : (1 / 2 : Rat) + 1 / 2 = 1 := by grind

theorem lawE_const (c : Rat) : lawE (fun _ => c) = c := by unfold lawE; grind

theorem lawE_mean_zero : lawE (fun e => e) = 0 := by unfold lawE; grind

/-- Step 3's stated premise: the law is symmetric about zero. -/
theorem lawE_symmetric (f : Rat → Rat) : lawE (fun e => f (-e)) = lawE f := by
  unfold lawE; grind

theorem D_model_pos : ∀ e : Rat, e = -1 ∨ e = 1 → 0 < rabs (1 / 2 - e) / 2 := by
  intro e he
  unfold rabs
  rcases he with h | h <;> subst h <;> grind

/-- Step 3's first displayed equation at N = 2, eps_i = 1/2:
`E[(-(1/2) eps_j) * (1/D) | eps_i]` with `1/D = 2/|eps_i - eps_j|`.
The paper asserts this is `0`; it is `-2/3` (eps_j = +1 is the far point with small `D`). -/
theorem step3_term : lawE (fun e => -(1 / 2) * (e / (rabs (1 / 2 - e) / 2))) = -2 / 3 := by
  unfold lawE rabs; grind

theorem step3_refuted : lawE (fun e => -(1 / 2) * (e / (rabs (1 / 2 - e) / 2))) ≠ 0 := by
  rw [step3_term]; grind

/-- Step 3's derived identity, left side: the true `E[A_i | eps_i = 1/2]`, where
`A_i = ((eps_i - eps_j)/2) / (|eps_i - eps_j|/2) = sgn(eps_i - eps_j)`. It equals `0`. -/
theorem s4_lhs : lawE (fun e => ((1 / 2 - e) / 2) / rabs ((1 / 2 - e) / 2)) = 0 := by
  unfold lawE rabs; grind

/-- Step 3's derived identity, right side: `(1 - 1/N) * eps_i * g(eps_i)` with
`g = E[1/D | eps_i]`. It equals `2/3`. -/
theorem s4_rhs :
    (1 - 1 / 2) * (1 / 2 : Rat) * lawE (fun e => 1 / (rabs (1 / 2 - e) / 2)) = 2 / 3 := by
  unfold lawE rabs; grind

/-- The derived identity fails: `0 != 2/3`. -/
theorem s4_refuted :
    lawE (fun e => ((1 / 2 - e) / 2) / rabs ((1 / 2 - e) / 2))
      ≠ (1 - 1 / 2) * (1 / 2 : Rat) * lawE (fun e => 1 / (rabs (1 / 2 - e) / 2)) := by
  rw [s4_lhs, s4_rhs]; grind

/-- In this model `|A_i| = 1` pointwise, so the true conditional expectation is bounded. -/
theorem model_A_abs_one : lawE (fun e => rabs (((1 / 2 - e) / 2) / rabs ((1 / 2 - e) / 2))) = 1 := by
  simp only [lawE]
  rw [A_abs_one (1 / 2) (-1) (by grind), A_abs_one (1 / 2) 1 (by grind)]
  grind

#print axioms div_rabs
#print axioms D2_sq
#print axioms D_pos
#print axioms D_sq
#print axioms A_eq_sgn
#print axioms A_abs_one
#print axioms probs_sum
#print axioms lawE_const
#print axioms lawE_mean_zero
#print axioms lawE_symmetric
#print axioms D_model_pos
#print axioms step3_term
#print axioms step3_refuted
#print axioms s4_lhs
#print axioms s4_rhs
#print axioms s4_refuted
#print axioms model_A_abs_one

end ReinforcePPProof
