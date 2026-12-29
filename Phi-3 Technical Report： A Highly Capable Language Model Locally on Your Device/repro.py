#!/usr/bin/env python3
"""Rebuild the Average row of the p.6 benchmark table in arXiv:2404.14219v4 (Phi-3).

The unnamed table (label ``tbl:benchmarks``) lists 20 benchmarks in rows and nine
models in columns; its last row is "Average". Every printed score below was read
out of the v4 PDF text, and every mean is exact fractions.Fraction arithmetic.
"""
from fractions import Fraction as F

BENCHMARKS = [
    "MMLU", "HellaSwag", "ANLI", "GSM-8K", "MATH", "MedQA", "AGIEval", "TriviaQA",
    "Arc-C", "Arc-E", "PIQA", "SociQA", "BigBench-Hard", "WinoGrande", "OpenBookQA",
    "BoolQ", "CommonSenseQA", "TruthfulQA", "HumanEval", "MBPP",
]

COLUMNS = [
    ("Phi-3-mini 3.8b",
     ["68.8", "76.7", "52.8", "82.5", "41.3", "53.8", "37.5", "64.0", "84.9", "94.6",
      "84.2", "76.6", "71.7", "70.8", "83.2", "77.2", "80.2", "65.0", "58.5", "70.0"],
     "69.7"),
    ("Phi-3-small 7b",
     ["75.7", "77.0", "58.1", "89.6", "34.6", "65.4", "45.1", "58.1", "90.7", "97.0",
      "86.9", "79.2", "79.1", "81.5", "88.0", "84.8", "80.0", "70.2", "61.0", "71.7"],
     "73.6"),
    ("Phi-3-medium 14b",
     ["78.0", "82.4", "55.8", "91.0", "53.1", "69.9", "50.2", "73.9", "91.6", "97.7",
      "87.9", "80.2", "81.4", "81.5", "87.4", "86.5", "82.8", "75.1", "62.2", "75.2"],
     "76.7"),
    ("Mistral 7b",
     ["61.7", "58.5", "47.1", "46.4", "15.0", "50.0", "35.1", "75.2", "78.6", "90.6",
      "77.7", "74.6", "57.3", "54.2", "79.8", "72.2", "72.6", "53.0", "28.0", "50.8"],
     "58.9"),
    ("Gemma 7b",
     ["63.6", "49.8", "48.7", "59.8", "13.6", "49.6", "42.1", "72.3", "78.3", "91.4",
      "78.1", "65.5", "59.6", "55.6", "78.6", "66.0", "76.2", "52.1", "34.1", "51.5"],
     "59.3"),
    ("Llama-3-In 8b",
     ["66.5", "71.1", "57.3", "77.4", "28.2", "60.5", "42.0", "67.7", "82.8", "93.4",
      "75.7", "73.9", "51.5", "65.0", "82.6", "80.9", "79.0", "63.2", "60.4", "67.7"],
     "67.3"),
    ("Mixtral 8x7b",
     ["70.5", "70.4", "55.2", "64.7", "11.1", "62.2", "45.2", "82.2", "87.3", "95.6",
      "86.0", "75.9", "69.7", "62.0", "85.8", "77.6", "78.1", "60.1", "37.8", "60.2"],
     "66.8"),
    ("GPT-3.5 v1106",
     ["71.4", "78.8", "58.1", "78.1", "45.3", "63.4", "48.4", "85.8", "87.4", "96.3",
      "86.6", "68.3", "68.32", "68.8", "86.0", "79.1", "79.6", "85.8", "62.2", "77.8"],
     "72.8"),
]

LIMIT = F(1, 10)   # 0.05 of input rounding plus 0.05 of one-decimal printing


def compatible(printed, exact):
    """The printed value is reachable iff its rounding window meets exact +/- 0.05."""
    return exact - LIMIT <= printed <= exact + LIMIT


print("Phi-3 (arXiv:2404.14219v4) p.6 benchmark table: Average row rebuilt from 20 rows")
print("=" * 90)
print("%-17s %8s %10s %12s %10s  %s" %
      ("column", "printed", "row sum", "exact mean", "deviation", "verdict"))

violations = []
for name, values, printed in COLUMNS:
    scores = [F(v) for v in values]
    assert len(scores) == len(BENCHMARKS)
    total = sum(scores)
    mean = total / len(scores)
    ok = compatible(F(printed), mean)
    if not ok:
        violations.append(name)
    print("%-17s %8s %10.2f %12.4f %+10.4f  %s" %
          (name, printed, float(total), float(mean), float(mean - F(printed)),
           "MATCH" if ok else "VIOLATION (printed value unattainable)"))
print()

assert violations == ["Phi-3-medium 14b", "GPT-3.5 v1106"], violations
for name, values, printed in COLUMNS:
    if name not in violations:
        continue
    scores = [F(v) for v in values]
    total, mean = sum(scores), sum(scores) / 20
    lo, hi = mean - F(1, 20), mean + F(1, 20)
    print("%s: sum %s over 20 = %s = %.4f" % (name, total, mean, float(mean)))
    print("  input rounding keeps the true mean in [%.4f, %.4f]; printing %s needs"
          % (float(lo), float(hi), printed))
    print("  a mean in [%.3f, %.3f), which is disjoint."
          % (float(F(printed) - F(1, 20)), float(F(printed) + F(1, 20))))
print()

print("Dropping one row cannot rescue either column:")
for name, values, printed in COLUMNS:
    if name not in violations:
        continue
    scores = [F(v) for v in values]
    total = sum(scores)
    hits = [BENCHMARKS[i] for i in range(20)
            if compatible(F(printed), (total - scores[i]) / 19)]
    print("  %-17s 19-row means that would print %s: %s"
          % (name, printed, hits if hits else "none"))
print()

print("Cell-precision anomalies in the same row:")
for name, values, printed in COLUMNS:
    odd = [BENCHMARKS[i] for i, v in enumerate(values) if len(v.split(".")[1]) != 1]
    if odd:
        print("  %-17s cells with more than one decimal: %s"
              % (name, ", ".join("%s=%s" % (b, values[BENCHMARKS.index(b)]) for b in odd)))
print()

print("Control: the other six columns are reachable from their own 20 printed scores,")
print("so the row is internally consistent apart from the two cells above.")
