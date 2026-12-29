import Std

/- # Tree of Thoughts mini-crosswords table: three GRIM-impossible cells (arXiv:2305.10601v2)
Verdict: BENCHMARK/TABLE BUG. Sec. 5.1 fixes the denominators: 20 test games of
5x5 boards = 500 letters (25/game), 200 words (10/game), 20 games, and the table
`table:results_crosswords` reports success rates at three levels (Letter %,
Word %, Game %). A cell printed at 1 decimal place p must come from an integer
count k with p - 0.05 <= 100k/denominator <= p + 0.05. Three cells admit no
integer count:
    IO  letter 38.7 -> 193.5/500 (k/5 never lands in [38.65, 38.75])
    CoT word   15.6 -> 31.2/200  (k/2 never lands in [15.55, 15.65])
    CoT game   1    -> 0.2/20    (5k never lands in [0.95, 1.05])
The other 15 cells are exact integer counts (e.g. CoT letter 40.6 = 203/500,
ToT game 20% = 4/20 -- the text confirms "solving 4 out of 20 games" and
"+best state ... solves 7/20 games"). -/

namespace ToTCrosswordsGRIM

/-- A 1-dp printed letter percentage p is attainable iff some integer count k
out of 500 letters satisfies p - 0.05 <= k/5 <= p + 0.05 (since 100k/500 = k/5).
The window is scaled by 5 (positive), i.e. 5*(p - 0.05) <= k <= 5*(p + 0.05). -/
def RoundsToLetter (k : Nat) (pct : Rat) : Prop :=
  5 * (pct - 1 / 20) ≤ (k : Rat) ∧ (k : Rat) ≤ 5 * (pct + 1 / 20)

/-- Word percentages: 100k/200 = k/2, so the window is 2*(p - 0.05) <= k <= 2*(p + 0.05). -/
def RoundsToWord (k : Nat) (pct : Rat) : Prop :=
  2 * (pct - 1 / 20) ≤ (k : Rat) ∧ (k : Rat) ≤ 2 * (pct + 1 / 20)

/-- Game percentages: 100k/20 = 5k, so the window is (p - 0.05)/5 <= k <= (p + 0.05)/5. -/
def RoundsToGame (k : Nat) (pct : Rat) : Prop :=
  (pct - 1 / 20) / 5 ≤ (k : Rat) ∧ (k : Rat) ≤ (pct + 1 / 20) / 5

/-! ### The three GRIM-impossible cells -/

/-- IO letter 38.7%: the window is [193.25, 193.75], so no integer k exists
(k <= 193 falls below 193.25, k >= 194 exceeds 193.75). -/
theorem letter_387_unattainable : ∀ k : Nat, ¬RoundsToLetter k (387 / 10) := by
  intro k ⟨hlo, hhi⟩
  have wlo : (5 : Rat) * (387 / 10 - 1 / 20) = 773 / 4 := by decide +kernel
  have whi : (5 : Rat) * (387 / 10 + 1 / 20) = 775 / 4 := by decide +kernel
  rw [wlo] at hlo
  rw [whi] at hhi
  by_cases hle : k ≤ 193
  · have hr : (k : Rat) ≤ 193 := by exact_mod_cast hle
    grind
  · have hge : 194 ≤ k := by omega
    have hr : (194 : Rat) ≤ (k : Rat) := by exact_mod_cast hge
    grind

/-- CoT word 15.6%: the window is [31.1, 31.3], so no integer k exists
(k <= 31 falls below 31.1, k >= 32 exceeds 31.3). -/
theorem word_156_unattainable : ∀ k : Nat, ¬RoundsToWord k (156 / 10) := by
  intro k ⟨hlo, hhi⟩
  have wlo : (2 : Rat) * (156 / 10 - 1 / 20) = 311 / 10 := by decide +kernel
  have whi : (2 : Rat) * (156 / 10 + 1 / 20) = 313 / 10 := by decide +kernel
  rw [wlo] at hlo
  rw [whi] at hhi
  by_cases hle : k ≤ 31
  · have hr : (k : Rat) ≤ 31 := by exact_mod_cast hle
    grind
  · have hge : 32 ≤ k := by omega
    have hr : (32 : Rat) ≤ (k : Rat) := by exact_mod_cast hge
    grind

