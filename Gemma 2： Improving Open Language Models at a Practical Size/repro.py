#!/usr/bin/env python3
"""
FINDING 3 verification: Gemma 2 (arXiv 2408.00118, latest v3) Table 3,
"Average (8)" row.

The table caption states: "We report the average performance on the 8
benchmarks where we can compare with LLaMA-3" (the top block: MMLU, ARC-C,
GSM8K, AGIEval, DROP, BBH, Winogrande, HellaSwag).

The Gemma-2 2B column's "Average (8)" cell reports 50.0, but the exact mean
of the paper's own displayed scores is 50.125. With 1-decimal reporting, the
true mean of the unrounded scores must lie in [50.075, 50.175] (each input
contributes at most +/-0.05), which rounds to 50.1 (or 50.2), never 50.0.
All other columns in the same row match their computed means.
"""
from fractions import Fraction as F

cols = {
    # model: ([8 displayed scores], reported Average (8))
    "Gemma-1 2B": (["42.3","48.5","15.1","24.2","48.5","35.2","66.8","71.7"], "44.0"),
    "Gemma-2 2B": (["52.2","55.7","24.3","31.5","51.2","41.9","71.3","72.9"], "50.0"),
    "Mistral 7B": (["62.5","60.5","39.6","44.0","63.8","56.0","78.5","83.0"], "61.0"),
    "LLaMA-3 8B": (["66.6","59.2","45.7","45.9","58.4","61.1","76.1","82.0"], "61.9"),
    "Gemma-1 7B": (["64.4","61.1","51.8","44.9","56.3","59.0","79.0","82.3"], "62.4"),
    "Gemma-2 9B": (["71.3","68.4","68.6","52.8","69.4","68.2","80.6","81.9"], "70.2"),
    "Gemma-2 27B":(["75.2","71.4","74.0","55.1","74.2","74.9","83.7","86.4"], "74.4"),
}
print("Recompute mean of displayed 8 scores vs reported Average (8):")
print(f"{'model':13} {'reported':>8} {'exact mean':>11} {'bounds [mean-0.05, mean+0.05]':>32}  verdict")
bad = []
for m, (vals, rep) in cols.items():
    vals = [F(v) for v in vals]
    mean = sum(vals) / len(vals)
    rep = F(rep)
    lo, hi = mean - F(1, 20), mean + F(1, 20)  # input-rounding slack (+/-0.05)
    # a reported value r is consistent iff r is the 1-decimal rounding of some
    # value in [lo, hi], i.e. r-0.05 <= hi and r+0.05 > lo (generous closed bounds)
    ok = (rep - F(1, 20)) <= hi and (rep + F(1, 20)) >= lo
    if not ok:
        bad.append(m)
    print(f"{m:13} {float(rep):8.1f} {float(mean):11.4f} "
          f"[{float(lo):.3f}, {float(hi):.3f}]  "
          f"{'MATCH' if ok else '*** VIOLATION (reported value unattainable) ***'}")

print("\nFocus: Gemma-2 2B sum = " +
      str(sum(F(v) for v in cols['Gemma-2 2B'][0])) +
      " over 8 scores -> exact mean = " +
      str(sum(F(v) for v in cols['Gemma-2 2B'][0]) / 8) +
      " = 50.125; any value rounding to 50.0 must be < 50.05,")
print("but input rounding bounds force the true mean >= 50.075 -> 50.0 is impossible; 50.1 required.")
assert bad == ["Gemma-2 2B"]
