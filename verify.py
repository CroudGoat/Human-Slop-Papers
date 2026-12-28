from fractions import Fraction as F


def counts(scores, bias=0):
    return tuple(sum((p + bias > 1 - p) == i for p in scores) for i in (True, False))


def switch(scores):
    a, b = counts(scores)
    p = sum(scores) / len(scores)
    return 2 * (a * p + b * (1 - p)) / len(scores)


even = [F(51, 100), F(49, 100)] * 2
skew = [F(51, 100)] * 3 + [F(1, 100)]
assert switch(even) == 1 and switch(skew) == F(177, 200)
print("Switch", counts(skew), switch(skew))

scores = [F(51, 100), F(49, 100)]
assert counts(scores) == (1, 1)
assert counts(scores, F(3, 100)) == (2, 0)
print("V3", counts(scores), counts(scores, F(3, 100)), switch(scores))

bias = F(0)
trace = []
for _ in range(2):
    a, b = counts([F(51, 100)] * 2, 2 * bias)
    trace.append((a, b))
    bias += F(2, 100) * ((b > a) - (a > b))
assert bias == 0 and trace == [(2, 0), (0, 2)]
print("Loss-Free", trace, bias)

keys = "ab"
flat = [c for c in keys for _ in range(2)]
paired = list(keys * 2)
assert flat != paired
print("Diff", flat, paired)

positive, negative = F(55, 100) * F(9, 10), F(35, 100) * F(9, 10)
assert positive > negative and positive / 1000 < negative * F(9, 10)
print("ORPO", positive, negative, positive / 1000, negative * F(9, 10))

long, short = [-1] * 4, [2]
joint = F(sum(long + short), len(long + short))
split = (F(sum(long), len(long)) + F(sum(short), len(short))) / 2
assert joint < 0 < split
print("GRPO", joint, split)
