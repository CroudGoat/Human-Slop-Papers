import Std

/- # Phi-3 p.6 benchmark-table Average forensics (arXiv:2404.14219v4)
Verdict: BENCHMARK/TABLE BUG. The printed GPT-3.5-v1106 Average 72.8 is 0.976 below the
exact 20-row mean 73.776, and Phi-3-medium's 76.7 is 0.49 below its exact mean 77.19; the
other six columns match their 20-row means within input rounding. -/

namespace Phi3TableAverage

abbrev Scores := Fin 20 → Rat

/-- Phi-3-mini 3.8b column of the p.6 benchmark table. -/
def mini : Scores := fun i =>
  [688/10, 767/10, 528/10, 825/10, 413/10, 538/10, 375/10, 640/10, 849/10, 946/10,
   842/10, 766/10, 717/10, 708/10, 832/10, 772/10, 802/10, 650/10, 585/10, 700/10][i]

/-- Phi-3-small 7b column. -/
def small : Scores := fun i =>
  [757/10, 770/10, 581/10, 896/10, 346/10, 654/10, 451/10, 581/10, 907/10, 970/10,
   869/10, 792/10, 791/10, 815/10, 880/10, 848/10, 800/10, 702/10, 610/10, 717/10][i]

/-- Phi-3-medium 14b column. -/
def medium : Scores := fun i =>
  [780/10, 824/10, 558/10, 910/10, 531/10, 699/10, 502/10, 739/10, 916/10, 977/10,
   879/10, 802/10, 814/10, 815/10, 874/10, 865/10, 828/10, 751/10, 622/10, 752/10][i]

/-- Mistral 7b column. -/
def mistral : Scores := fun i =>
  [617/10, 585/10, 471/10, 464/10, 150/10, 500/10, 351/10, 752/10, 786/10, 906/10,
   777/10, 746/10, 573/10, 542/10, 798/10, 722/10, 726/10, 530/10, 280/10, 508/10][i]

/-- Gemma 7b column. -/
def gemma : Scores := fun i =>
  [636/10, 498/10, 487/10, 598/10, 136/10, 496/10, 421/10, 723/10, 783/10, 914/10,
   781/10, 655/10, 596/10, 556/10, 786/10, 660/10, 762/10, 521/10, 341/10, 515/10][i]

/-- Llama-3-Instruct 8b column. -/
def llama3 : Scores := fun i =>
  [665/10, 711/10, 573/10, 774/10, 282/10, 605/10, 420/10, 677/10, 828/10, 934/10,
   757/10, 739/10, 515/10, 650/10, 826/10, 809/10, 790/10, 632/10, 604/10, 677/10][i]

/-- Mixtral 8x7b column. -/
def mixtral : Scores := fun i =>
  [705/10, 704/10, 552/10, 647/10, 111/10, 622/10, 452/10, 822/10, 873/10, 956/10,
   860/10, 759/10, 697/10, 620/10, 858/10, 776/10, 781/10, 601/10, 378/10, 602/10][i]

/-- GPT-3.5 version 1106 column (its BigBench-Hard cell is printed to two decimals). -/
def gpt35 : Scores := fun i =>
  [714/10, 788/10, 581/10, 781/10, 453/10, 634/10, 484/10, 858/10, 874/10, 963/10,
   866/10, 683/10, 6832/100, 688/10, 860/10, 791/10, 796/10, 858/10, 622/10, 778/10][i]

/-- Mean of the twenty displayed benchmark scores. -/
def mean (x : Scores) : Rat :=
  (x 0 + x 1 + x 2 + x 3 + x 4 + x 5 + x 6 + x 7 + x 8 + x 9 + x 10 + x 11 + x 12 +
    x 13 + x 14 + x 15 + x 16 + x 17 + x 18 + x 19) / 20

/-- `x` can be displayed as `shown` to one decimal (closed bounds cover either tie rule). -/
def RoundsTo (x shown : Rat) : Prop := shown - 1/20 ≤ x ∧ x ≤ shown + 1/20

/-- The printed one-decimal value is reachable when its rounding window meets `center ± 0.05`. -/
def Compatible (reported center : Rat) : Prop :=
  center - 1/10 ≤ reported ∧ reported ≤ center + 1/10

theorem mini_displayed_mean : mean mini = 13943 / 200 := by decide +kernel

theorem small_displayed_mean : mean small = 14737 / 200 := by decide +kernel

theorem medium_displayed_mean : mean medium = 7719 / 100 := by decide +kernel

