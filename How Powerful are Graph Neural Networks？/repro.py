"""GIN (arXiv:1810.00826v1) Lemma 4's proof premise is false and its construction
`f(x) = N^{-Z(x)}` is non-injective on finite multisets.

v1 statement (Sec. 3.1, Lemma 4, "sum aggregators are universal"):
    "Assume X is countable. There exists a function f: X -> R^n so that
     h(X) = sum_{x in X} f(x) is unique for each FINITE multiset X subset X.
     Moreover, any multiset function g can be decomposed as g(X) = phi(sum f(x))."

v1 proof (Appendix B, "Proof for Lemma 4"):
    "... there exists a mapping Z: X -> N ... Because the multisets X are
     FINITE, there exists a number N in N so that |X| < N for ALL X.
     Then an example of such f is f(x) = N^{-Z(x)}."

Defect 1 (premise): finiteness of each multiset does NOT give a uniform bound on
    cardinalities: for every candidate N, the finite multiset of N copies of one
    element has |X| = N, violating |X| < N.
Defect 2 (construction): f(x) = N^{-Z(x)} is non-injective on multisets for EVERY
    fixed N: the multiset of N copies of the element with Z=1 sums to N * N^-1 = 1,
    colliding with the singleton of the element with Z=0, which sums to N^0 = 1.

The authors silently weakened the statement in arXiv v2 (ICLR 2019 camera-ready,
Lemma 5 there) to multisets OF BOUNDED SIZE; the bounded-size version is verified
below as the matched control, but the unbounded version claimed in v1 (needed for
unbounded-degree neighborhoods) is never validly proved, and Defect 2 shows the
v1 construction cannot be repaired by any fixed N.

Self-contained stdlib verification below (exact rational arithmetic).
"""
from fractions import Fraction


def f(z: int, N: int) -> Fraction:
    return Fraction(1, N ** z)


def main() -> None:
    print("=== Part A: premise 'finite => exists N with |X| < N for all X' is false ===")
    for N in (2, 10, 100):
        X = ["x"] * N  # a finite multiset of size N
        print(f"  candidate N={N}: finite multiset of size |X|={len(X)} exists"
              f" -> |X| < N is violated")
        assert len(X) >= N
    print("=> no single N bounds the size of ALL finite multisets")

    print()
    print("=== Part B: carry collision in f(x) = N^{-Z(x)} (exact arithmetic) ===")
    # Universe: natural numbers (countable), Z = identity (an injective mapping,
    # the most charitable reading of the proof).
    for N in (2, 3, 10):
        A = [f(1, N)] * N     # N copies of the element with Z=1 (finite, size N)
        B = [f(0, N)]         # 1 copy  of the element with Z=0 (finite, size 1)
        hA, hB = sum(A), sum(B)
        print(f"  N={N}: h(A) = N * N^-1 = {hA} ; h(B) = N^0 = {hB} ;"
              f" h(A) == h(B): {hA == hB}, but A != B")
        assert hA == hB and A != B
    print("=> the proof's construction is non-injective for EVERY fixed N;")
    print("   distinct finite multisets collide as soon as a multiplicity reaches N.")

    print()
    print("=== Part C: v2's weakened claim (bounded size) does hold for this f ===")
    # Under the bound |X| < N (and injective Z), base-N digits are < N, so the
    # finite base-N expansion is unique: exhaustive check on a small universe.
    N = 3
    size_cap = N - 1  # bounded size: |X| <= 2

    def h(counts: dict[int, int]) -> Fraction:
        return sum(Fraction(m, N ** z) for z, m in counts.items())

    def gen(total_left: int, z: int, acc: dict[int, int]):
        if z > 2:
            yield dict(acc)
            return
        for m in range(total_left + 1):
            acc[z] = m
            yield from gen(total_left - m, z + 1, acc)
            del acc[z]

    seen: dict[Fraction, dict[int, int]] = {}
    collisions = 0
    total = 0
    for counts in gen(size_cap, 0, {}):
        total += 1
        key = h(counts)
        if key in seen:
            collisions += 1
        seen[key] = counts
    print(f"  exhaustive check, N={N}, Z in {{0,1,2}}, |X| <= {size_cap}:"
          f" multisets={total}, collisions={collisions}")
    assert collisions == 0 and total == 10
    print("=> the 'bounded size' weakening is what makes the construction work;")
    print("   v1's lemma over ALL finite multisets was never validly proved.")

    print()
    print("=== Part D (secondary): the proof never requires Z to be injective ===")
    # If Z(xa) = Z(xb) for xa != xb (a mere 'mapping Z: X -> N'), then f(xa) = f(xb)
    # and the single-element multisets {xa} and {xb} already collide.
    Nb = 10
    Z = {"xa": 0, "xb": 0}  # permitted by 'a mapping Z: X -> N'
    fa, fb = Fraction(1, Nb ** Z["xa"]), Fraction(1, Nb ** Z["xb"])
    print(f"  Z(xa)=Z(xb)=0 (permitted): h({{xa}})={fa} == h({{xb}})={fb}, xa != xb")
    assert fa == fb and "xa" != "xb"
    print()
    print("ALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
