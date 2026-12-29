"""Dr. GRPO (arXiv:2503.20783v2, Appendix A Eq.(6)) unbiasedness counterexample.

Eq.(6) sets the baseline to the group mean B = mean({R_1,...,R_G}), which
includes R_i itself, and presents (1/G) sum_i grad log pi(o_i) * Atilde_i
(with Atilde_i = R_i - mean, std xcancelled) as an unbiased estimator of the
policy gradient grad J.  Single-token model: vocab {a, b}, pi(a) = p,
R(a) = 1, R(b) = 0, so grad log pi(a) = 1/p, grad log pi(b) = -1/(1-p) and
the true gradient is dE[R]/dp = 1 for every G.  Exact rational enumeration
over all 2^G outcomes shows E[Eq.(6) estimator] = (1 - 1/G) * grad J.
"""
from fractions import Fraction as F
import itertools


def expected_estimator(G, p, rloo=False):
    probs = {0: 1 - p, 1: p}          # 0 -> b (reward 0), 1 -> a (reward 1)
    scores = {0: -1 / (1 - p), 1: 1 / p}
    rewards = {0: F(0), 1: F(1)}
    total = F(0)
    for combo in itertools.product((0, 1), repeat=G):
        pr = F(1)
        for c in combo:
            pr *= probs[c]
        R = [rewards[c] for c in combo]
        ghat = F(0)
        for i, c in enumerate(combo):
            if rloo:
                others = [R[j] for j in range(G) if j != i]
                A = R[i] - sum(others) / (G - 1)
            else:
                A = R[i] - sum(R) / G
            ghat += scores[c] * A
        total += pr * ghat / G
    return total


def true_grad(p):
    # d E[R]/dp = d p / dp = 1, independently of p
    return p * F(1) * (1 / p) + (1 - p) * F(0) * (-1 / (1 - p))


print("Dr.GRPO Eq.(6) (arXiv:2503.20783v2 App. A): baseline = group mean incl. R_i")
print("model: single-token responses, vocab {a,b}, pi(a)=p, R(a)=1, R(b)=0")
print("true gradient: dE[R]/dp = 1 for every G; exact Fraction enumeration\n")
print("G   E[Eq.(6) estimator]   (G-1)/G   true grad J   E[RLOO estimator]")
for G in (2, 3, 4, 8):
    p = F(1, 3)
    est = expected_estimator(G, p)
    rloo = expected_estimator(G, p, rloo=True)
    tg = true_grad(p)
    assert est == F(G - 1, G) * tg, (G, est)
    assert rloo == tg, (G, rloo)
    print(f"{G:>2}   {est!s:>4} = {float(est):.6f}      {G-1}/{G}           {tg}             {rloo}")

est2 = expected_estimator(2, F(2, 5))
assert est2 == F(1, 2)
print(f"\nG=2, p=2/5: E[Eq.(6) estimator] = {est2} (bias factor independent of p)")
print("\nreason: A_i = R_i - mean({R_1..R_G}) contains R_i in its own baseline, so")
print("E[est] = (1/G) sum_i (E[score_i R_i] - (1/G) sum_j E[score_i] E[R_j]) with")
print("E[score_i R_i] = 1 and E[score_i] = 0 gives (1/G)*G*(1 - 1/G) = (G-1)/G.")
print("RLOO uses mean of the other G-1 rewards (independent of R_i): E = 1 exactly.")
print("\n=> Eq.(6) as displayed holds only up to the factor (1 - 1/G), not exactly.")
