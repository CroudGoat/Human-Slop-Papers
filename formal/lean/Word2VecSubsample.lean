import Std

/- # word2vec (arXiv:1310.4546v1) Sec.2.3 Eq.(5)
Verdict: COUNTEREXAMPLE PROVEN (the subsampling discard probability
`P(w_i) = 1 - sqrt(t/f(w_i))` is negative for every corpus frequency `f < t`). -/

namespace Word2VecSubsample

/-- Eq.(5) written as `1 - q`, where `q` is the positive square root of
`t / f`, i.e. any positive rational `q` with `q * q = t / f`. -/
def discardProb (q : Rat) : Rat := 1 - q

/-- Retained share `1 - P(w_i)`; for the square-root form it equals `q`. -/
def retainedProb (q : Rat) : Rat := 1 - discardProb q

/-- Reference C implementation (`word2vec.c`) keep probability `sqrt(t/f) + t/f = q + q^2`. -/
def keepProbC (q : Rat) : Rat := q + q * q

/-- Mirror of `Rat.div_lt_iff`: `c < a / d` is cross-multiplication by `d > 0`. -/
theorem lt_div_iff' {a c d : Rat} (hd : 0 < d) : c < a / d ↔ c * d < a := by
  have hne : d ≠ 0 := by grind
  have h1 : (c * d) / d = c := Rat.mul_div_cancel hne
  constructor
  · intro h
    have h2 : (c * d) / d < a / d := by rw [h1]; exact h
    have h3 := (Rat.div_lt_iff hd).mp h2
    rwa [Rat.div_mul_cancel hne] at h3
  · intro h
    have h2 : (c * d) / d < a / d := by
      rw [Rat.div_lt_iff hd, Rat.div_mul_cancel hne]; exact h
    rwa [h1] at h2

/-- A positive rational with square above 1 must itself exceed 1. -/
theorem sq_gt_one {q : Rat} (hq : 0 < q) (h : 1 < q * q) : 1 < q := by
  by_cases hq1 : q ≤ 1
  · have h1 : q * q ≤ q * 1 := Rat.mul_le_mul_of_nonneg_left hq1 (Rat.le_of_lt hq)
    rw [Rat.mul_one] at h1
    grind
  · grind

/-- A positive rational with square at most 1 is at most 1. -/
theorem sq_le_one {q : Rat} (hq : 0 < q) (h : q * q ≤ 1) : q ≤ 1 := by
  by_cases hq1 : 1 < q
  · have h1 := Rat.mul_lt_mul_of_pos_right hq1 hq
    grind
  · grind

