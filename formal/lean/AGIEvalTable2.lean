import Std

/- # AGIEval Table 2 Average Forensics (arXiv:2304.06364v2)
Verdict: BENCHMARK/TABLE BUG. The printed zero-shot TD-003 Average 38.1 cannot be the mean
of the 21 displayed task scores (mean 791/21 = 37.6667); the other five Average cells in the
same row are exactly the 21-row means. -/

namespace AGIEvalTable2

abbrev Scores := Fin 21 → Rat

/-- Zero-shot Text-Davinci-003 column of Table 2, in printed row order. -/
def td003 : Scores := fun i =>
  [299/10, 119/10, 227/10, 403/10, 219/10, 210/10, 217/10, 475/10, 647/10, 355/10,
   748/10, 384/10, 439/10, 814/10, 533/10, 473/10, 405/10, 271/10, 220/10, 282/10,
   170/10][i]

/-- Zero-shot ChatGPT column of Table 2. -/
def chatgpt : Scores := fun i =>
  [319/10, 264/10, 350/10, 410/10, 211/10, 220/10, 244/10, 526/10, 654/10, 427/10,
   811/10, 442/10, 390/10, 849/10, 598/10, 597/10, 529/10, 387/10, 330/10, 365/10,
   76/10][i]

/-- Zero-shot GPT-4 column of Table 2. -/
def gpt4 : Scores := fun i =>
  [406/10, 357/10, 493/10, 588/10, 334/10, 311/10, 352/10, 806/10, 859/10, 646/10,
   888/10, 510/10, 533/10, 919/10, 769/10, 774/10, 757/10, 517/10, 390/10, 470/10,
   161/10][i]

/-- Zero-shot CoT Text-Davinci-003 column of Table 2. -/
def cotTD003 : Scores := fun i =>
  [421/10, 191/10, 369/10, 367/10, 184/10, 167/10, 239/10, 500/10, 576/10, 546/10,
   757/10, 442/10, 354/10, 830/10, 487/10, 370/10, 300/10, 246/10, 185/10, 288/10,
   42/10][i]

/-- Zero-shot CoT ChatGPT column of Table 2. -/
def cotChatgpt : Scores := fun i =>
  [559/10, 319/10, 399/10, 389/10, 212/10, 196/10, 226/10, 526/10, 621/10, 709/10,
   777/10, 456/10, 337/10, 843/10, 558/10, 502/10, 424/10, 338/10, 295/10, 333/10,
   51/10][i]

/-- Zero-shot CoT GPT-4 column of Table 2. -/
def cotGpt4 : Scores := fun i =>
  [732/10, 477/10, 578/10, 575/10, 319/10, 298/10, 344/10, 806/10, 851/10, 950/10,
   859/10, 252/10, 447/10, 925/10, 724/10, 765/10, 719/10, 522/10, 455/10, 507/10,
   153/10][i]

/-- Mean of the 21 displayed task scores. -/
def mean (x : Scores) : Rat :=
  (x 0 + x 1 + x 2 + x 3 + x 4 + x 5 + x 6 + x 7 + x 8 + x 9 + x 10 + x 11 + x 12 +
    x 13 + x 14 + x 15 + x 16 + x 17 + x 18 + x 19 + x 20) / 21

/-- `x` can be displayed as `shown` to one decimal (closed bounds cover either tie rule). -/
def RoundsTo (x shown : Rat) : Prop := shown - 1/20 ≤ x ∧ x ≤ shown + 1/20

/-- Some unrounded scores match every displayed cell and average to the reported value. -/
def Consistent (shown : Scores) (reported : Rat) : Prop :=
  ∃ x : Scores, (∀ i, RoundsTo (x i) (shown i)) ∧ RoundsTo (mean x) reported

theorem td003_displayed_mean : mean td003 = 113 / 3 := by decide +kernel

theorem chatgpt_displayed_mean : mean chatgpt = 8999 / 210 := by decide +kernel

theorem gpt4_displayed_mean : mean gpt4 = 1184 / 21 := by decide +kernel

theorem cot_td003_displayed_mean : mean cotTD003 = 1123 / 30 := by decide +kernel

theorem cot_chatgpt_displayed_mean : mean cotChatgpt = 907 / 21 := by decide +kernel

theorem cot_gpt4_displayed_mean : mean cotGpt4 = 2043 / 35 := by decide +kernel