/-- CoT game 1%: the window is [0.19, 0.21], so no integer k exists
(k = 0 falls below 0.19, k >= 1 exceeds 0.21). -/
theorem game_1_unattainable : ∀ k : Nat, ¬RoundsToGame k 1 := by
  intro k ⟨hlo, hhi⟩
  have wlo : (1 : Rat) - 1 / 20 = 19 / 20 := by decide +kernel
  have whi : (1 : Rat) + 1 / 20 = 21 / 20 := by decide +kernel
  have clo : (19 / 20 : Rat) / 5 = 19 / 100 := by decide +kernel
  have chi : (21 / 20 : Rat) / 5 = 21 / 100 := by decide +kernel
  rw [wlo, clo] at hlo
  rw [whi, chi] at hhi
  by_cases hle : k = 0
  · subst hle
    grind
  · have hge : 1 ≤ k := by omega
    have hr : (1 : Rat) ≤ (k : Rat) := by exact_mod_cast hge
    grind

/-- The printed percentages correspond to non-integer counts: 193.5 letters,
31.2 words, 0.2 games. -/
theorem impossible_exact_counts :
    (387 : Rat) / 10 * 500 / 100 = 387 / 2 ∧
    (156 : Rat) / 10 * 200 / 100 = 156 / 5 ∧
    (1 : Rat) * 20 / 100 = 1 / 5 := by
  have h1 : (387 : Rat) / 10 * 500 / 100 = 387 / 2 := by decide +kernel
  have h2 : (156 : Rat) / 10 * 200 / 100 = 156 / 5 := by decide +kernel
  have h3 : (1 : Rat) * 20 / 100 = 1 / 5 := by decide +kernel
  exact ⟨h1, h2, h3⟩

/-! ### Controls: the other 15 cells are exact integer counts -/

/-- The five other letter cells are attainable with the exact counts
CoT 203, ToT 390, +best state 412, -prune 327, -backtrack 273 (out of 500). -/
theorem other_letters_attainable :
    RoundsToLetter 203 (406 / 10) ∧
    RoundsToLetter 390 78 ∧
    RoundsToLetter 412 (824 / 10) ∧
    RoundsToLetter 327 (654 / 10) ∧
    RoundsToLetter 273 (546 / 10) := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · exact ⟨by decide +kernel, by decide +kernel⟩
  · exact ⟨by decide +kernel, by decide +kernel⟩
  · exact ⟨by decide +kernel, by decide +kernel⟩
  · exact ⟨by decide +kernel, by decide +kernel⟩
  · exact ⟨by decide +kernel, by decide +kernel⟩

/-- The five other word cells are attainable with the exact counts
IO 28, ToT 120, +best state 135, -prune 83, -backtrack 40 (out of 200). -/
theorem other_words_attainable :
    RoundsToWord 28 14 ∧
    RoundsToWord 120 60 ∧
    RoundsToWord 135 (675 / 10) ∧
    RoundsToWord 83 (415 / 10) ∧
    RoundsToWord 40 20 := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · exact ⟨by decide +kernel, by decide +kernel⟩
  · exact ⟨by decide +kernel, by decide +kernel⟩
  · exact ⟨by decide +kernel, by decide +kernel⟩
  · exact ⟨by decide +kernel, by decide +kernel⟩
  · exact ⟨by decide +kernel, by decide +kernel⟩

/-- The five other game cells are attainable with the exact counts
IO 0, ToT 4, +best state 7, -prune 1, -backtrack 1 (out of 20); the text
confirms ToT "solving 4 out of 20 games" and +best state "solves 7/20 games". -/
theorem other_games_attainable :
    RoundsToGame 0 0 ∧
    RoundsToGame 4 20 ∧
    RoundsToGame 7 35 ∧
    RoundsToGame 1 5 := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · exact ⟨by decide +kernel, by decide +kernel⟩
  · exact ⟨by decide +kernel, by decide +kernel⟩
  · exact ⟨by decide +kernel, by decide +kernel⟩
  · exact ⟨by decide +kernel, by decide +kernel⟩

/-- Cross-check against the paper text: ToT solves 4/20 = 20% of games and
the +best-state variant 7/20 = 35%, matching the table's game column. -/
theorem text_cross_check :
    (4 : Rat) / 20 * 100 = 20 ∧ (7 : Rat) / 20 * 100 = 35 := by
  have h1 : (4 : Rat) / 20 * 100 = 20 := by decide +kernel
  have h2 : (7 : Rat) / 20 * 100 = 35 := by decide +kernel
  exact ⟨h1, h2⟩

#print axioms letter_387_unattainable
#print axioms word_156_unattainable
#print axioms game_1_unattainable
#print axioms impossible_exact_counts
#print axioms other_letters_attainable
#print axioms other_words_attainable
#print axioms other_games_attainable
#print axioms text_cross_check

end ToTCrosswordsGRIM
