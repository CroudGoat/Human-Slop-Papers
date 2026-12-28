from fractions import Fraction as F
from math import exp


def squared_rms_output(x, eps):
    return x*x / (x*x + eps)


x, eps = F(1, 1000), F(1, 1000000)
assert squared_rms_output(x, 0) == squared_rms_output(2*x, 0) == 1
assert squared_rms_output(x, eps) == F(1, 2)
assert squared_rms_output(2*x, eps) == F(4, 5)
print("RMSNorm", squared_rms_output(x, eps), squared_rms_output(2*x, eps))


def attention(signs, pool):
    keys = [sum(signs)/2]*2 if pool else signs
    return sum(1/(1+exp(-q*k)) for q, k in zip(signs, keys))/2


a, b = (1, 1), (1, -1)
assert attention(a, False) == attention(b, False) == attention(a, True)
assert attention(a, True) > attention(b, True) == 0.5
print("GQA", attention(a, True), attention(b, True))


def first_update(row, grad=(1, 0)):
    projection = sum(x*y for x, y in zip(row, grad))
    return tuple(-projection*x for x in row)


assert first_update((1, 0)) == (-1, 0)
assert first_update((0, 1)) == (0, 0)
print("LoRA", first_update((1, 0)), first_update((0, 1)))


def lag(*rows):
    return max(range(len(rows[0])), key=lambda i: sum(r[i] for r in rows))


u, v = (2, 1, 0), (0, 4, 0)
assert lag(u) == 0 and lag(u, v) == 1
print("Autoformer", lag(u), lag(u, v))
