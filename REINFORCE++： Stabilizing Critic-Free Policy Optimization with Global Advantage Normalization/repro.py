"""REINFORCE++ (arXiv:2501.03262v9), Appendix A Step 3 displayed-equation audit.

Setting of the paper's proof: r_i = theta + eps_i, eps_i ~ N(0, sigma^2) iid;
epsbar = mean(eps_j), D = sqrt((1/N) sum_j (eps_j - epsbar)^2), A_i = (eps_i - epsbar)/D.
Step 3 asserts two equations:
  (S3)  E[ (-(1/N) sum_{j!=i} eps_j) * (1/D) | eps_i ] = 0
  (S4)  E[A_i | eps_i] = (1 - 1/N) * eps_i * g(eps_i),  g(eps_i) := E[1/D | eps_i]
Both are false: eps_j and 1/D are computed from the SAME draws, so the product
does not vanish.  For N=2 the exact reduction A_i = sign(eps_i - eps_j) gives the
bounded truth 2*Phi(eps_i/sigma) - 1, while g(eps_i) = E[2/|eps_i - eps_j| | eps_i]
diverges.  A deterministic Monte Carlo (seed 0) shows the N=3 Step-3 term is
-0.4055, not 0.
"""
import math
import random

random.seed(0)
sigma, eps_i = 1.0, 1.0
phi = lambda x: math.exp(-x * x / 2) / math.sqrt(2 * math.pi)
Phi = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))

# Exact reduction for N=2 (in the theorem's scope "any finite N >= 2"):
#   epsbar = (eps_i + eps_j)/2, D = |eps_i - eps_j|/2  =>  A_i = sign(eps_i - eps_j) a.e.
for _ in range(5):
    ej = random.gauss(0, sigma)
    A = (eps_i - (eps_i + ej) / 2) / (abs(eps_i - ej) / 2)
    assert abs(A - (1 if eps_i > ej else -1)) < 1e-12
print("reduction check (N=2): A_i == sign(eps_i - eps_j) exactly on 5 spot draws: OK")

true_EAi = 2 * Phi(eps_i / sigma) - 1
print(f"\ntrue  E[A_i | eps_i={eps_i}] = 2*Phi(1)-1 = {true_EAi:.10f}   (finite, |.| < 1)")
mu = ((2 - 1) ** 2 / 2 ** 2) * sigma**2 + ((2 - 1) / 2**2) * eps_i**2
print(f"paper's Step-2 Taylor value  1/sqrt(mu) = {1 / math.sqrt(mu):.4f}  (finite)")


def trunc_integral(f, delta, lo=-9.0, hi=9.0, n=400000):
    h = (hi - lo) / n
    s = 0.0
    for k in range(n + 1):
        x = lo + k * h
        if abs(x - eps_i) <= delta:
            continue
        s += f(x) * (h if 0 < k < n else h / 2)
    return s


print("\ntruncated g(eps_i) = E[2/|eps_i-eps_j| ; |u|>delta]  (S4 needs this finite):")
for d in (1e-1, 1e-2, 1e-3, 1e-4):
    print(f"  delta={d:<8}: {trunc_integral(lambda x: 2 * phi(x) / abs(x - eps_i), d):>10.3f}")
print("\ntruncated Step-3 term E[-eps_j/|eps_i-eps_j| ; |u|>delta]  (S3 asserts = 0):")
for d in (1e-1, 1e-2, 1e-3, 1e-4):
    print(f"  delta={d:<8}: {trunc_integral(lambda x: -x * phi(x) / abs(x - eps_i), d):>10.3f}")
print("\n=> (S3) is false for N=2: the expectation diverges to -inf (the integrand")
print("   ~ -eps_i/|u| near u = 0 because 1/D is computed from the SAME eps_j).")
print(f"=> (S4) is false for N=2: LHS = {true_EAi:.4f} (finite), RHS = (1/2)*eps_i*g = divergent.")

# --- N=3 Monte Carlo: the Step-3 term is finite but NONZERO (paper asserts 0) ---
N, eps_i, sigma = 3, 1.0, 1.0
M = 1000000
s3 = g_sum = ai_sum = s4rhs = 0.0
for _ in range(M):
    e = [random.gauss(0, sigma) for _ in range(N - 1)]
    allr = e + [eps_i]
    ebar = sum(allr) / N
    D = math.sqrt(sum((x - ebar) ** 2 for x in allr) / N)
    A = (eps_i - ebar) / D
    s3 += (-(1 / N) * sum(e)) * (1 / D)
    g_sum += 1 / D
    ai_sum += A
    s4rhs += (1 - 1 / N) * eps_i * (1 / D)
print(f"\nN=3, eps_i={eps_i}, sigma={sigma}, {M} Monte-Carlo draws (seed 0):")
print(f"  E[ Step-3 term (paper asserts 0) ]        = {s3 / M: .6f}   -> nonzero? {abs(s3 / M) > 1e-3}")
print(f"  E[ A_i | eps_i ]  (true)                  = {ai_sum / M: .6f}   (pointwise bound |A_i| <= sqrt(N-1) = sqrt(2) = {math.sqrt(N - 1):.4f})")
print(f"  (1-1/N)*eps_i*E[1/D|eps_i]  (paper's S4)  = {s4rhs / M: .6f}   -> equal? {abs(ai_sum / M - s4rhs / M) < 1e-3}")
print("  Note: this is a proof-step error in Step 3; the bias conclusion of the theorem itself holds.")
assert abs(s3 / M) > 1e-3
assert abs(ai_sum / M - s4rhs / M) > 1e-3
assert abs(ai_sum / M) <= math.sqrt(N - 1) + 1e-9
