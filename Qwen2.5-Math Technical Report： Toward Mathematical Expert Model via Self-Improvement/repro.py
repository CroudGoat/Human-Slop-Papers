"""Qwen2.5-Math Technical Report (arXiv:2409.12122v1), Table instruct_en_main_results:
the Qwen2.5-Math-7B-Instruct CoT row prints Avg. = 62.9, but the exact mean of its
seven benchmark cells is 443/7 = 63.285714... (deviation +27/70 = +0.3857, 3.9x the
maximum attributable to 1-decimal rounding of the cells and the average).

The EN table (content/experiments.tex) rows below are transcribed from the paper.
Row shape: (label, [GSM8K, MATH, MinervaMath, GaoKao2023En, OlympiadBench,
CollegeMath, MMLUSTEM], printed Avg.).

Checks:
  A. Of the 41 rows, 40 match their exact 7-column mean within 1/10 (the rounding
     bound: each cell printed at 1 dp contributes <= 1/20 to the mean, plus 1/20
     for rounding the average itself); 39 of those 40 match within 1/20.
  B. Only the Qwen2.5-Math-7B-Instruct CoT row violates the bound: 443/7 vs 62.9.
  C. Secondary: the abstract (main.tex line 99) prints TIR MATH = 85.3 while the
     table's TIR MATH cell for the same model is 85.2 (CoT 83.6 matches).

All arithmetic is exact (fractions.Fraction); no floats.
"""
from fractions import Fraction as F

ROWS = [
    ("CoT GPT-4o", ["92.9", "81.1", "36.8", "67.5", "43.3", "48.5", "64.2"], "62.0"),
    ("CoT DeepSeekMath-7B-RL", ["88.2", "52.4", "20.6", "43.6", "19.0", "37.5", "64.8"], "46.6"),
    ("CoT DSCoderV2Lite", ["87.6", "61.0", "29.4", "56.1", "26.4", "39.8", "68.6"], "52.7"),
    ("CoT Internlm2-7B", ["84.0", "54.4", "17.3", "50.1", "18.8", "36.2", "55.2"], "45.1"),
    ("CoT Internlm2-20B", ["87.9", "56.5", "20.2", "51.9", "23.1", "37.5", "63.5"], "48.7"),
    ("CoT Internlm2-mixtral", ["92.1", "59.4", "26.8", "49.6", "25.0", "37.5", "71.9"], "51.8"),
    ("CoT Mathstral-7B", ["84.9", "56.6", "16.2", "46.0", "21.5", "33.7", "64.0"], "46.1"),
    ("CoT NuminaMath-7B", ["75.4", "55.2", "19.1", "47.5", "19.9", "36.9", "60.8"], "45.0"),
    ("CoT NuminaMath-72B", ["90.8", "66.7", "25.0", "58.4", "32.6", "39.7", "64.5"], "54.0"),
    ("CoT Llama31-8B", ["76.6", "47.2", "21.7", "38.4", "15.4", "33.8", "60.5"], "41.9"),
    ("CoT Llama31-70B", ["94.1", "65.7", "34.2", "54.0", "27.7", "42.5", "80.4"], "56.9"),
    ("CoT Qwen2-1.5B", ["64.1", "25.1", "5.5", "19.7", "4.1", "10.4", "46.2"], "25.0"),
    ("CoT Qwen2-7B", ["85.7", "52.9", "19.5", "36.4", "21.3", "24.5", "68.2"], "44.1"),
    ("CoT Qwen2-72B", ["93.2", "69.0", "31.6", "58.7", "33.2", "43.2", "84.4"], "59.0"),
    ("CoT Qwen2Math-1.5B", ["84.2", "69.4", "29.4", "59.7", "31.3", "44.2", "54.9"], "53.3"),
    ("CoT Qwen2Math-1.5B maj8", ["88.6", "75.3", "32.0", "63.9", "37.6", "46.6", "59.5"], "57.6"),
    ("CoT Qwen2Math-1.5B rm8", ["92.7", "79.9", "36.4", "68.8", "43.4", "46.8", "74.5"], "63.2"),
    ("CoT Qwen2Math-7B", ["89.9", "75.1", "34.6", "62.1", "38.2", "45.9", "63.8"], "58.5"),
    ("CoT Qwen2Math-7B maj8", ["93.1", "80.2", "37.1", "68.1", "43.7", "47.8", "73.2"], "63.3"),
    ("CoT Qwen2Math-7B rm8", ["95.1", "83.3", "39.7", "71.9", "47.6", "47.9", "78.2"], "66.2"),
    ("CoT Qwen2Math-72B", ["96.7", "84.0", "40.1", "68.3", "43.0", "47.9", "79.9"], "65.7"),
    ("CoT Qwen2Math-72B maj8", ["97.0", "86.8", "45.2", "71.4", "48.9", "48.7", "83.1"], "68.7"),
    ("CoT Qwen2Math-72B rm8", ["96.7", "86.7", "47.1", "72.5", "52.4", "48.2", "82.2"], "69.4"),
    ("CoT Qwen25Math-1.5B", ["84.8", "75.8", "29.4", "65.5", "38.1", "47.7", "57.5"], "56.9"),
    ("CoT Qwen25Math-1.5B maj8", ["89.5", "80.3", "32.0", "68.8", "43.9", "48.9", "60.7"], "60.6"),
    ("CoT Qwen25Math-1.5B rm8", ["94.1", "83.9", "37.5", "73.0", "47.3", "50.2", "65.2"], "64.5"),
    ("CoT Qwen25Math-7B", ["95.2", "83.6", "37.1", "66.8", "41.6", "46.8", "71.9"], "62.9"),
    ("CoT Qwen25Math-7B maj8", ["96.7", "87.1", "41.2", "72.5", "44.4", "47.8", "73.8"], "66.2"),
    ("CoT Qwen25Math-7B rm8", ["97.9", "88.5", "42.6", "75.1", "49.9", "49.6", "78.7"], "68.9"),
    ("CoT Qwen25Math-72B", ["95.9", "85.9", "44.1", "71.9", "49.0", "49.5", "80.8"], "68.2"),
    ("CoT Qwen25Math-72B maj8", ["96.0", "88.6", "47.8", "73.8", "50.1", "50.2", "84.9"], "70.2"),
    ("CoT Qwen25Math-72B rm8", ["96.4", "89.8", "47.4", "76.9", "54.5", "50.6", "80.1"], "70.8"),
    ("TIR Qwen25Math-1.5B", ["83.7", "79.9", "33.5", "67.8", "49.2", "54.8", "56.9"], "60.8"),
    ("TIR Qwen25Math-1.5B maj8", ["90.0", "85.3", "35.3", "71.9", "54.3", "56.3", "60.4"], "64.8"),
    ("TIR Qwen25Math-1.5B rm8", ["93.3", "88.9", "39.7", "78.7", "59.3", "58.8", "76.6"], "70.8"),
    ("TIR Qwen25Math-7B", ["94.6", "85.2", "39.0", "71.4", "55.6", "56.0", "70.1"], "67.4"),
    ("TIR Qwen25Math-7B maj8", ["96.4", "89.9", "40.8", "76.4", "58.6", "57.2", "71.3"], "70.1"),
    ("TIR Qwen25Math-7B rm8", ["97.6", "91.4", "42.3", "80.8", "63.1", "58.7", "82.2"], "73.7"),
    ("TIR Qwen25Math-72B", ["95.8", "88.1", "48.2", "75.3", "60.6", "57.7", "82.3"], "72.6"),
    ("TIR Qwen25Math-72B maj8", ["96.7", "91.8", "48.2", "83.1", "64.5", "58.3", "85.0"], "75.4"),
    ("TIR Qwen25Math-72B rm8", ["96.4", "92.9", "49.3", "83.4", "65.9", "59.7", "90.0"], "76.8"),
]

