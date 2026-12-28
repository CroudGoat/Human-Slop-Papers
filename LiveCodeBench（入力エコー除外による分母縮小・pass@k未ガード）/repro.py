"""Minimal repro for LiveCodeBench input-echo drop & pass@k unguarded estimator (28fef95e)."""
import numpy as np

def estimate_pass_at_k(num_samples, num_correct, k):
    # Mirrors lcb_runner/evaluation/pass_k_utils.py:9-10
    def estimator(n, c, k):
        if n - c < k:
            return 1.0
        return 1.0 - np.prod(1.0 - k / np.arange(n - c + 1, n + 1))
    return np.array([estimator(n, c, k) for n, c in zip(num_samples, num_correct)])

def eval_case(stdin, true_stdout, preds):
    # Mirrors lcb_runner/evaluation/compute_code_execution_metrics.py:11-18, 46
    res = []
    for g in preds:
        if stdin in g:
            pass  # dropped instead of scored
        else:
            res.append(g == true_stdout)
    if len(res) == 0:
        res = [False] * len(preds)
    c, n = res.count(True), len(res)
    p1 = estimate_pass_at_k([n], [c], 1)[0]
    return res, c, n, float(p1)

scores = []
print("=== input-echo substring drop ===")
for label, stdin, truth, preds in [
    ("sole correct", "5", "25", ["25"]),
    ("1/2 correct (no collision)", "5", "30", ["30", "999"]),
    ("0/2 correct", "5", "30", ["999", "888"]),
    ("1/2 correct (collision)", "5", "30", ["30", "25"]),
]:
    res, c, n, p1 = eval_case(stdin, truth, preds)
    print(f"{label:28s}: res={str(res):14s} c={c} n={n} pass@1={p1:.3f}")
    scores.append(p1)

print("\n=== unguarded pass@k for k > n ===")
for k in (1, 5, 10, 25):
    print(f"n=10, c=0, k={k:2d} -> pass@k={estimate_pass_at_k([10], [0], k)[0]:.3f}")
print(f"totals=[10,10,3,10], corrects=[0,0,0,0], k=5 -> mean={estimate_pass_at_k([10,10,3,10],[0,0,0,0],5).mean():.3f}")
assert scores == [0.0, 0.5, 0.0, 1.0]
assert estimate_pass_at_k([10], [0], 25)[0] == 1.0 and estimate_pass_at_k([10], [0], 10)[0] == 0.0
assert estimate_pass_at_k([10, 10, 3, 10], [0, 0, 0, 0], 5).mean() == 0.25
