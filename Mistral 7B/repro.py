#!/usr/bin/env python3
r"""
FINDING 4 verification: Mistral 7B (arXiv 2310.06825, latest v1) Table 2
(tab:results) caption vs its own table cells.

Caption (raw LaTeX from the source): "\mistral outperforms \llama 2 13B on
all metrics, and approaches the code performance of Code-Llama 7B..."

The table's Natural Questions (NQ) column shows Llama 2 13B at 29.0% (bolded
by the authors as the column best) and Mistral 7B at 28.8%, i.e. Mistral does
not outperform Llama 2 13B on that metric. All other columns are checked too.
"""
from fractions import Fraction as F

# columns: benchmark -> (Mistral 7B, Llama 2 13B); from tab:results (latest v1)
tab = {
    "MMLU":      ("60.1", "55.6"),
    "HellaSwag": ("81.3", "80.7"),
    "WinoG":     ("75.3", "72.9"),
    "PIQA":      ("83.0", "80.8"),
    "Arc-e":     ("80.0", "75.2"),
    "Arc-c":     ("55.5", "48.8"),
    "NQ":        ("28.8", "29.0"),
    "TriviaQA":  ("69.9", "69.6"),
    "HumanEval": ("30.5", "18.9"),
    "MBPP":      ("47.5", "35.4"),
    "MATH":      ("13.1", "6.0"),
    "GSM8K":     ("52.2", "34.3"),
}
print("Caption claim: 'Mistral outperforms Llama 2 13B on all metrics'")
print(f"{'benchmark':10} {'Mistral':>8} {'Llama2-13B':>10}  Mistral better?")
viol = []
for b, (m, l) in tab.items():
    better = F(m) > F(l)
    if not better:
        viol.append(b)
    print(f"{b:10} {str(F(m)):>8} {str(F(l)):>10}  {'yes' if better else 'NO'}")
print(f"\nMetrics where Mistral does NOT outperform Llama 2 13B: {viol}")
print("The table's own bolding marks Llama 2 13B's 29.0% as the NQ column best,")
print("so the authors' own formatting already contradicts the caption's 'all metrics'.")
assert len(tab) == 12 and viol == ["NQ"]
