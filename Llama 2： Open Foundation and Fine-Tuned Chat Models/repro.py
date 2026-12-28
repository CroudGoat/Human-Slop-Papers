#!/usr/bin/env python3
"""
FINDING 1 verification: Llama 2 paper (arXiv 2307.09288) Table 4 "Math" column.

Claim in paper (templateArxiv.tex, Table 4 caption context):
    "MATH. We report the average of the GSM8K (8 shot) and MATH (4 shot)
     benchmarks at top 1."

Appendix Table (appendix.tex, tab:math, caption "maj1@1 is reported") supplies
the per-benchmark scores. Every row of Table 4's Math column is checked
against avg(GSM8K, MATH) with exact Fraction arithmetic. Tolerance: +/-0.05
(1-decimal reporting of inputs/outputs).

Result: 10 of 12 rows match; Llama 2 7B and 13B rows report the GSM8K-only
score instead of the defined average (deviation 6.05 and 12.4 points).
"""
from fractions import Fraction as F

# rows: model, size, [Table4 Math reported, appendix GSM8K, appendix MATH]
rows = [
    ("MPT",     "7B",  "4.9",  "6.8",  "3.0"),
    ("MPT",     "30B", "9.1",  "15.2", "3.1"),
    ("Falcon",  "7B",  "4.6",  "6.8",  "2.3"),
    ("Falcon",  "40B", "12.6", "19.6", "5.5"),
    ("Llama1",  "7B",  "6.95", "11.0", "2.9"),
    ("Llama1",  "13B", "10.9", "17.8", "3.9"),
    ("Llama1",  "33B", "21.4", "35.6", "7.1"),
    ("Llama1",  "65B", "30.8", "50.9", "10.6"),
    ("Llama2",  "7B",  "14.6", "14.6", "2.5"),
    ("Llama2",  "13B", "28.7", "28.7", "3.9"),
    ("Llama2",  "34B", "24.2", "42.2", "6.24"),
    ("Llama2",  "70B", "35.2", "56.8", "13.5"),
]

print(f"{'model':8} {'size':4} {'reported':>9} {'avg(GSM8K,MATH)':>16} "
      f"{'dev':>6}  verdict  (tolerance 0.05)")
violations = []
for m, s, rep, g, mh in rows:
    rep, g, mh = F(rep), F(g), F(mh)
    avg = (g + mh) / 2
    dev = rep - avg
    ok = abs(dev) <= F(1, 20)
    if not ok:
        violations.append((m, s))
    note = ""
    if m == "Llama2" and s in ("7B", "13B") and rep == g:
        note = "  <-- equals GSM8K-only score, not the average"
    print(f"{m:8} {s:4} {float(rep):9.2f} {float(avg):16.4f} {float(dev):6.2f}  "
          f"{'MATCH' if ok else '*** VIOLATION ***'}{note}")

print()
print("Sanity: the same Table 4 rows' 'Code' column = avg(HumanEval, MBPP pass@1):")
code = [
    ("Llama2", "7B",  "16.8", "12.8", "20.8"),
    ("Llama2", "13B", "24.5", "18.3", "30.6"),
    ("Llama2", "34B", "27.8", "22.6", "33.0"),
    ("Llama2", "70B", "37.5", "29.9", "45.0"),
]
for m, s, rep, he, mbpp in code:
    rep, he, mbpp = F(rep), F(he), F(mbpp)
    avg = (he + mbpp) / 2
    print(f"{m:8} {s:4} reported={float(rep):5.2f} avg={float(avg):6.3f} "
          f"{'MATCH' if abs(rep-avg) <= F(1,20) else '*** VIOLATION ***'}")
assert violations == [("Llama2", "7B"), ("Llama2", "13B")]
assert all(abs(F(r) - (F(h) + F(b)) / 2) <= F(1, 20) for _, _, r, h, b in code)
