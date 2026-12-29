#!/usr/bin/env python3
"""Gemma 3 Technical Report (arXiv:2503.19786v1), Table 6 (p.5) vs Table 18
(p.22). Both tables report instruction fine-tuned (IT) Gemma 3 models
zero-shot; Table 21 states one protocol per benchmark (LiveCodeBench:
average over 8 samples, sampling, 0-shot; HiddenMath: accuracy, sampling,
0-shot), so the same (model, benchmark) cell must agree across the two tables.

MATH and GMMLU-Lite agree digit-for-digit for all four models -- the two
tables describe the same run -- but LiveCodeBench and HiddenMath contradict
for every model, e.g. LiveCodeBench 27B: 29.7 (Table 6) vs 39.0 (Table 18),
a 9.3-point gap.

Exact fractions.Fraction arithmetic only.
"""
from fractions import Fraction as F

MODELS = ["1B", "4B", "12B", "27B"]
T6 = {
    "LiveCodeBench": ["1.9", "12.6", "24.6", "29.7"],
    "MATH": ["48.0", "75.6", "83.8", "89.0"],
    "HiddenMath": ["15.8", "43.0", "54.5", "60.3"],
    "GMMLU-Lite": ["34.2", "54.5", "69.5", "75.1"],
}
T18 = {
    "LiveCodeBench": ["5.0", "23.0", "32.0", "39.0"],
    "MATH": ["48.0", "75.6", "83.8", "89.0"],
    "HiddenMath": ["15.0", "42.0", "51.0", "56.0"],
    "GMMLU-Lite": ["34.2", "54.5", "69.5", "75.1"],
}


def main() -> None:
    print("Gemma 3 (arXiv:2503.19786v1): Table 6 (p.5) vs Table 18 (p.22),")
    print("instruction-tuned Gemma 3, zero-shot, one protocol per benchmark (Table 21)")
    print()
    same = diff = 0
    contradictions = []
    for bench in T6:
        print(f"{bench}:   Table 6 {T6[bench]}   Table 18 {T18[bench]}")
        for m, a, b in zip(MODELS, T6[bench], T18[bench]):
            d = F(b) - F(a)
            ok = d == 0
            same += ok
            diff += not ok
            print(f"  Gemma 3 {m:<4s} T6={a:>5s}  T18={b:>5s}  "
                  f"delta={float(d):+6.2f} {'same' if ok else 'CONTRADICTION'}")
            if not ok:
                contradictions.append((bench, m, a, b, d))
    print()
    print(f"shared Gemma 3 cells: {same} identical, {diff} contradictory")
    print("MATH and GMMLU-Lite agree digit-for-digit in both tables, so the two")
    print("tables describe the same run; LiveCodeBench and HiddenMath disagree")
    print("for every model.")
    worst = max(contradictions, key=lambda c: abs(c[4]))
    bench, m, a, b, d = worst
    print(f"largest gap: {bench} {m}: {a} (T6) vs {b} (T18) = {float(d):+.1f} points")

    assert same == 8 and diff == 8
    assert [c[0] for c in contradictions] == \
        ["LiveCodeBench"] * 4 + ["HiddenMath"] * 4
    for bench in ("MATH", "GMMLU-Lite"):
        assert T6[bench] == T18[bench]
    lcb27 = [c for c in contradictions if c[0] == "LiveCodeBench" and c[1] == "27B"][0]
    assert lcb27[2] == "29.7" and lcb27[3] == "39.0" and lcb27[4] == F("9.3")
    print()
    print("PASS (< 1e-12)  [all assertions exact rational arithmetic]")


if __name__ == "__main__":
    main()
