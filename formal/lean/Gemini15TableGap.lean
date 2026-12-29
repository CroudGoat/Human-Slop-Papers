import Std

/- # Gemini 1.5 report Table tab:coco_bias2: transposed region accuracy gaps (arXiv:2403.05530v5)
Verdict: BENCHMARK/TABLE BUG. The Dollar Street table prints, per model,
(Avg. Acc., WG income, gap income, WG region, gap region) with the caption defining
the gap as the "accuracy gap between overall accuracy and WG accuracy":

    Gemini 1.0 Ultra: 50.5, 33.8, 16.6, 39.2, 11.3
    Gemini 1.5 Flash: 55.6, 38.2, 17.2, 46.6, 11.6
    Gemini 1.5 Pro:   58.7, 38.4, 20.4, 47.1,  9.0

The Flash/Pro REGION gaps look transposed: 55.6 - 46.6 = 9.0 is printed as 11.6
and 58.7 - 47.1 = 11.6 is printed as 9.0 (2.6 each in magnitude); swapping the two
printed cells makes both identities exact. Controls: the Ultra region gap 50.5 - 39.2
= 11.3 is exact as printed, and all income gaps deviate by at most 0.2, the scale
attributable to 1-decimal rounding of the underlying values. -/

namespace Gemini15TableGap

/-- Caption identity for the region grouping: gap = Avg. Acc. - WG (region).
Flash: 55.6 - 46.6 = 9.0, but the printed region gap is 11.6 (deviation +2.6). -/
theorem flash_region_gap_mismatch :
    (556 : Rat) / 10 - 466 / 10 = 90 / 10 ∧
    (116 : Rat) / 10 - (556 / 10 - 466 / 10) = 26 / 10 := by
  decide +kernel

/-- Pro: 58.7 - 47.1 = 11.6, but the printed region gap is 9.0 (deviation -2.6). -/
theorem pro_region_gap_mismatch :
    (587 : Rat) / 10 - 471 / 10 = 116 / 10 ∧
    (587 : Rat) / 10 - 471 / 10 - 90 / 10 = 26 / 10 := by
  decide +kernel

/-- Swapping the two printed region gaps (Flash gets 9.0, Pro gets 11.6) makes
BOTH caption identities exact -- consistent with a transposed pair of cells. -/
theorem swap_restores_both_identities :
    (556 : Rat) / 10 - 466 / 10 = 90 / 10 ∧
    (587 : Rat) / 10 - 471 / 10 = 116 / 10 := by
  decide +kernel

/-- Control: the Gemini 1.0 Ultra region gap is exact as printed. -/
theorem control_ultra_region_gap_exact :
    (505 : Rat) / 10 - 392 / 10 = 113 / 10 := by
  decide +kernel

/-- All three income gaps deviate from the caption identity by at most 0.2,
the 1-decimal rounding scale (each of Avg/WG/gap printed to 1 dp). -/
theorem income_gaps_within_rounding :
    (505 : Rat) / 10 - 338 / 10 - 166 / 10 = 1 / 10 ∧
    (556 : Rat) / 10 - 382 / 10 - 172 / 10 = 2 / 10 ∧
    (587 : Rat) / 10 - 384 / 10 - 204 / 10 = -1 / 10 ∧
    1 / 10 ≤ 2 / 10 ∧ 2 / 10 ≤ 2 / 10 ∧ -2 / 10 ≤ -1 / 10 := by
  decide +kernel

/-- The region gap deviations are 13x the rounding scale. -/
theorem region_deviations_exceed_rounding :
    2 / 10 < 26 / 10 ∧
    (116 : Rat) / 10 - (556 / 10 - 466 / 10) = 26 / 10 ∧
    (587 : Rat) / 10 - 471 / 10 - 90 / 10 = 26 / 10 := by
  decide +kernel

/-- Shared-Avg identity: both groupings use the same overall accuracy, so
gap_income - gap_region must equal WG_region - WG_income up to rounding.
As printed, Flash/Pro violate it by -2.8/+2.7. -/
theorem shared_acc_identity_printed_violated :
    (172 : Rat) / 10 - 116 / 10 - (466 / 10 - 382 / 10) = -28 / 10 ∧
    (204 : Rat) / 10 - 90 / 10 - (471 / 10 - 384 / 10) = 27 / 10 ∧
    2 / 10 < 28 / 10 ∧ 2 / 10 < 27 / 10 := by
  decide +kernel

/-- After the swap, all three rows satisfy the shared-Avg identity within the
0.2 rounding bound (Ultra -0.1, Flash -0.2, Pro +0.1). -/
theorem shared_acc_identity_swapped_ok :
    (172 : Rat) / 10 - 90 / 10 - (466 / 10 - 382 / 10) = -2 / 10 ∧
    (204 : Rat) / 10 - 116 / 10 - (471 / 10 - 384 / 10) = 1 / 10 ∧
    -2 / 10 ≤ -2 / 10 ∧ -2 / 10 ≤ 1 / 10 := by
  decide +kernel

#print axioms flash_region_gap_mismatch
#print axioms pro_region_gap_mismatch
#print axioms swap_restores_both_identities
#print axioms control_ultra_region_gap_exact
#print axioms income_gaps_within_rounding
#print axioms region_deviations_exceed_rounding
#print axioms shared_acc_identity_printed_violated
#print axioms shared_acc_identity_swapped_ok

end Gemini15TableGap