/-- Input rounding moves a mean of 21 cells by at most 0.05. -/
theorem mean_rounding_interval (x shown : Scores) (h : ∀ i, RoundsTo (x i) (shown i)) :
    mean shown - 1/20 ≤ mean x ∧ mean x ≤ mean shown + 1/20 := by
  have h0 := h 0; have h1 := h 1; have h2 := h 2; have h3 := h 3; have h4 := h 4
  have h5 := h 5; have h6 := h 6; have h7 := h 7; have h8 := h 8; have h9 := h 9
  have h10 := h 10; have h11 := h 11; have h12 := h 12; have h13 := h 13
  have h14 := h 14; have h15 := h 15; have h16 := h 16; have h17 := h 17
  have h18 := h 18; have h19 := h 19; have h20 := h 20
  simp only [RoundsTo, mean] at *
  grind

/-- Every attainable mean lies in [37.6167, 37.7167], below the 38.05 cut-off for 38.1. -/
theorem td003_mean_below_cutoff (x : Scores) (h : ∀ i, RoundsTo (x i) (td003 i)) :
    mean x < 3805 / 100 := by
  have hm := mean_rounding_interval x td003 h
  rw [td003_displayed_mean] at hm
  grind

theorem td003_average_unattainable : ¬ Consistent td003 (381 / 10) := by
  intro ⟨x, hx, hlo, _⟩
  have := td003_mean_below_cutoff x hx
  grind

/-- A displayed column reproduces itself, so it is its own witness of consistency. -/
theorem consistent_self (shown : Scores) (r : Rat) (h : RoundsTo (mean shown) r) :
    Consistent shown r := by
  refine ⟨shown, fun i => ?_, h⟩
  simp only [RoundsTo]
  grind

/-- Control: the zero-shot ChatGPT Average 42.9 is the mean of the 21 displayed scores. -/
theorem chatgpt_control_consistent : Consistent chatgpt (429 / 10) :=
  consistent_self chatgpt (429 / 10) (by simp only [RoundsTo]; decide +kernel)

/-- Control: the zero-shot GPT-4 Average 56.4 is the mean of the 21 displayed scores. -/
theorem gpt4_control_consistent : Consistent gpt4 (564 / 10) :=
  consistent_self gpt4 (564 / 10) (by simp only [RoundsTo]; decide +kernel)

/-- Control: the CoT TD-003 Average 37.4 is the mean of the 21 displayed scores. -/
theorem cot_td003_control_consistent : Consistent cotTD003 (374 / 10) :=
  consistent_self cotTD003 (374 / 10) (by simp only [RoundsTo]; decide +kernel)

/-- Control: the CoT ChatGPT Average 43.2 is the mean of the 21 displayed scores. -/
theorem cot_chatgpt_control_consistent : Consistent cotChatgpt (432 / 10) :=
  consistent_self cotChatgpt (432 / 10) (by simp only [RoundsTo]; decide +kernel)

/-- Control: the CoT GPT-4 Average 58.4 is the mean of the 21 displayed scores. -/
theorem cot_gpt4_control_consistent : Consistent cotGpt4 (584 / 10) :=
  consistent_self cotGpt4 (584 / 10) (by simp only [RoundsTo]; decide +kernel)

/-- Dropping the AQuA-RAT row leaves a 20-row mean of 38.055, which does print 38.1:
the printed cell is a twenty-task mean, not the mean of the 21 displayed rows. -/
theorem printed_average_is_a_20_row_mean :
    RoundsTo ((791 - 299 / 10) / 20) (381 / 10) ∧
    ¬ RoundsTo (791 / 21) (381 / 10) := by
  constructor <;> (simp only [RoundsTo]; decide +kernel)

#print axioms td003_displayed_mean
#print axioms chatgpt_displayed_mean
#print axioms gpt4_displayed_mean
#print axioms cot_td003_displayed_mean
#print axioms cot_chatgpt_displayed_mean
#print axioms cot_gpt4_displayed_mean
#print axioms mean_rounding_interval
#print axioms td003_mean_below_cutoff
#print axioms td003_average_unattainable
#print axioms consistent_self
#print axioms chatgpt_control_consistent
#print axioms gpt4_control_consistent
#print axioms cot_td003_control_consistent
#print axioms cot_chatgpt_control_consistent
#print axioms cot_gpt4_control_consistent
#print axioms printed_average_is_a_20_row_mean

end AGIEvalTable2
