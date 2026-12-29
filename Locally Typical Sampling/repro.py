"""arXiv:2202.00666v6 Sec.3: the complement of the typical set is misstated.

The paper writes the probability of a sequence NOT being in the typical set
T_eps as tending to 1 - eps. The correct statement of the typicality
theorem (their own Proposition 3.4) is P(y in T_eps) >= 1 - eps, i.e. the
complement probability is at most eps and tends to 0.

Model: i.i.d. biased coin, p(H)=3/5, p(T)=2/5 (the paper's own running
example), T flips, typical set membership |H(y)/T * log(3/5) +
(1 - H(y)/T) * log(2/5) + Entropy| < eps. Exact rational binomial sums.
"""
from fractions import Fraction as F
from math import comb, log

P1, P0 = F(3, 5), F(2, 5)
ENTROPY = -(0.6 * log(0.6) + 0.4 * log(0.4))

print("=== i.i.d. biased coin p(H)=3/5 p(T)=2/5; entropy = %.6f nats ===\n" % ENTROPY)
print("Paper (Sec. 3) states: P(y NOT in T_eps) -> 1 - eps.")
print("Typicality actually gives: P(y NOT in T_eps) <= eps, and it -> 0.\n")

results = {}
for eps in (0.01, 0.1):
    print("--- eps = %.2f : the paper's (mis)statement is 1 - eps = %.2f ---" % (eps, 1 - eps))
    print("  %6s %18s %20s" % ("T", "P(in T_eps)", "P(NOT in T_eps)"))
    for T in (10, 50, 100, 200, 500, 1000, 2000):
        inside = F(0)
        for n in range(T + 1):
            th = n / T
            d = abs(th * log(0.6) + (1 - th) * log(0.4) + ENTROPY)
            if d < eps:
                inside += F(comb(T, n)) * P1 ** n * P0 ** (T - n)
        outside = 1 - inside
        results[(eps, T)] = (inside, outside)
        # data integrity: complement law holds exactly in rational arithmetic
        assert inside + outside == 1
        print("  %6d %18.10f %20.10f" % (T, float(inside), float(outside)))
    print("  => P(NOT in T_eps) decreases toward 0, not toward 1 - eps = %.2f.\n" % (1 - eps))

# The corrected claim: the complement probability decreases with T (toward 0,
# bounded by eps), and for eps=0.1 it is already far below eps at T=50.
for eps in (0.01, 0.1):
    outs = [results[(eps, T)][1] for T in (10, 50, 100, 200, 500, 1000, 2000)]
    assert all(o2 < o1 for o1, o2 in zip(outs, outs[1:])), outs
    print("eps = %.2f: P(NOT in T_eps) strictly decreases: %.6f -> %.6f"
          % (eps, float(outs[0]), float(outs[-1])))
    if eps == 0.1:
        assert results[(0.1, 50)][1] < F(1, 10)
        assert results[(0.1, 200)][1] < F(1, 10 ** 9)
print("\nP(NOT in T) is a probability of an event, so it lies in [0,1] and equals")
print("1 - P(in T) exactly; it cannot converge to 1 - eps while P(in T) -> 1.")
print("At eps=0.1, T=50: paper's claim would give 0.9; the true value is %.10f."
      % float(results[(0.1, 50)][1]))
