#!/usr/bin/env python3
"""Cross-check the validator accuracies of GPQA (arXiv:2311.12022v1).

The v1 PDF prints the same six (subset, validator) accuracies in two places:

  * Table 2 (``tab:split_acc``), p.5  - counts, expert accuracy, non-expert accuracy
  * Table 5 (``table:baselines``), p.9 - baseline accuracies plus two human-validator rows
  * Table 3 (``tab:domains``), p.6     - per-domain counts and accuracies of the 546-question
                                         extended set, which pins the extended-set value

All arithmetic is exact fractions.Fraction.
"""
from fractions import Fraction as F

SUBSETS = [("Extended", 546), ("Main", 448), ("Diamond", 198)]

TABLE2 = {
    "Extended": ("64.8", "34.1"),
    "Main": ("71.9", "30.4"),
    "Diamond": ("81.3", "22.1"),
}
TABLE5 = {
    "Extended": ("65.4", "33.9"),
    "Main": ("72.5", "30.5"),
    "Diamond": ("81.2", "21.9"),
}

# Table 3: per-domain question counts and accuracies of the extended set (v1).
DOMAINS = [
    ("Biology", 105, "66.7", "43.2", "23.5"),
    ("Physics", 227, "57.3", "32.5", "24.8"),
    ("Chemistry", 214, "72.0", "31.4", "40.6"),
]

HALF = F(1, 20)   # one unit in the last printed decimal, halved

print("GPQA (arXiv:2311.12022v1): Table 2 vs Table 5 validator accuracies")
print("=" * 84)
print("%-10s %-9s %9s %9s %9s  %s" %
      ("subset", "validator", "Table 2", "Table 5", "delta", "verdict"))
disagreements = 0
for name, _ in SUBSETS:
    for idx, kind in enumerate(("expert", "non-expert")):
        a = F(TABLE2[name][idx])
        b = F(TABLE5[name][idx])
        if a != b:
            disagreements += 1
        print("%-10s %-9s %9s %9s %+9.2f  %s" %
              (name, kind, TABLE2[name][idx], TABLE5[name][idx], float(b - a),
               "DISAGREE" if a != b else "same"))
print()
print("cells that disagree: %d of 6" % disagreements)
assert disagreements == 6
print()

counts = [F(c) for _, c, _, _, _ in DOMAINS]
print("Table 3 arbitration of the extended-set value")
print("-" * 84)
print("domain counts: %s sum = %d (printed extended-set size 546)"
      % (" + ".join(str(int(c)) for c in counts), int(sum(counts))))
assert sum(counts) == 546

for idx, kind in enumerate(("expert", "non-expert")):
    key = 2 if idx == 0 else 3
    values = [F(row[key]) for row in DOMAINS]
    weighted = sum(c * v for c, v in zip(counts, values)) / sum(counts)
    lo, hi = weighted - HALF, weighted + HALF
    print()
    print("%s: 105*%s + 227*%s + 214*%s over 546 = %.6f" %
          (kind, float(values[0]), float(values[1]), float(values[2]), float(weighted)))
    print("  one-decimal rounding of the domain cells keeps the extended-set value in "
          "[%.4f, %.4f]" % (float(lo), float(hi)))
    for label, table in (("Table 2", TABLE2["Extended"][idx]),
                         ("Table 5", TABLE5["Extended"][idx])):
        reported = F(table)
        compatible = (reported - HALF) <= hi and lo <= (reported + HALF)
        print("  %s prints %-5s -> %s" %
              (label, table, "reachable" if compatible else "EXCLUDED by the domain breakdown"))
    assert (F(TABLE2["Extended"][idx]) - HALF) <= hi
    assert not ((F(TABLE5["Extended"][idx]) - HALF) <= hi and lo <= F(TABLE5["Extended"][idx]) + HALF)

print()
print("Table 3 delta column (expert minus non-expert) is self-consistent:")
for name, count, expert, nonexpert, delta in DOMAINS:
    exact = F(expert) - F(nonexpert)
    print("  %-10s %5s - %5s = %5.1f  printed %5s  %s" %
          (name, expert, nonexpert, float(exact), delta,
           "ok" if exact == F(delta) else "MISMATCH"))
    assert exact == F(delta)

print()
print("Conclusion: the two tables disagree on all six validator cells; Table 3's domain")
print("breakdown, whose counts add up to the printed 546, admits Table 2's extended-set")
print("numbers and excludes Table 5's. The main and diamond cells have no third table,")
print("so there the observation is the pairwise disagreement only.")