BOUND = F(1, 10)  # cells at 1 dp (mean error <= 1/20) + average rounded at 1 dp (1/20)


def main() -> None:
    print("=== Part A: all 41 rows, exact 7-column mean vs printed Avg. ===")
    mismatched = []
    within_half = 0
    for label, vals, printed in ROWS:
        cells = [F(v) for v in vals]
        s = sum(cells)
        mean = s / 7
        dev = mean - F(printed)
        ok = abs(dev) <= BOUND
        if abs(dev) <= F(1, 20):
            within_half += 1
        flag = "OK" if ok else "MISMATCH"
        print(f"  {label:26s} sum={float(s):7.1f} mean={float(mean):8.4f}"
              f" printed={printed:>5s} dev={float(dev):+6.4f} {flag}")
        if not ok:
            mismatched.append((label, mean, printed, dev))
    print(f"rows={len(ROWS)}, within ±0.05: {within_half}, within ±0.10: {len(ROWS) - len(mismatched)}")
    assert len(mismatched) == 1, "exactly one row must violate the rounding bound"

    print()
    print("=== Part B: the violating row (exact arithmetic) ===")
    label, mean, printed, dev = mismatched[0]
    print(f"  {label}: cells sum = 443 (exact), mean = 443/7 = {float(mean):.6f}")
    print(f"  printed Avg. = {printed}, deviation = {dev} = {float(dev):+.6f}")
    print(f"  rounding bound = 1/10 = 0.1 -> deviation is {float(abs(dev) / BOUND):.2f}x the bound")
    assert label == "CoT Qwen25Math-7B"
    assert mean == F(443, 7) and dev == F(27, 70)
    assert abs(dev) > BOUND
    # no 6-of-7 subset mean reproduces the printed value either
    target = F("62.9")
    row7b = next(v for lab, v, _p in ROWS if lab == "CoT Qwen25Math-7B")
    cells = [F(v) for v in row7b]
    subsets = []
    for drop in range(7):
        rest = [c for i, c in enumerate(cells) if i != drop]
        subsets.append(sum(rest) / 6)
    print(f"  6-of-7 subset means: {[f'{float(m):.2f}' for m in sorted(subsets)]}")
    assert all(abs(m - target) > F(1, 20) for m in subsets)

    print()
    print("=== Part C: abstract vs table (secondary) ===")
    # main.tex:99 "Under CoT and TIR settings, it achieves MATH scores of 83.6 and 85.3"
    abstract_cot, abstract_tir = F("83.6"), F("85.3")
    table_cot, table_tir = F("83.6"), F("85.2")
    print(f"  abstract: CoT MATH = {float(abstract_cot):.1f} (table {float(table_cot):.1f}, match:"
          f" {abstract_cot == table_cot})")
    print(f"  abstract: TIR MATH = {float(abstract_tir):.1f} (table {float(table_tir):.1f}, match:"
          f" {abstract_tir == table_tir})")
    assert abstract_cot == table_cot and abstract_tir != table_tir
    print()
    print("ALL ASSERTIONS PASSED: only the 7B-Instruct CoT Avg. violates the")
    print("rounding bound (443/7 = 63.2857 vs printed 62.9); the abstract also")
    print("prints TIR MATH 85.3 vs the table's 85.2.")


if __name__ == "__main__":
    main()