theorem mistral_displayed_mean : mean mistral = 1473 / 25 := by decide +kernel

theorem gemma_displayed_mean : mean gemma = 2373 / 40 := by decide +kernel

theorem llama3_displayed_mean : mean llama3 = 3367 / 50 := by decide +kernel

theorem mixtral_displayed_mean : mean mixtral = 1672 / 25 := by decide +kernel

theorem gpt35_displayed_mean : mean gpt35 = 9222 / 125 := by decide +kernel

/-- Kernel-reducible lower bound for the GPT-3.5 column. -/
theorem gpt35_mean_cutoff : 73726 / 1000 ≤ mean gpt35 - 1 / 20 := by decide +kernel

/-- Input rounding moves a mean of twenty cells by at most 0.05. -/
theorem mean_rounding_interval (x shown : Scores) (h : ∀ i, RoundsTo (x i) (shown i)) :
    mean shown - 1/20 ≤ mean x ∧ mean x ≤ mean shown + 1/20 := by
  have h0 := h 0; have h1 := h 1; have h2 := h 2; have h3 := h 3; have h4 := h 4
  have h5 := h 5; have h6 := h 6; have h7 := h 7; have h8 := h 8; have h9 := h 9
  have h10 := h 10; have h11 := h 11; have h12 := h 12; have h13 := h 13
  have h14 := h 14; have h15 := h 15; have h16 := h 16; have h17 := h 17
  have h18 := h 18; have h19 := h 19
  simp only [RoundsTo, mean] at *
  grind

/-- Every mean consistent with the twenty displayed cells is at least 77.14. -/
theorem medium_mean_above_cutoff (x : Scores) (h : ∀ i, RoundsTo (x i) (medium i)) :
    7719 / 100 - 1 / 20 ≤ mean x := by
  have hm := mean_rounding_interval x medium h
  rw [medium_displayed_mean] at hm
  exact hm.1

/-- Phi-3-medium's printed 76.7 lies outside that range. -/
theorem medium_average_unattainable (x : Scores) (h : ∀ i, RoundsTo (x i) (medium i)) :
    ¬ RoundsTo (mean x) (767 / 10) := by
  have hlo := medium_mean_above_cutoff x h
  simp only [RoundsTo] at *
  grind

/-- Every mean consistent with the twenty displayed cells is at least 73.726. -/
theorem gpt35_mean_above_cutoff (x : Scores) (h : ∀ i, RoundsTo (x i) (gpt35 i)) :
    73726 / 1000 ≤ mean x := by
  have hm := mean_rounding_interval x gpt35 h
  have hc : 73726 / 1000 ≤ mean gpt35 - 1 / 20 := gpt35_mean_cutoff
  grind

/-- GPT-3.5 v1106's printed 72.8 lies outside that range. -/
theorem gpt35_average_unattainable (x : Scores) (h : ∀ i, RoundsTo (x i) (gpt35 i)) :
    ¬ RoundsTo (mean x) (728 / 10) := by
  have hlo := gpt35_mean_above_cutoff x h
  simp only [RoundsTo] at *
  grind

/-- The two printed values are also incompatible with the exact displayed means. -/
theorem printed_values_incompatible :
    ¬ Compatible (767 / 10) (mean medium) ∧ ¬ Compatible (728 / 10) (mean gpt35) := by
  constructor <;> (simp only [Compatible]; decide +kernel)

/-- Controls: the other six columns match their displayed 20-row means within rounding. -/
theorem control_columns_compatible :
    Compatible (697 / 10) (mean mini) ∧ Compatible (736 / 10) (mean small) ∧
    Compatible (589 / 10) (mean mistral) ∧ Compatible (593 / 10) (mean gemma) ∧
    Compatible (673 / 10) (mean llama3) ∧ Compatible (668 / 10) (mean mixtral) := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> (simp only [Compatible]; decide +kernel)

#print axioms mini_displayed_mean
#print axioms small_displayed_mean
#print axioms medium_displayed_mean
#print axioms mistral_displayed_mean
#print axioms gemma_displayed_mean
#print axioms llama3_displayed_mean
#print axioms mixtral_displayed_mean
#print axioms gpt35_displayed_mean
#print axioms gpt35_mean_cutoff
#print axioms mean_rounding_interval
#print axioms medium_mean_above_cutoff
#print axioms medium_average_unattainable
#print axioms gpt35_mean_above_cutoff
#print axioms gpt35_average_unattainable
#print axioms printed_values_incompatible
#print axioms control_columns_compatible

end Phi3TableAverage
