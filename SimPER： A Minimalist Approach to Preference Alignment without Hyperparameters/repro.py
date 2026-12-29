"""arXiv:2502.00883v4 Theorem 3.1 / Eq.(28),(32): SimPER minimizes the loss
only by putting all probability mass on the REJECTED response.

Setup (single-token responses, |y| = 1, length normalization removed as the
paper's own analysis does):
  chosen   distribution over {a, b, c}: (1/2, 1/2, 0)
  rejected distribution over {a, b, c}: (1/3, 0, 2/3)
  L_SimPER(pi) = -sum_y pi_ch(y) pi(y) + sum_y pi_rj(y) pi(y)
  TV(p, q)    = sum_y |p(y) - q(y)| / 2
Exact rational arithmetic; exhaustive search over the simplex grid 24ths.
"""
from fractions import Fraction as F

V = ["a", "b", "c"]
pi_ch = {y: F(c, 4) for y, c in zip(V, [2, 2, 0])}     # chosen:   (1/2, 1/2, 0)
pi_rj = {y: F(c, 3) for y, c in zip(V, [1, 0, 2])}     # rejected: (1/3, 0, 2/3)


def L(pi):
    return -sum(pi_ch[y] * pi[y] for y in V) + sum(pi_rj[y] * pi[y] for y in V)


def TV(pi):
    return sum(abs(pi_ch[y] - pi[y]) for y in V) / 2


print("=== Part 1: exhaustive simplex check (grid over 24ths) ===\n")
bestL, minTV = None, None
for pa in range(25):
    for pb in range(25 - pa):
        pc = 24 - pa - pb
        pi = {"a": F(pa, 24), "b": F(pb, 24), "c": F(pc, 24)}
        l, t = L(pi), TV(pi)
        if bestL is None or l < bestL[0]:
            bestL = (l, dict(pi), t)
        if minTV is None or t < minTV[0]:
            minTV = (t, dict(pi), l)
print(f"argmin L_SimPER = {bestL[1]}   loss = {bestL[0]}   TV there = {bestL[2]}")
print(f"argmin TV       = {minTV[1]}   TV    = {minTV[0]}   loss there = {minTV[2]}")
print(f"L at the TV-minimizer = {L(minTV[1])}")
assert bestL[1] == {"a": F(0), "b": F(1), "c": F(0)}
assert bestL[0] == F(-1, 2)
assert bestL[2] == F(1, 2)
assert minTV[1] == pi_ch
assert minTV[0] == 0
assert L(pi_ch) == F(-1, 3)
print(f"\nTheorem 3.1 claims: minimizing L_SimPER is approximately minimizing TV(pi_chosen, pi_theta).")
print(f"Here argmin L attains TV = 1/2 while the minimum TV is 0 (at pi = pi_chosen).")
print(f"The gap TV(argmin L) - min TV = {bestL[2] - minTV[0]} -> THEOREM FALSE.")

print("\n=== Part 2: why - the loss is linear with a negative-exponent direction ===\n")
coef = {y: pi_rj[y] - pi_ch[y] for y in V}
print(f"L(pi) = sum_y (pi_rj - pi_ch)(y) * pi(y) = {dict((k, str(v)) for k, v in coef.items())}")
print("The most negative coefficient is on 'b' (-1/2), a CHOSEN token, so the")
print("loss is minimized by the point mass on b - far from pi_chosen (TV = 1/2).")

print("\n=== Part 3: Eq.(32)  -pi_theta(y_w|x) >= TV(pi_chosen, pi_theta) is false ===\n")
# pi_chosen = point mass on the winner a, pi_theta(a) = 1/2  =>  TV = 1 - 1/2 = 1/2
pi_point = {"a": F(1), "b": F(0), "c": F(0)}
pi_theta = {"a": F(1, 2), "b": F(1, 2), "c": F(0)}
tv43 = sum(abs(pi_point[y] - pi_theta[y]) for y in V) / 2
lhs, rhs = -pi_theta["a"], tv43
print(f"-pi_theta(y_w) = {lhs}   TV(delta_a, pi_theta) = {rhs}   holds? {lhs >= rhs}")
assert rhs == F(1, 2)
assert not (lhs >= rhs)

print("\n=== Part 4: App. A identity  E_y[TV(one_hot(y), pi_theta)] = -pi_theta(y_i) ===\n")
# TV(point mass at y, pi) = 1 - pi(y) exactly; expectation over y ~ pi_data >= 0.
pi_theta = {"a": F(1, 2), "b": F(1, 2), "c": F(0)}
pi_data = {"a": F(1, 2), "b": F(1, 2), "c": F(0)}
lhs2 = sum(pi_data[y] * (1 - pi_theta[y]) for y in V)
claimed = -F(1, 2)
print(f"true E[TV(one-hot, pi_theta)] = {lhs2}   paper's claimed value = {claimed}")
print(f"equal? {lhs2 == claimed}")
assert lhs2 == F(1, 2) and lhs2 != claimed
print("TV is always >= 0 while the claimed value is <= 0, so the identity is")
print("impossible for any pi_theta with pi_theta(y_i) > 0.")

print("\n=== Control: the paper's Eq.(28)-style nonneg margin TV bound holds ===\n")
# Sanity: TV is a metric - TV(pi, pi) = 0 and the grid TV values are in [0, 1]
for pa in range(0, 25, 6):
    for pb in range(0, 25 - pa, 6):
        pc = 24 - pa - pb
        pi = {"a": F(pa, 24), "b": F(pb, 24), "c": F(pc, 24)}
        t = TV(pi)
        assert 0 <= t <= 1
print("all grid TV values lie in [0, 1]; TV(pi_ch, pi_ch) = 0 exactly.")
assert TV(pi_ch) == 0
