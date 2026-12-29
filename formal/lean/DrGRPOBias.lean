import Std

/- # Dr. GRPO Group-Mean Baseline Bias (arXiv:2503.20783v2, Appendix A Eq.(6))
Verdict: COUNTEREXAMPLE PROVEN (Eq.(6) displays `grad J = E[(1/G) sum_i grad log pi(o_i) Atilde_i]`
with `Atilde_i = R_i - mean({R_1..R_G})` as an equality, but the group mean contains `R_i`
itself, so the expectation is `(1 - 1/G) * grad J`; the leave-one-out baseline is unbiased). -/

namespace DrGRPOBias

/-! ## Model

`G` iid single-token responses over the vocabulary `{a, b}` with `pi(a) = p`,
`R(a) = 1`, `R(b) = 0`.  The score is the derivative of `log pi` in `p`:
`1/p` on `a` and `-1/(1-p)` on `b`, and the true policy gradient is
`grad J = dE[R]/dp = 1` for every `G`.  A sequence is a `List Bool`
(`true` = token `a`); the paper's estimator depends on the sequence only
through the two token counts, which are kept as rationals so that no
natural-number casts appear inside the expectations. -/

/-- Expectation of `f` over iid binary sequences of length `G` with `P(true) = p`,
built by sequential sampling: prepend one fresh token at a time. -/
def seqE (p : Rat) (f : List Bool → Rat) : Nat → Rat
  | 0 => f []
  | G + 1 => (1 - p) * seqE p (fun s => f (false :: s)) G
          + p * seqE p (fun s => f (true :: s)) G

/-- Number of `a` tokens (`true` positions), as a rational. -/
def cntT : List Bool → Rat
  | [] => 0
  | true :: s => cntT s + 1
  | false :: s => cntT s

/-- Number of `b` tokens (`false` positions), as a rational. -/
def cntF : List Bool → Rat
  | [] => 0
  | true :: s => cntF s
  | false :: s => cntF s + 1

/-- Sum of a list of rationals. -/
def lstSum : List Rat → Rat
  | [] => 0
  | x :: xs => x + lstSum xs

/-- Expectation of a functional of the two token counts, i.e. of every estimator
that depends on the sequence only through its reward statistics. -/
def cntE (p : Rat) (g : Rat → Rat → Rat) (G : Nat) : Rat :=
  seqE p (fun s => g (cntT s) (cntF s)) G

/-- The score function `grad_p log pi`. -/
def score (p : Rat) : Bool → Rat
  | true => 1 / p
  | false => -(1 / (1 - p))

/-- Outcome reward. -/
def rwd : Bool → Rat
  | true => 1
  | false => 0

/-! ## Elementary expectation lemmas -/

theorem seqE_const (p c : Rat) (G : Nat) : seqE p (fun _ => c) G = c := by
  induction G with
  | zero => rfl
  | succ G ih => rw [seqE, ih]; grind

theorem cntE_zero (p : Rat) (g : Rat → Rat → Rat) : cntE p g 0 = g 0 0 := rfl

/-- Peeling one draw off the count-functional expectation. -/
theorem cntE_succ (p : Rat) (g : Rat → Rat → Rat) (G : Nat) :
    cntE p g (G + 1) = (1 - p) * cntE p (fun k m => g k (m + 1)) G
                     + p * cntE p (fun k m => g (k + 1) m) G := rfl

theorem cntE_add (p : Rat) : ∀ (G : Nat) (f g : Rat → Rat → Rat),
    cntE p (fun k m => f k m + g k m) G = cntE p f G + cntE p g G := by
  intro G
  induction G with
  | zero => intro f g; rw [cntE_zero, cntE_zero, cntE_zero]
  | succ G ih =>
    intro f g
    rw [cntE_succ, cntE_succ, cntE_succ]
    rw [ih (fun k m => f k (m + 1)) (fun k m => g k (m + 1)),
        ih (fun k m => f (k + 1) m) (fun k m => g (k + 1) m)]
    grind

theorem cntE_smul (p : Rat) : ∀ (G : Nat) (f : Rat → Rat → Rat) (c : Rat),
    cntE p (fun k m => c * f k m) G = c * cntE p f G := by
  intro G
  induction G with
  | zero => intro f c; rw [cntE_zero, cntE_zero]
  | succ G ih =>
    intro f c
    rw [cntE_succ, cntE_succ, ih (fun k m => f k (m + 1)) c, ih (fun k m => f (k + 1) m) c]
    grind