/-- Eq.(5) is negative for every word whose frequency is below the threshold:
`f < t` forces `t/f > 1`, hence `q > 1` and `1 - q < 0`. -/
theorem discard_negative {t f q : Rat} (hf : 0 < f) (hft : f < t)
    (hq : 0 < q) (hqq : q * q = t / f) : discardProb q < 0 := by
  have h1 : 1 < t / f := by rw [lt_div_iff' hf]; grind
  rw [← hqq] at h1
  have h2 : 1 < q := sq_gt_one hq h1
  unfold discardProb
  grind

/-- The retained share `1 - P` exceeds 1 on the same range: it is `q > 1`. -/
theorem retained_gt_one {t f q : Rat} (hf : 0 < f) (hft : f < t)
    (hq : 0 < q) (hqq : q * q = t / f) : 1 < retainedProb q := by
  have h1 : 1 < t / f := by rw [lt_div_iff' hf]; grind
  rw [← hqq] at h1
  have h2 : 1 < q := sq_gt_one hq h1
  unfold retainedProb discardProb
  grind

/-- Negativity is equivalent to `f < t`: Eq.(5) is invalid on exactly that range. -/
theorem negative_iff {t f q : Rat} (hf : 0 < f) (hq : 0 < q)
    (hqq : q * q = t / f) : discardProb q < 0 ↔ f < t := by
  constructor
  · intro h
    unfold discardProb at h
    have hq1 : 1 < q := by grind
    have h1 := Rat.mul_lt_mul_of_pos_right hq1 hq
    rw [Rat.one_mul] at h1
    rw [hqq] at h1
    have h2 := (lt_div_iff' hf).mp h1
    have h3 : f * 1 < f * q := Rat.mul_lt_mul_of_pos_left hq1 hf
    rw [Rat.mul_one] at h3
    grind
  · intro hft
    exact discard_negative hf hft hq hqq

/-- Control: for `t <= f` Eq.(5) is a valid `[0, 1)` discard probability. -/
theorem control_range {t f q : Rat} (hf : 0 < f) (hft : t ≤ f)
    (hq : 0 < q) (hqq : q * q = t / f) :
    0 ≤ discardProb q ∧ discardProb q < 1 := by
  have h1 : q * q ≤ 1 := by
    rw [hqq]
    by_cases hlt : 1 < t / f
    · have h3 := (lt_div_iff' hf).mp hlt
      grind
    · grind
  have h2 : q ≤ 1 := sq_le_one hq h1
  unfold discardProb
  grind

/-- Cross-multiplication comparison of two fractions with positive denominators. -/
theorem div_lt_div {a b c d : Rat} (hb : 0 < b) (hd : 0 < d) :
    a / b < c / d ↔ a * d < c * b := by
  have hne : d ≠ 0 := by grind
  have hmul : c / d * b = c * b / d := by
    rw [Rat.div_def, Rat.div_def]; grind
  rw [Rat.div_lt_iff hb, hmul, lt_div_iff' hd]

/-- The paper's own threshold: t = 1e-5, a word with f = t/4 gives q = 2. -/
theorem concrete_model : ((2 : Rat) * 2 = (1/100000) / (1/400000)) := by
  decide +kernel

/-- At f = t/4 Eq.(5) equals exactly -1, not a probability. -/
theorem concrete_negative : discardProb 2 = -1 := by unfold discardProb; decide +kernel

/-- At f = t/4 the retained share is exactly 2 (> 1). -/
theorem concrete_retained : retainedProb 2 = 2 := by unfold retainedProb discardProb; decide +kernel

/-- All hypotheses of `discard_negative` hold at the concrete point. -/
theorem concrete_lt : (1:Rat)/400000 < (1:Rat)/100000 := by
  rw [div_lt_div (by decide +kernel) (by decide +kernel)]
  decide +kernel

theorem concrete_word_rare_negative :
    discardProb 2 < 0 ∧ (2 : Rat) * 2 = (1/100000) / (1/400000)
      ∧ (1:Rat)/400000 < (1:Rat)/100000 :=
  ⟨by rw [concrete_negative]; decide +kernel, concrete_model, concrete_lt⟩

/-- Control point: f = 4t gives q = 1/2 and the valid probability 1/2. -/
theorem concrete_control : discardProb (1/2) = 1/2
    ∧ (1/2 : Rat) * (1/2) = (1/100000) / (1/25000) := by
  unfold discardProb
  decide +kernel

/-- When `f < t`, `word2vec.c`'s keep probability `sqrt(t/f) + t/f` strictly exceeds 1
(so rare words are simply never discarded, without boosting or rank reversal). -/
theorem keepProbC_gt_one {t f q : Rat} (hf : 0 < f) (hft : f < t)
    (hq : 0 < q) (hqq : q * q = t / f) : 1 < keepProbC q := by
  have h1 : 1 < t / f := by rw [lt_div_iff' hf]; grind
  rw [← hqq] at h1
  have h2 : 1 < q := sq_gt_one hq h1
  unfold keepProbC
  grind

#print axioms discardProb
#print axioms retainedProb
#print axioms keepProbC
#print axioms sq_gt_one
#print axioms sq_le_one
#print axioms discard_negative
#print axioms retained_gt_one
#print axioms negative_iff
#print axioms control_range
#print axioms div_lt_div
#print axioms concrete_model
#print axioms concrete_lt
#print axioms concrete_negative
#print axioms concrete_retained
#print axioms concrete_word_rare_negative
#print axioms concrete_control
#print axioms keepProbC_gt_one

#print axioms lt_div_iff'
end Word2VecSubsample
