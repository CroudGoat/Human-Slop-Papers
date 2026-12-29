#!/usr/bin/env python3
"""Rebuild the Average row of Table 13 in arXiv:2407.10671v4 (Qwen2).

Table 13 is the multilingual human evaluation on p.17: ten language rows and five
model columns, scored from 1 to 5 and printed to two decimals. Every value below
was read out of the v4 PDF text; all means use exact fractions.Fraction arithmetic.
"""
from fractions import Fraction as F
from itertools import combinations

LANGUAGES = ["Arabic", "French", "Indonesian", "Japanese", "Korean", "Portuguese",
             "Russian", "Spanish", "Thai", "Vietnamese"]

COLUMNS = [
    ("GPT-3.5-Turbo-1106",
     ["2.52", "3.47", "3.56", "2.75", "2.37", "3.37", "3.24", "4.07", "3.38", "3.90"],
     "3.16"),
    ("GPT-4-Turbo-0409",
     ["3.44", "4.19", "4.09", "3.68", "4.24", "3.86", "4.27", "4.08", "4.11", "3.84"],
     "3.98"),
    ("GPT-4o-0513",
     ["3.55", "4.16", "4.39", "3.72", "4.40", "3.89", "4.32", "4.26", "4.09", "4.14"],
     "4.09"),
    ("Claude-3-Opus-0229",
     ["4.15", "4.23", "4.40", "3.85", "4.23", "4.09", "4.25", "4.31", "4.01", "3.98"],
     "4.15"),
    ("Qwen2-72B-Instruct",
     ["3.86", "4.01", "3.83", "3.63", "4.14", "3.97", "4.15", "4.10", "3.75", "3.91"],
     "3.93"),
]

JOINT = F(1, 100)   # 0.005 of input rounding plus 0.005 of two-decimal printing


def compatible(printed, exact):
    return exact - JOINT <= printed <= exact + JOINT


def rounds_to(value, printed):
    return F(printed) - F(1, 200) <= value <= F(printed) + F(1, 200)


print("Qwen2 (arXiv:2407.10671v4) Table 13: Average row rebuilt from the ten language rows")
print("=" * 88)
print("%-22s %8s %9s %12s %10s  %s" %
      ("column", "printed", "row sum", "exact mean", "deviation", "verdict"))

violations = []
for name, values, printed in COLUMNS:
    scores = [F(v) for v in values]
    assert len(scores) == len(LANGUAGES)
    total = sum(scores)
    mean = total / len(scores)
    ok = compatible(F(printed), mean)
    if not ok:
        violations.append(name)
    print("%-22s %8s %9.2f %12.4f %+10.4f  %s" %
          (name, printed, float(total), float(mean), float(mean - F(printed)),
           "MATCH" if ok else "VIOLATION (printed value unattainable)"))
print()

assert violations == ["GPT-3.5-Turbo-1106"], violations
scores = [F(v) for v in COLUMNS[0][1]]
total, mean = sum(scores), sum(scores) / 10
print("GPT-3.5-Turbo-1106: sum %s over 10 languages = %s = %.4f" % (total, mean, float(mean)))
print("  input rounding keeps the true mean in [%.4f, %.4f]; printing 3.16 needs"
      % (float(mean - F(1, 200)), float(mean + F(1, 200))))
print("  a mean in [3.155, 3.165), which is disjoint.")
print()

print("No nine-language mean reproduces 3.16; some eight-language subsets do:")
for size in (9, 8):
    hits = []
    for dropped in combinations(range(10), 10 - size):
        kept = [i for i in range(10) if i not in dropped]
        value = sum(scores[i] for i in kept) / len(kept)
        if rounds_to(value, "3.16"):
            hits.append(([LANGUAGES[i] for i in dropped], float(value)))
    if hits:
        for dropped, value in hits:
            print("  %d languages (drop %s) -> %.4f"
                  % (size, ", ".join(dropped), value))
    else:
        print("  %d languages: no subset reaches [3.155, 3.165)" % size)
print()

print("Control: the other four columns are reachable from their own ten printed scores,")
print("so the row is internally consistent apart from the single GPT-3.5 cell.")
