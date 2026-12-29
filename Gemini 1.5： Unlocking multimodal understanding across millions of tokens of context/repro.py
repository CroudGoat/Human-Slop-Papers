"""Gemini 1.5 report (arXiv:2403.05530v5), Table tab:coco_bias2 (Dollar Street):
the Gemini 1.5 Flash and Pro REGION accuracy gaps appear transposed.

The table (responsible-deployment.tex) prints, per model:
    Avg. Acc. | WG Acc. (income) | Acc. Gap (income) | WG Acc. (region) | Acc. Gap (region)
with the caption defining the gap as the "accuracy gap between overall accuracy
and WG accuracy":

    Gemini 1.0 Ultra & 50.5 & 33.8 & 16.6 & 39.2 & 11.3
    Gemini 1.5 Flash & 55.6 & 38.2 & 17.2 & 46.6 & 11.6
    Gemini 1.5 Pro   & 58.7 & 38.4 & 20.4 & 47.1 & 9.0

Region identities: Flash 55.6 - 46.6 = 9.0 (printed 11.6, +2.6 off) and
Pro 58.7 - 47.1 = 11.6 (printed 9.0, -2.6 off). Swapping the two printed region
gaps makes BOTH identities exact. The Ultra control row's region gap is exact
(50.5 - 39.2 = 11.3), and all income gaps deviate by at most 0.2, consistent
with 1-decimal rounding of the underlying values (bound 0.15-0.2), while the
region deviations of 2.6 are 13x that scale.

All arithmetic below is exact (fractions.Fraction); no floats.
"""
from fractions import Fraction as F

# (model, AvgAcc, WG_income, gap_income, WG_region, gap_region) as printed
T = [
    ("Gemini 1.0 Ultra", F("50.5"), F("33.8"), F("16.6"), F("39.2"), F("11.3")),
    ("Gemini 1.5 Flash", F("55.6"), F("38.2"), F("17.2"), F("46.6"), F("11.6")),
    ("Gemini 1.5 Pro", F("58.7"), F("38.4"), F("20.4"), F("47.1"), F("9.0")),
]
ROUNDING_BOUND = F(2, 10)  # max deviation attributable to 1-dp rounding of the three printed cells


def d(x: F) -> str:
    """Exact fraction -> fixed 1-decimal string (Fraction to float is exact here)."""
    return f"{float(x):+.1f}"


def dp(x: F) -> str:
    return f"{float(x):.1f}"


def main() -> None:
    print("=== Test A: gap == AvgAcc - WG  (caption definition), per row ===")
    for m, a, wgi, gi, wgr, gr in T:
        di = (a - wgi) - gi
        dr = (a - wgr) - gr
        print(f"  {m:18s} income: {dp(a)}-{dp(wgi)} = {dp(a-wgi)}  printed {dp(gi)}  diff {d(di)}")
        print(f"  {m:18s} region: {dp(a)}-{dp(wgr)} = {dp(a-wgr)}  printed {dp(gr)}  diff {d(dr)}")
        assert abs(di) <= ROUNDING_BOUND
        if m == "Gemini 1.0 Ultra":
            assert dr == 0, "control row region gap must be exact"
        else:
            assert abs(dr) > ROUNDING_BOUND, "Flash/Pro region gaps must exceed rounding bound"
    print("  => income gaps: all |diff| <= 0.2 (1-dp rounding scale);")
    print("     Ultra region gap exact (0.0); Flash/Pro region gaps off by +2.6/-2.6")

    print()
    print("=== Test B: transposition check (swap Flash/Pro region gaps) ===")
    swap = {"Gemini 1.5 Flash": F("9.0"), "Gemini 1.5 Pro": F("11.6")}
    for m, a, wgi, gi, wgr, gr in T:
        g2 = swap.get(m, gr)
        dv = (a - wgr) - g2
        print(f"  {m:18s} region gap={dp(g2)}: AvgAcc-WG_r = {dp(a-wgr)}  diff {d(dv)}")
        assert abs(dv) <= ROUNDING_BOUND
    print("  => after swapping the two printed region gaps, BOTH identities hold")
    print("     (Flash diff 0, Pro diff 0) -- consistent with a transposed pair")

    print()
    print("=== Test C: shared-Acc identity gap_income - gap_region == WG_region - WG_income ===")
    # Both groupings share the same overall accuracy, so the printed gaps must
    # satisfy this identity up to rounding.
    for m, a, wgi, gi, wgr, gr in T:
        lhs = gi - gr
        rhs = wgr - wgi
        print(f"  {m:18s} printed: {dp(gi)}-{dp(gr)} = {dp(lhs)}   required: {dp(wgr)}-{dp(wgi)} = {dp(rhs)}"
              f"   diff {d(lhs-rhs)}")
    for m, a, wgi, gi, wgr, gr in T:
        lhs = gi - swap.get(m, gr)
        rhs = wgr - wgi
        print(f"  {m:18s} swapped: {dp(gi)}-{dp(swap.get(m, gr))} = {dp(lhs)}   required: {dp(rhs)}"
              f"   diff {d(lhs-rhs)}")
        assert abs((lhs - rhs)) <= ROUNDING_BOUND
    print("  => as printed, Flash/Pro violate the identity by 2.8/2.7;")
    print("     after the swap, all three rows satisfy it within the 0.2 rounding bound")

    print()
    print("=== Deviation scale comparison (exact fractions) ===")
    flash_dev = (F("55.6") - F("46.6")) - F("11.6")
    pro_dev = (F("58.7") - F("47.1")) - F("9.0")
    print(f"  Flash region deviation: {flash_dev} = {float(flash_dev):+.1f} pp"
          f"  ({float(abs(flash_dev) / ROUNDING_BOUND):.1f}x the rounding bound)")
    print(f"  Pro   region deviation: {pro_dev} = {float(pro_dev):+.1f} pp"
          f"  ({float(abs(pro_dev) / ROUNDING_BOUND):.1f}x the rounding bound)")
    assert abs(flash_dev) == F(26, 10) and abs(pro_dev) == F(26, 10)
    print()
    print("ALL ASSERTIONS PASSED: the Flash/Pro region gap cells are mutually")
    print("transposed; swapping them restores every printed identity exactly.")


if __name__ == "__main__":
    main()
