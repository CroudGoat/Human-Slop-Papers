#!/usr/bin/env python3
"""Rebuild the Table 2 "Average" row of AGIEval (arXiv:2304.06364v2) from its task rows.

The table caption says "Performance of LLMs on 20 tasks", but 21 task rows are
printed. Every value below was read out of the v2 PDF text of Table 2, and every
mean is computed with exact fractions.Fraction arithmetic.
"""
from fractions import Fraction as F

TASKS = [
    "AQuA-RAT", "MATH", "LogiQA (English)", "LogiQA (Chinese)", "JEC-QA-KD",
    "JEC-QA-CA", "LSAT-AR", "LSAT-LR", "LSAT-RC", "SAT-Math", "SAT-English",
    "SAT-English (w/o Psg.)", "GK-Cn", "GK-En", "GK-geography", "GK-history",
    "GK-biology", "GK-chemistry", "GK-physics", "GK-Math-QA", "GK-Math-Cloze",
]

COLUMNS = [
    ("Zero-shot TD-003",
     ["29.9", "11.9", "22.7", "40.3", "21.9", "21.0", "21.7", "47.5", "64.7",
      "35.5", "74.8", "38.4", "43.9", "81.4", "53.3", "47.3", "40.5", "27.1",
      "22.0", "28.2", "17.0"], "38.1"),
    ("Zero-shot ChatGPT",
     ["31.9", "26.4", "35.0", "41.0", "21.1", "22.0", "24.4", "52.6", "65.4",
      "42.7", "81.1", "44.2", "39.0", "84.9", "59.8", "59.7", "52.9", "38.7",
      "33.0", "36.5", "7.6"], "42.9"),
    ("Zero-shot GPT-4",
     ["40.6", "35.7", "49.3", "58.8", "33.4", "31.1", "35.2", "80.6", "85.9",
      "64.6", "88.8", "51.0", "53.3", "91.9", "76.9", "77.4", "75.7", "51.7",
      "39.0", "47.0", "16.1"], "56.4"),
    ("CoT TD-003",
     ["42.1", "19.1", "36.9", "36.7", "18.4", "16.7", "23.9", "50.0", "57.6",
      "54.6", "75.7", "44.2", "35.4", "83.0", "48.7", "37.0", "30.0", "24.6",
      "18.5", "28.8", "4.2"], "37.4"),
    ("CoT ChatGPT",
     ["55.9", "31.9", "39.9", "38.9", "21.2", "19.6", "22.6", "52.6", "62.1",
      "70.9", "77.7", "45.6", "33.7", "84.3", "55.8", "50.2", "42.4", "33.8",
      "29.5", "33.3", "5.1"], "43.2"),
    ("CoT GPT-4",
     ["73.2", "47.7", "57.8", "57.5", "31.9", "29.8", "34.4", "80.6", "85.1",
      "95.0", "85.9", "25.2", "44.7", "92.5", "72.4", "76.5", "71.9", "52.2",
      "45.5", "50.7", "15.3"], "58.4"),
]

assert len(TASKS) == 21


def rounds_to(value, printed):
    """True when `value` can be displayed as `printed` to one decimal."""
    shown = F(printed)
    return shown - F(1, 20) <= value <= shown + F(1, 20)


print("AGIEval (arXiv:2304.06364v2) Table 2: Average row rebuilt from the printed task rows")
print("=" * 92)
print("caption: 'Performance of LLMs on 20 tasks ...'; task rows actually printed: %d"
      % len(TASKS))
print()
print("%-18s %8s %10s %12s %10s  %s" %
      ("column", "printed", "row sum", "exact mean", "deviation", "verdict"))

violations = []
twenty_row = []
for name, values, printed in COLUMNS:
    scores = [F(v) for v in values]
    assert len(scores) == len(TASKS)
    total = sum(scores)
    mean = total / len(scores)
    deviation = mean - F(printed)
    ok = rounds_to(mean, printed)
    if not ok:
        violations.append(name)
        for i, score in enumerate(scores):
            if rounds_to((total - score) / 20, printed):
                twenty_row.append((name, TASKS[i], score))
    print("%-18s %8s %10.2f %12.4f %+10.4f  %s" %
          (name, printed, float(total), float(mean), float(deviation),
           "MATCH" if ok else "VIOLATION (printed value unattainable)"))
print()

assert violations == ["Zero-shot TD-003"], violations
print("Zero-shot TD-003: 791.00 / 21 = %.6f, and the rounding interval of 38.1 is" % (791 / 21))
print("  [38.05, 38.15); every mean consistent with the printed cells is at most")
print("  %.4f, so no assignment of the unrounded scores can print 38.1." % (791 / 21 + 0.05))
print()

print("Twenty-row means (one task dropped) that would print 38.1:")
for name, task, score in twenty_row:
    print("  drop %-12s (%4.1f) -> mean %.4f" % (task, float(score), float((791 - score) / 20)))
print("  a twenty-task divisor is exactly what the caption claims; the table prints 21 rows")
print()

print("Control: the five other columns are the 21-row means, so the row is internally")
print("consistent apart from the single zero-shot TD-003 cell.")
