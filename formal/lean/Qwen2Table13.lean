import Std

/- # Qwen2 Table 13 multilingual Average forensics (arXiv:2407.10671v4)
Verdict: BENCHMARK/TABLE BUG. The printed GPT-3.5-Turbo-1106 Average 3.16 lies outside every
value the ten displayed language scores can average to (exact 3.263, bounds [3.258, 3.268]);
the other four columns match their 10-language means. -/

namespace Qwen2Table13

abbrev Scores := Fin 10 → Rat

def Languages : List String :=
  ["Arabic", "French", "Indonesian", "Japanese", "Korean", "Portuguese", "Russian",
   "Spanish", "Thai", "Vietnamese"]

/-- GPT-3.5-Turbo-1106 column of Table 13. -/
def gpt35 : Scores := fun i =>
  [2520/1000, 3470/1000, 3560/1000, 2750/1000, 2370/1000, 3370/1000, 3240/1000,
   4070/1000, 3380/1000, 3900/1000][i]

/-- GPT-4-Turbo-0409 column of Table 13. -/
def gpt4turbo : Scores := fun i =>
  [3440/1000, 4190/1000, 4090/1000, 3680/1000, 4240/1000, 3860/1000, 4270/1000,
   4080/1000, 4110/1000, 3840/1000][i]

/-- GPT-4o-0513 column of Table 13. -/
def gpt4o : Scores := fun i =>
  [3550/1000, 4160/1000, 4390/1000, 3720/1000, 4400/1000, 3890/1000, 4320/1000,
   4260/1000, 4090/1000, 4140/1000][i]

/-- Claude-3-Opus-0229 column of Table 13. -/
def claude : Scores := fun i =>
  [4150/1000, 4230/1000, 4400/1000, 3850/1000, 4230/1000, 4090/1000, 4250/1000,
   4310/1000, 4010/1000, 3980/1000][i]

/-- Qwen2-72B-Instruct column of Table 13. -/
def qwen2 : Scores := fun i =>
  [3860/1000, 4010/1000, 3830/1000, 3630/1000, 4140/1000, 3970/1000, 4150/1000,
   4100/1000, 3750/1000, 3910/1000][i]

/-- Mean of the ten displayed language scores. -/
def mean (x : Scores) : Rat :=
  (x 0 + x 1 + x 2 + x 3 + x 4 + x 5 + x 6 + x 7 + x 8 + x 9) / 10

/-- `x` can be displayed as `shown` to two decimals (closed bounds cover either tie rule). -/
def RoundsTo (x shown : Rat) : Prop := shown - 1/200 ≤ x ∧ x ≤ shown + 1/200

/-- The printed value is reachable when its rounding window meets `center ± 1/200`. -/
def Compatible (reported center : Rat) : Prop :=
  center - 1/100 ≤ reported ∧ reported ≤ center + 1/100

/-- Input rounding moves a mean of ten two-decimal cells by at most 0.005. -/
theorem mean_rounding_interval (x shown : Scores) (h : ∀ i, RoundsTo (x i) (shown i)) :
    mean shown - 1/200 ≤ mean x ∧ mean x ≤ mean shown + 1/200 := by
  have h0 := h 0; have h1 := h 1; have h2 := h 2; have h3 := h 3; have h4 := h 4
  have h5 := h 5; have h6 := h 6; have h7 := h 7; have h8 := h 8; have h9 := h 9
  simp only [RoundsTo, mean] at *
  grind

theorem gpt4turbo_displayed_mean : mean gpt4turbo = 199 / 50 := by decide +kernel

theorem gpt4o_displayed_mean : mean gpt4o = 1023 / 250 := by decide +kernel

theorem claude_displayed_mean : mean claude = 83 / 20 := by decide +kernel

theorem qwen2_displayed_mean : mean qwen2 = 787 / 200 := by decide +kernel

/-- Kernel-reducible lower bound for the GPT-3.5 column; its exact mean is 3.263. -/
theorem gpt35_mean_cutoff : 3263 / 1000 ≤ mean gpt35 := by decide +kernel

/-- Every mean consistent with the ten displayed cells is at least 3.258. -/
theorem gpt35_mean_above_cutoff (x : Scores) (h : ∀ i, RoundsTo (x i) (gpt35 i)) :
    3263 / 1000 - 1 / 200 ≤ mean x := by
  have hm := mean_rounding_interval x gpt35 h
  have hc := gpt35_mean_cutoff
  grind

/-- The printed Average 3.16 lies below every mean the ten cells can produce. -/
theorem gpt35_average_unattainable (x : Scores) (h : ∀ i, RoundsTo (x i) (gpt35 i)) :
    ¬ RoundsTo (mean x) (316 / 100) := by
  have hlo := gpt35_mean_above_cutoff x h
  simp only [RoundsTo] at *
  grind

/-- Controls: the other four Average cells are reachable from their ten displayed scores. -/
theorem control_columns_compatible :
    Compatible (398 / 100) (mean gpt4turbo) ∧ Compatible (409 / 100) (mean gpt4o) ∧
    Compatible (415 / 100) (mean claude) ∧ Compatible (393 / 100) (mean qwen2) := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;> (simp only [Compatible]; decide +kernel)

/-- Dropping French (3.47) and Vietnamese (3.90) leaves eight languages whose scores sum to
25.26, a mean of 3.1575 that does print 3.16. The two inequalities below are that claim
multiplied by the positive count 8, so the printed cell behaves like an eight-language mean. -/
theorem printed_average_is_an_eight_language_mean :
    (316 / 100 - 1 / 200) * 8 ≤ 3263 / 1000 * 10 - 3470 / 1000 - 3900 / 1000 ∧
    3263 / 1000 * 10 - 3470 / 1000 - 3900 / 1000 ≤ (316 / 100 + 1 / 200) * 8 ∧
    ¬ RoundsTo (3263 / 1000) (316 / 100) := by
  refine ⟨?_, ?_, ?_⟩
  · decide +kernel
  · decide +kernel
  · simp only [RoundsTo]
    decide +kernel

#print axioms mean_rounding_interval
#print axioms gpt4turbo_displayed_mean
#print axioms gpt4o_displayed_mean
#print axioms claude_displayed_mean
#print axioms qwen2_displayed_mean
#print axioms gpt35_mean_cutoff
#print axioms gpt35_mean_above_cutoff
#print axioms gpt35_average_unattainable
#print axioms control_columns_compatible
#print axioms printed_average_is_an_eight_language_mean

end Qwen2Table13