theorem cntE_const (p c : Rat) (G : Nat) : cntE p (fun _ _ => c) G = c :=
  seqE_const p c G

/-- Count functionals only see counts with `k + m = G`, so they may be rewritten
under that constraint. -/
theorem cntE_congr (p : Rat) : ∀ (G : Nat) (g g' : Rat → Rat → Rat),
    (∀ k m : Rat, k + m = (G : Rat) → g k m = g' k m) → cntE p g G = cntE p g' G := by
  intro G
  induction G with
  | zero => intro g g' h; rw [cntE_zero, cntE_zero]; exact h 0 0 (by rw [Rat.add_zero]; rfl)
  | succ G ih =>
    intro g g' h
    rw [cntE_succ, cntE_succ]
    rw [ih (fun k m => g k (m + 1)) (fun k m => g' k (m + 1))
          (fun k m hm => h k (m + 1) (by grind)),
        ih (fun k m => g (k + 1) m) (fun k m => g' (k + 1) m)
          (fun k m hm => h (k + 1) m (by grind))]

/-! ## The reward-count moments -/

/-- `E[K] = G p` for the count of `a` tokens. -/
theorem cntE_true (p : Rat) (G : Nat) : cntE p (fun k _ => k) G = (G : Rat) * p := by
  induction G with
  | zero => rw [cntE_zero]; grind
  | succ G ih =>
    rw [cntE_succ, cntE_add, cntE_const, ih]
    grind

/-- `E[M] = G (1 - p)` for the count of `b` tokens. -/
theorem cntE_false (p : Rat) (G : Nat) : cntE p (fun _ m => m) G = (G : Rat) * (1 - p) := by
  induction G with
  | zero => rw [cntE_zero]; grind
  | succ G ih =>
    rw [cntE_succ, cntE_add, cntE_const, ih]
    grind

/-- `E[K M] = G (G-1) p (1-p)`: ordered `a`-then-`b` pairs. -/
theorem cntE_km (p : Rat) (G : Nat) :
    cntE p (fun k m => k * m) G = (G : Rat) * (G - 1) * p * (1 - p) := by
  induction G with
  | zero => rw [cntE_zero]; grind
  | succ G ih =>
    rw [cntE_succ]
    have e1 : (fun (k m : Rat) => k * (m + 1)) = (fun k m => k * m + k) := by
      funext k m; grind
    have e2 : (fun (k m : Rat) => (k + 1) * m) = (fun k m => k * m + m) := by
      funext k m; grind
    rw [e1, e2, cntE_add, cntE_add, ih, cntE_true, cntE_false]
    grind

/-! ## The Eq.(6) estimator and the RLOO control, on sequences -/

/-- The Eq.(6) policy-gradient estimator `(1/G) sum_i score_i (R_i - K/G)` with
`K` the sequence's reward sum. -/
def estGrpoList (p : Rat) (G : Nat) (s : List Bool) : Rat :=
  (1 / G) * lstSum (s.map (fun t => score p t * (rwd t - cntT s / G)))

/-- The RLOO estimator `(1/G) sum_i score_i (R_i - (K - R_i)/(G-1))`. -/
def estRlooList (p : Rat) (G : Nat) (s : List Bool) : Rat :=
  (1 / G) * lstSum (s.map (fun t => score p t * (rwd t - (cntT s - rwd t) / (G - 1))))

theorem lstSum_map_add (s : List Bool) : ∀ (f g : Bool → Rat),
    lstSum (s.map (fun t => f t + g t)) = lstSum (s.map f) + lstSum (s.map g) := by
  induction s with
  | nil => intro f g; simp only [List.map_nil, lstSum]; grind
  | cons t s ih =>
    intro f g
    simp only [List.map_cons, lstSum, ih]
    grind

theorem lstSum_map_smul (s : List Bool) : ∀ (f : Bool → Rat) (c : Rat),
    lstSum (s.map (fun t => c * f t)) = c * lstSum (s.map f) := by
  induction s with
  | nil => intro f c; simp only [List.map_nil, lstSum]; grind
  | cons t s ih =>
    intro f c
    simp only [List.map_cons, lstSum, ih]
    grind

/-- Only the `a` tokens contribute to `sum_i score_i R_i`. -/
theorem lstSum_score_rwd (p : Rat) (s : List Bool) :
    lstSum (s.map (fun t => score p t * rwd t)) = cntT s / p := by
  induction s with
  | nil => simp only [List.map_nil, lstSum, cntT]; grind
  | cons t s ih =>
    cases t with
    | true =>
      simp only [List.map_cons, lstSum, ih, cntT]
      simp only [score, rwd]
      grind
    | false =>
      simp only [List.map_cons, lstSum, ih, cntT]
      simp only [score, rwd]
      grind

/-- `sum_i score_i = K/p - M/(1-p)`. -/
theorem lstSum_score (p : Rat) (s : List Bool) :
    lstSum (s.map (fun t => score p t)) = cntT s / p - cntF s / (1 - p) := by
  induction s with
  | nil => simp only [List.map_nil, lstSum, cntT, cntF]; grind
  | cons t s ih =>
    cases t with
    | true =>
      simp only [List.map_cons, lstSum, ih, cntT, cntF]
      simp only [score]
      grind
    | false =>
      simp only [List.map_cons, lstSum, ih, cntT, cntF]
      simp only [score]
      grind

/-- Reduction: the Eq.(6) estimator is the count-functional
`(1/G) (K/p - (K/G)(K/p - M/(1-p)))`. -/
theorem estGrpo_count (p : Rat) (G : Nat) (s : List Bool) :
    estGrpoList p G s =
      (1 / G) * (cntT s / p - cntT s / G * (cntT s / p - cntF s / (1 - p))) := by
  have hpt : ∀ t : Bool,
      score p t * (rwd t - cntT s / G) =
        score p t * rwd t + (-(cntT s / G)) * score p t := by
    intro t; grind
  simp only [estGrpoList, hpt, lstSum_map_add, lstSum_map_smul, lstSum_score_rwd, lstSum_score]
  grind

/-- Reduction: the RLOO estimator is the count-functional
`(1/G) ((G/(G-1)) K/p - (K/(G-1))(K/p - M/(1-p)))`. -/
theorem estRloo_count (p : Rat) (G : Nat) (s : List Bool) (hG : 2 ≤ G) :
    estRlooList p G s =
      (1 / G) * ((G : Rat) / (G - 1) * (cntT s / p)
        - cntT s / (G - 1) * (cntT s / p - cntF s / (1 - p))) := by
  have hd : ((G - 1 : Nat) : Rat) ≠ 0 := by
    have : G - 1 ≠ 0 := by omega
    exact_mod_cast this
  have hd1 : ((G - 1 : Nat) : Rat) + 1 = (G : Rat) := by
    exact_mod_cast (by omega : G - 1 + 1 = G)
  have hpt : ∀ t : Bool,
      score p t * (rwd t - (cntT s - rwd t) / (G - 1)) =
        (G : Rat) / (G - 1) * (score p t * rwd t) + (-(cntT s / (G - 1))) * score p t := by
    intro t; grind
  simp only [estRlooList, hpt, lstSum_map_add, lstSum_map_smul, lstSum_score_rwd, lstSum_score]
  grind

/-! ## Main results -/

/-- The Eq.(6) estimator's expectation is exactly `(G-1)/G`, not the true
gradient `1` displayed in Eq.(6). -/
theorem expectation_grpo (p : Rat) (hp : p ≠ 0) (hd : 1 - p ≠ 0) (G : Nat)
    (hG : 0 < G) :
    seqE p (estGrpoList p G) G = ((G : Rat) - 1) / G := by
  have hGr : (G : Rat) ≠ 0 := by exact_mod_cast Nat.ne_of_gt hG
  have hfe : estGrpoList p G
      = fun s => (fun k m : Rat =>
        (1 / G) * (k / p - k / G * (k / p - m / (1 - p)))) (cntT s) (cntF s) := by
    funext s; rw [estGrpo_count]
  have h1 : seqE p (estGrpoList p G) G
      = cntE p (fun k m : Rat =>
        (1 / G) * (k / p - k / G * (k / p - m / (1 - p)))) G := by
    rw [hfe]; rfl
  have hc : ∀ k m : Rat, k + m = (G : Rat) →
      (1 / G) * (k / p - k / G * (k / p - m / (1 - p)))
        = (1 / (G * G * p * (1 - p))) * (k * m) := by
    intro k m hkm; grind
  have hclosed := cntE_congr p G _ _ hc
  rw [h1, hclosed, cntE_smul, cntE_km]
  grind

/-- Control: the RLOO estimator is exactly unbiased. -/
theorem expectation_rloo (p : Rat) (hp : p ≠ 0) (hd : 1 - p ≠ 0) (G : Nat)
    (hG : 2 ≤ G) :
    seqE p (estRlooList p G) G = 1 := by
  have hG2 : (2 : Rat) ≤ G := by exact_mod_cast hG
  have hGr : (G : Rat) ≠ 0 := by grind
  have hG1 : (G : Rat) - 1 ≠ 0 := by grind
  have hfe : estRlooList p G
      = fun s => (fun k m : Rat =>
        (1 / G) * ((G : Rat) / (G - 1) * (k / p)
          - k / (G - 1) * (k / p - m / (1 - p)))) (cntT s) (cntF s) := by
    funext s; rw [estRloo_count _ _ _ hG]
  have h1 : seqE p (estRlooList p G) G
      = cntE p (fun k m : Rat =>
        (1 / G) * ((G : Rat) / (G - 1) * (k / p)
          - k / (G - 1) * (k / p - m / (1 - p)))) G := by
    rw [hfe]; rfl
  have hc : ∀ k m : Rat, k + m = (G : Rat) →
      (1 / G) * ((G : Rat) / (G - 1) * (k / p)
        - k / (G - 1) * (k / p - m / (1 - p)))
        = (1 / (G * (G - 1) * p * (1 - p))) * (k * m) := by
    intro k m hkm; grind
  have hclosed := cntE_congr p G _ _ hc
  rw [h1, hclosed, cntE_smul, cntE_km]
  grind

/-- Score-reward product at the first token (`0` for the empty sequence). -/
def headScoreRwd (p : Rat) (s : List Bool) : Rat :=
  match s with
  | [] => 0
  | t :: _ => score p t * rwd t

/-- The true policy gradient `grad J = E[score R] = dE[R]/dp = 1` at every `G >= 1`. -/
theorem true_gradient (p : Rat) (hp : p ≠ 0) (_hd : 1 - p ≠ 0) (G : Nat) (hG : 0 < G) :
    seqE p (headScoreRwd p) G = 1 := by
  cases G with
  | zero => exact absurd hG (by omega)
  | succ G =>
    rw [seqE]
    show (1 - p) * seqE p (fun _ => score p false * rwd false) G
       + p * seqE p (fun _ => score p true * rwd true) G = 1
    rw [seqE_const, seqE_const]
    simp only [score, rwd]
    grind

/-- Counterexample witness at `G = 2`: the displayed Eq.(6) equality claims the
left side equals `grad J = 1`, but it equals `1/2`, while RLOO equals `1`. -/
theorem grpo_half_at_two (p : Rat) (hp : p ≠ 0) (hd : 1 - p ≠ 0) :
    seqE p (estGrpoList p 2) 2 = 1 / 2
      ∧ seqE p (estRlooList p 2) 2 = 1
      ∧ (1 / 2 : Rat) ≠ 1 := by
  refine ⟨?_, expectation_rloo p hp hd 2 (by decide +kernel), ?_⟩
  · have := expectation_grpo p hp hd 2 (by decide +kernel)
    grind
  · grind

#print axioms cntE_succ
#print axioms cntE_add
#print axioms cntE_smul
#print axioms cntE_congr
#print axioms cntE_true
#print axioms cntE_false
#print axioms cntE_km
#print axioms estGrpo_count
#print axioms estRloo_count
#print axioms expectation_grpo
#print axioms expectation_rloo
#print axioms headScoreRwd
#print axioms true_gradient
#print axioms grpo_half_at_two

#print axioms cntE_const
#print axioms cntE_zero
#print axioms lstSum_map_add
#print axioms lstSum_map_smul
#print axioms lstSum_score
#print axioms lstSum_score_rwd
#print axioms seqE_const
end DrGRPOBias
