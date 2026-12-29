#!/usr/bin/env python3
"""GPT-4 Technical Report (arXiv:2303.08774v6), Table 10 (Appendix C.1), row:

    USA Biolympiad Semifinal Exam 2020 | 150 questions | 3.00% contamination
    | 58.17% overall | 58.17% non-contaminated | 28.89% contaminated-only

(A) GRIM-style count test: 3.00% of 150 questions is 4.5 questions, so no
    integer contaminated count k in {0, ..., 150} can print 3.00% at the
    table's 0.01 precision (nearest feasible values 4/150 = 2.67% and
    5/150 = 3.33%). Across the whole 49-row table this row is the only one
    that admits no exact integer count.

(B) Partition test (independent of scoring granularity): the row prints
    contaminated-only 28.89% BELOW non-contaminated 58.17%, yet the printed
    overall is 58.17% -- a digit-for-digit copy of the non-contaminated score.
    For any positive contamination weight w, overall = w*28.89 + (1-w)*58.17
    < 58.17 strictly; with the row's own w = 3.00% the mixture is 57.2916%.

Exact fractions.Fraction arithmetic only.
"""
from fractions import Fraction as F

TABLE10 = [  # name, #questions, contamination % (all 49 rows, as printed)
    ("Graduate Record Examination (GRE) Writing", 2, "100.00"),
    ("AP English Literature and Composition (FRQ)", 3, "100.00"),
    ("AP English Language and Composition (FRQ)", 3, "100.00"),
    ("AP English Literature and Composition (MCQ)", 55, "81.82"),
    ("AP US History (FRQ)", 5, "80.00"),
    ("AP US History (MCQ)", 55, "63.64"),
    ("AP World History (FRQ)", 5, "60.00"),
    ("AP English Language and Composition (MCQ)", 45, "53.33"),
    ("LSAT (MCQ)", 100, "39.00"),
    ("Graduate Record Examination (GRE) Quantitative", 40, "35.00"),
    ("AP Art History (FRQ)", 6, "33.33"),
    ("AP World History (MCQ)", 55, "27.27"),
    ("Graduate Record Examination (GRE) Verbal", 40, "25.00"),
    ("AP US Government (FRQ)", 4, "25.00"),
    ("AP Physics 2 (FRQ)", 4, "25.00"),
    ("AP US Government (MCQ)", 55, "23.64"),
    ("SAT EBRW - Reading Portion", 52, "23.08"),
    ("MKSAP Questions (MCQ)", 1080, "18.52"),
    ("AP Chemistry (MCQ)", 60, "18.33"),
    ("AP Statistics (FRQ)", 6, "16.67"),
    ("AP Psychology (MCQ)", 100, "16.00"),
    ("AP Chemistry (FRQ)", 7, "14.29"),
    ("AP Macroeconomics (MCQ)", 30, "13.33"),
    ("AP Statistics (MCQ)", 40, "10.00"),
    ("Certified Sommelier (theory knowledge)", 298, "8.72"),
    ("SAT Math (MCQ)", 58, "6.90"),
    ("AP Calculus BC (MCQ)", 45, "6.67"),
    ("AP Environmental Science (MCQ)", 80, "6.25"),
    ("Introductory Sommelier (theory knowledge)", 296, "5.41"),
    ("USNCO Local Section Exam 2022", 60, "5.00"),
    ("Advanced Sommelier, (theory knowledge)", 385, "4.16"),
    ("AMC 12", 25, "4.00"),
    ("AMC 10", 25, "4.00"),
    ("AP Microeconomics (MCQ)", 30, "3.33"),
    ("USA Biolympiad Semifinal Exam 2020", 150, "3.00"),
    ("AP Biology (MCQ)", 60, "1.67"),
    ("AP Art History (MCQ)", 80, "1.25"),
    ("Uniform Bar Exam (MBE+MEE+MPT)", 400, "0.00"),
    ("SAT EBRW - Writing Portion", 44, "0.00"),
    ("Leetcode (medium)", 80, "0.00"),
    ("Leetcode (hard)", 45, "0.00"),
    ("Leetcode (easy)", 41, "0.00"),
    ("AP Psychology (FRQ)", 2, "0.00"),
    ("AP Physics 2 (MCQ)", 45, "0.00"),
    ("AP Microeconomics (FRQ)", 3, "0.00"),
    ("AP Macroeconomics (FRQ)", 3, "0.00"),
    ("AP Environmental Science (FRQ)", 3, "0.00"),
    ("AP Calculus BC (FRQ)", 6, "0.00"),
    ("AP Biology (FRQ)", 6, "0.00"),
]


def main() -> None:
    print("GPT-4 Technical Report (arXiv:2303.08774v6), Table 10 (App. C.1)")
    print("row as printed: USA Biolympiad Semifinal Exam 2020, 150 questions,")
    print("  3.00% contamination, overall 58.17%, non-contaminated 58.17%,")
    print("  contaminated-only 28.89%")
    print()

    n, pct = 150, F("3.00")
    k_exact = n * pct / 100
    feas = [k for k in range(n + 1) if abs(F(100 * k, n) - pct) <= F(5, 1000)]
    print(f"(A) GRIM count test: 3.00% of 150 = {k_exact} questions (integer : "
          f"{k_exact.denominator == 1})")
    print(f"    k with |100k/150 - 3.00| <= 0.005 : {feas}")
    for k in (4, 5):
        print(f"      nearest feasible: {k}/150 = {F(100 * k, n)} = "
              f"{float(F(100 * k, n)):.4f}%")
    print("    -> no integer contaminated count prints 3.00% at 0.01 precision.")

    assert len(TABLE10) == 49
    violations = []
    for name, q, c in TABLE10:
        p = F(c)
        if not [k for k in range(q + 1) if abs(F(100 * k, q) - p) <= F(5, 1000)]:
            violations.append((name, q, c))
    print(f"    baseline over all {len(TABLE10)} rows: {len(TABLE10) - len(violations)}/{len(TABLE10)} admit an exact")
    print(f"    integer contaminated count; violations: "
          f"{[(v[0], v[1], v[2]) for v in violations]}")

    nonc, conc, overall, w = F("58.17"), F("28.89"), F("58.17"), F(3, 100)
    pred = w * conc + (1 - w) * nonc
    print()
    print("(B) partition test (independent of scoring granularity):")
    print(f"    contaminated-only = {float(conc)}%; non-contaminated = {float(nonc)}%")
    print(f"    mixture with the row's own w=3.00%: "
          f"{w}*{conc} + {1 - w}*{nonc} = {pred} = {float(pred):.4f}%")
    print(f"    printed overall = {float(overall)}% (delta "
          f"{float(overall - pred):+.4f} pp from the mixture)")
    print(f"    for any w > 0 with contaminated < non-contaminated, the mixture is")
    print(f"    strictly below {float(nonc)}%; yet the printed overall is a")
    print(f"    digit-for-digit copy of the non-contaminated score.")
    print(f"    both printed columns cannot be true for any positive weight.")

    assert k_exact == F(9, 2) and k_exact.denominator != 1
    assert feas == []
    assert violations == [("USA Biolympiad Semifinal Exam 2020", 150, "3.00")]
    assert pred == F(572916, 10000) and f"{float(pred):.4f}" == "57.2916"
    assert pred < nonc and conc < nonc
    print()
    print("PASS (< 1e-12)  [all assertions exact rational arithmetic]")


if __name__ == "__main__":
    main()
