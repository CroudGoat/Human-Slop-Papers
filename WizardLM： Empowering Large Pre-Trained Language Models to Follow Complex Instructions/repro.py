#!/usr/bin/env python3
"""
FINDING 2 verification: WizardLM (arXiv 2304.12244, latest v3) GSM8k column
vs GRIM test.

Protocol stated in the paper (Sections/Experiments.tex):
    "For inference, we use greedy search for WizardLM and baseline models,
     and set the maximum generation length to 2048."

Under greedy decoding, a GSM8K evaluation on the standard test set is a single
deterministic pass: accuracy must equal k/1319 for an integer k of correct
answers (GSM8K test = 1319 problems; primary source: HF openai/gsm8k).

GRIM test: a reported 2-decimal percentage p is attainable iff some integer
k in [0, 1319] satisfies |100*k/1319 - p| <= 0.005 (closed interval).
All arithmetic is exact (fractions.Fraction).
"""
from fractions import Fraction as F

N_GSM8K = 1319  # HF openai/gsm8k main/test num_rows (primary source)

# all two-decimal GSM8K accuracies reported in WizardLM Tables 2 & checkpoint table
vals = [
    ("WizardLM-13b V1.0 (main T2)",            "37.15"),
    ("WizardLM-13b (apx, epoch 2.50)",         "35.81"),
    ("WizardLM-13b (apx, epoch 2.75)",         "35.66"),
    ("WizardLM-13b SG (epoch 2.50)",           "31.83"),
    ("WizardLM-13b SG (epoch 2.75)",           "33.04"),
    ("WizardLM-13b SG (epoch 3.0)",            "31.46"),
    ("WizardLM-65b (epoch 2.50)",              "66.01"),
    ("WizardLM-65b (epoch 2.75)",              "67.46"),
    ("WizardLM-65b (epoch 3.0)",               "66.39"),
    ("WizardLM-70b (epoch 2.50)",              "68.70"),
    ("WizardLM-70b (epoch 3.0)",               "70.61"),
    ("WizardLM-70b [other table]",             "89.32"),
    ("Alpaca-13b",                             "8.35"),
    ("Vicuna-13b",                             "24.34"),
    ("Baize-13b",                              "8.95"),
    ("CAMEL-13b",                              "7.13"),
    ("Tulu-13b",                               "36.50"),
    ("LlaMA-13b (SNI)",                        "5.79"),
    ("LlaMA-13b (SNI) [2nd]",                  "13.67"),
    ("LlaMA-13b (SNI) [3rd]",                  "32.05"),
    ("ChatGPT-3.5 [2nd table]",                "80.70"),
    ("WizardLM-70b SG (2.50)",                 "59.49"),
    ("WizardLM-70b SG (2.75)",                 "87.50"),
    ("WizardLM-70b [other]",                   "70.43"),
    ("WizardLM-13b 250K [other]",              "78.10"),
    ("WizardLM-13b L2-70B-Chat Evol [other]",  "86.32"),
    ("WizardLM-13b L2-70B-Chat Evol [2nd]",   "86.49"),
    ("WizardLM-13b SG [2nd table]",            "87.73"),
    ("WizardLM-70b SG (3.0) [2nd]",            "89.68"),
    ("WizardLM-70b [2nd]",                     "89.09"),
]

def attainable(p_str, N):
    d = len(p_str.split(".")[1])
    p = F(p_str)
    tol = F(1, 2 * 10**d)
    lo = (p - tol) * N / 100
    hi = (p + tol) * N / 100
    k_lo = -(-lo.numerator // lo.denominator)
    k_hi = hi.numerator // hi.denominator
    for k in range(max(0, k_lo), min(N, k_hi) + 1):
        return k
    return None

n_bad = 0
print(f"GRIM test vs GSM8K test set N={N_GSM8K} (paper states greedy decoding):")
for lab, p in vals:
    k = attainable(p, N_GSM8K)
    if k is None:
        n_bad += 1
        pv = F(p)
        below = max((k for k in range(N_GSM8K + 1)
                     if F(100 * k, N_GSM8K) < pv - F(1, 200)), default=0)
        above = below + 1
        print(f"  UNATTAINABLE {p:>6}  ({lab})  straddle: {below}/1319="
              f"{float(F(100*below,N_GSM8K)):.4f}% and {above}/1319="
              f"{float(F(100*above,N_GSM8K)):.4f}%")
    else:
        print(f"  ok           {p:>6}  ({lab})  = {k}/1319 = "
              f"{float(F(100*k,N_GSM8K)):.4f}%")
print(f"\nUNATTAINABLE: {n_bad}/{len(vals)} reported two-decimal GSM8K values")

# Search: single-eval denominators making ALL values attainable
good = [N for N in range(50, 20001) if all(attainable(p, N) is not None for _, p in vals)]
print(f"\nSingle-eval denominators N in [50,20000] making ALL {len(vals)} values "
      f"attainable: {len(good)} candidates; the 12 smallest are {good[:12]}")
mult = [N for N in good if N % 1319 == 0]
print(f"  of these, multiples of the true test size 1319: {mult if mult else 'NONE'}")

# Multi-pass averaging on the true test set (N*n samples averaged)
ok_ns = [n for n in range(1, 51)
         if all(attainable(p, N_GSM8K * n) is not None for _, p in vals)]
print(f"Averaging n sampling passes on the 1319-question set explains all values "
      f"only for n in {ok_ns} (greedy decoding is deterministic, so any n>1 "
      "contradicts the paper's stated protocol).")
assert n_bad == 24 and len(vals) == 30
assert good[0] == 7822 and mult[0] == 10552 and ok_ns[0] == 8
