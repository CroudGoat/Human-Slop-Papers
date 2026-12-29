#!/usr/bin/env python3
"""Audit Table 4 of arXiv:2403.17297v1 (InternLM2), the capability-specific
enhancement-training data mix.

The table prints three category rows plus a Total row, with a Tokens(B) column and
a Ratio(%) column. Every value below was read out of the v1 PDF text; the shares
are computed with exact fractions.Fraction arithmetic.
"""
from fractions import Fraction as F

ROWS = [
    ("Retrieved Stem Data", "15.97"),
    ("Retrieved Special Domain Data", "2.17"),
    ("Selected High Quality Data", "6.26"),
]
PRINTED_TOTAL = F("24.40")
PRINTED_RATIO = [F("65"), F("8"), F("26")]
PRINTED_RATIO_TOTAL = F("100")

tokens = [F(v) for _, v in ROWS]
total = sum(tokens)
shares = [value / total * 100 for value in tokens]

print("InternLM2 (arXiv:2403.17297v1) Table 4: capability-specific enhancement data")
print("=" * 86)
print("%-32s %10s %14s %10s %10s" %
      ("category", "Tokens(B)", "exact share %", "printed %", "delta"))
for (name, _), value, share, ratio in zip(ROWS, tokens, shares, PRINTED_RATIO):
    print("%-32s %10.2f %14.4f %10.0f %+10.4f" %
          (name, float(value), float(share), float(ratio), float(ratio - share)))
print("%-32s %10.2f %14.4f %10.0f" %
      ("Total", float(total), 100.0, float(PRINTED_RATIO_TOTAL)))
print()

print("Token column versus printed Total:")
print("  15.97 + 2.17 + 6.26 = %.2f, printed Total %.2f -> %s"
      % (float(total), float(PRINTED_TOTAL),
         "consistent" if total == PRINTED_TOTAL else "INCONSISTENT"))
assert total == PRINTED_TOTAL
print()

ratio_sum = sum(PRINTED_RATIO)
print("Ratio column versus printed Total:")
print("  65 + 8 + 26 = %.0f, printed Total %.0f -> %s"
      % (float(ratio_sum), float(PRINTED_RATIO_TOTAL),
         "consistent" if ratio_sum == PRINTED_RATIO_TOTAL else "INCONSISTENT"))
assert ratio_sum != PRINTED_RATIO_TOTAL
print("  the exact shares always add up to 100% of the printed total, so the printed")
print("  integers must as well; here they fall one short.")
print()

print("Per-row rounding check (half-up to the nearest integer):")
for (name, _), share, ratio in zip(ROWS, shares, PRINTED_RATIO):
    nearest = int(share + F(1, 2))
    print("  %-32s %8.4f%% -> nearest integer %2d, printed %2.0f  %s"
          % (name, float(share), nearest, float(ratio),
             "ok" if nearest == int(ratio) else "OFF BY ONE"))
print()

share = shares[1]
assert share == F(1085, 122)
print("The single wrong cell is Retrieved Special Domain Data:")
print("  2.17 / 24.40 = %s = %.6f%%, printed 8 instead of 9." % (share, float(share)))
print("Rounding that cell to 9 makes the column 65 + 9 + 26 = 100, matching the")
print("printed Total of 100.")
print()

print("Robustness: allow one unit of slop on both printed inputs.")
low_t, high_t = F("2.165"), F("2.175")
low_total, high_total = F("24.395"), F("24.405")
low_share = low_t / high_total * 100
high_share = high_t / low_total * 100
print("  t in [2.165, 2.175], total in [24.395, 24.405] -> share in [%.4f%%, %.4f%%]"
      % (float(low_share), float(high_share)))
assert low_share > F("8.85") and high_share < F("8.95")
print("  every value in that range rounds to 9, so the printed 8 survives no")
print("  plausible re-rounding of the token counts.")
