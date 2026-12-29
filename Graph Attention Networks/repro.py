"""GAT (arXiv:1710.10903v3) computes STATIC attention: Eq. (1)-(2) is strictly
monotone in the key score, so key ranking is identical for ALL query nodes.

GAT Sec. 2.2 Eq. (1)-(2):
    e_ij = LeakyReLU(a^T [W h_i || W h_j]) = LeakyReLU(a1.(W h_i) + a2.(W h_j))
    alpha_ij = softmax_j(e_ij)
with LeakyReLU negative slope 0.2. Writing q_i = a1.(W h_i) and s_j = a2.(W h_j),
e_ij = L(q_i + s_j) where L is strictly increasing, so the argsort of e_ij over j
equals the argsort of s_j over j FOR EVERY query i (Brody et al., "How Attentive
are Graph Attention Networks?", ICLR 2022, arXiv:2105.14491, Theorem 1).

All arithmetic below is exact integer arithmetic: scores are compared through
the order-isomorphic integer representation 5*L(x) = 5x if x >= 0 else x
(since L(x) = x for x >= 0 and x/5 for x < 0 with slope 1/5), so every
LeakyReLU comparison is an exact integer comparison.

Verification (stdlib only, deterministic LCG):
  A. Randomized check over 5000 parameter settings: every query node's key
     ranking equals the global key-score ranking (0 violations).
  B. 2-key dynamic-ranking task (q1 must rank k1 first, q2 must rank k2 first):
     exhaustive search over all 390625 integer parameter settings in the grid
     W in {-2..2}^4, a1, a2 in {-2..2}^2 finds 0 solutions, while a trivial
     dynamic scorer (dot product) solves it.
"""


def leaky5(x: int) -> int:
    # 5 * LeakyReLU(x) with slope 1/5: order-isomorphic integer representation
    return 5 * x if x >= 0 else x


def lcg(seed: int) -> int:
    # deterministic 32-bit LCG (identical across Python versions)
    return (1103515245 * seed + 12345) % (1 << 32)


def main() -> None:
    print("=== Part A: static-ranking property over 5000 random settings (exact ints) ===")
    n, din, dout = 6, 3, 2
    seed = 1
    violations = 0
    for _ in range(5000):
        W = []
        for _ in range(dout):
            row = []
            for _ in range(din):
                seed = lcg(seed)
                row.append(seed % 7 - 3)
            W.append(row)
        a1, a2 = [], []
        for _ in range(dout):
            seed = lcg(seed)
            a1.append(seed % 7 - 3)
        for _ in range(dout):
            seed = lcg(seed)
            a2.append(seed % 7 - 3)
        H = []
        for _ in range(n):
            vec = []
            for _ in range(din):
                seed = lcg(seed)
                vec.append(seed % 7 - 3)
            H.append(vec)
        # key scores s_j = a2.(W h_j); query offsets q_i = a1.(W h_i)
        WH = [[sum(W[r][c] * H[j][c] for c in range(din)) for r in range(dout)]
              for j in range(n)]
        s = [sum(a2[r] * WH[j][r] for r in range(dout)) for j in range(n)]
        global_rank = sorted(range(n), key=lambda j: (-s[j], j))
        for i in range(n):
            q = sum(a1[r] * WH[i][r] for r in range(dout))
            rank_i = sorted(range(n), key=lambda j: (-leaky5(q + s[j]), j))
            if rank_i != global_rank:
                violations += 1
                break
    print(f"trials=5000, nodes={n}: ranking violations of static property = {violations}")
    assert violations == 0
    print("=> for every setting, ALL query nodes induce the SAME key ranking")
    print("   (GAT Eq. (1) computes static attention; arXiv:2105.14491 Theorem 1)")

    print()
    print("=== Part B: 2-key dynamic task, exhaustive integer grid ===")
    # keys k1=[1,0], k2=[0,1]; queries q1=k1 must rank k1 first, q2=k2 must rank k2 first
    # W.k1 = (w00, w10) is the first column of W; W.k2 = (w01, w11) the second.
    found = 0
    total = 0
    for w00 in range(-2, 3):
        for w10 in range(-2, 3):
            k1x, k1y = w00, w10  # W.k1
            for w01 in range(-2, 3):
                for w11 in range(-2, 3):
                    k2x, k2y = w01, w11  # W.k2
                    for a10 in range(-2, 3):
                        for a11 in range(-2, 3):
                            q1 = a10 * k1x + a11 * k1y  # a1.(W q1), q1 = k1
                            q2 = a10 * k2x + a11 * k2y  # a1.(W q2), q2 = k2
                            for a20 in range(-2, 3):
                                for a21 in range(-2, 3):
                                    s1 = a20 * k1x + a21 * k1y  # a2.(W k1)
                                    s2 = a20 * k2x + a21 * k2y  # a2.(W k2)
                                    total += 1
                                    if (leaky5(q1 + s1) > leaky5(q1 + s2)
                                            and leaky5(q2 + s2) > leaky5(q2 + s1)):
                                        found += 1
    print(f"exhaustive grid: W in {{-2..2}}^4, a1, a2 in {{-2..2}}^2 "
          f"-> {total} settings, solutions = {found}")
    assert found == 0 and total == 390625
    print("=> NO parameter setting ranks k1 first for q1 AND k2 first for q2")

    # concrete failure instance (s1 > s2): both queries rank k1 first
    W = [[1, 0], [0, 1]]
    a1v, a2v = (1, 0), (1, 0)
    k1 = (1, 0)
    k2 = (0, 1)

    def matvec2(M, v):
        return (M[0][0] * v[0] + M[0][1] * v[1], M[1][0] * v[0] + M[1][1] * v[1])

    def dot2(u, v):
        return u[0] * v[0] + u[1] * v[1]

    def score(hi, hj):
        return leaky5(dot2(a1v, matvec2(W, hi)) + dot2(a2v, matvec2(W, hj)))

    e11, e12 = score(k1, k1), score(k1, k2)
    e21, e22 = score(k2, k1), score(k2, k2)
    print("concrete instance W=I, a1=a2=(1,0): s1 = 1 > s2 = 0")
    print(f"  e(q1,k1)={e11} > e(q1,k2)={e12}  and  e(q2,k1)={e21} > e(q2,k2)={e22}")
    print("  -> q2 also ranks k1 first (task needs k2): static ranking fails the task")
    assert e11 > e12 and e21 > e22

    print()
    print("=== Part C: trivial dynamic scorer solves the task ===")
    d11, d12 = dot2(k1, k1), dot2(k1, k2)
    d21, d22 = dot2(k2, k1), dot2(k2, k2)
    print(f"dot-product scorer e'(q,k)=q.k: e'(q1,k1)={d11} > e'(q1,k2)={d12} "
          f"and e'(q2,k2)={d22} > e'(q2,k1)={d21}")
    assert d11 > d12 and d22 > d21
    print()
    print("ALL ASSERTIONS PASSED: GAT's Eq. (1) provably computes static attention;")
    print("the per-node adaptive importances claimed in Sec. 2.2 cannot be expressed.")


if __name__ == "__main__":
    main()
