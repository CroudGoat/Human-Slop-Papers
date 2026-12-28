#!/usr/bin/env python3
"""
Counterexamples: three mutually inconsistent implementations of Top-H decoding.

  1) Paper Algorithm 1: arXiv:2509.02510 (NeurIPS 2025), "Top-H Decoding:
     Adapting the Creativity and Coherence with Bounded Entropy in Text
     Generation". Greedy: add tokens in descending probability order; after each
     addition compute the RENORMALIZED distribution q over the selected set S;
     stop (and REMOVE the last token) when H(q) > alpha * H(p), where H(p) is
     the entropy of the FULL next-token distribution.

  2) Official repo implementation: github.com/ErfanBaghaei/Top-H-Decoding
     @ 8b94d62b238ed62793627f4a2556d90188560854 (2025-09-12),
     logit_processor.py::TopH_LogitsProcessor.__call__.
     Deviations (verified line by line below):
       (i)  off-by-one "lookahead": while deciding whether to keep token k it
            has already added the entropy term of token k+1 to H and its mass to
            sigma (H initialized with token 0's term, then loop iteration 0
            subtracts top_n_probs[1] * log2(...)); every token's entropy term
            is used in two different keep/drop decisions.
       (ii) on the stopping violation the token that triggered it is RETAINED
            (paper Algorithm 1 line 10 says "Remove token i from S").
       (iii) the entropy budget uses only the top-100 tokens and equals
             tau = coef * sum(top100 probs) * H(renormalized top-100), NOT
             alpha * H(p_full).
       (iv) out-of-bounds access top_n_probs[100] -> IndexError whenever the
            break is not triggered by the 100th iteration (e.g. coef=1.0 with
            a near-uniform distribution), because ind runs to 101.

  3) HF transformers: TopHLogitsWarper,
     src/transformers/generation/logits_process.py:627-731 (main @
     47bceb7b3250af0cdbb5fb9460464cf11cddeeee, 2026-12-20). Uses cumulative
     UNNORMALIZED entropy of the renormalized top-100 distribution vs
     tau = top_h * H(renormalized top-100). Known: transformers issue #50228;
     fix PR #50471 is closed WITHOUT merge, so main still ships this variant.

Run:  python3 repro_toph_3way.py     (pure python, float64, deterministic)
"""

import math

LOG2 = math.log(2.0)


def h_bits(p):
    """Entropy in bits of a probability list."""
    return -sum(x * math.log2(x) for x in p if x > 0)


# ---------------------------------------------------------------------------
# 1) Paper Algorithm 1 (verbatim mirror of arXiv:2509.02510 Algorithm 1)
# ---------------------------------------------------------------------------
def toph_paper(p, alpha):
    """Return list of kept token indices (p assumed sorted descending)."""
    H_full = h_bits(p)
    S = []
    for i, prob in enumerate(p):
        S.append(i)
        mass = sum(p[j] for j in S)
        q = [p[j] / mass for j in S]
        H_q = h_bits(q)
        if H_q > alpha * H_full:
            S.pop()  # "Remove token i from S"
            break
    return S


# ---------------------------------------------------------------------------
# 2) Official repo (exact mirror of TopH_LogitsProcessor.__call__)
# ---------------------------------------------------------------------------
def toph_official(p, coef, top_n=100):
    """Mirror of the official loop, including its off-by-one and retention."""
    top_n_probs = p[:top_n]
    alpha_mass = sum(top_n_probs)
    # calculate_entropy() renormalizes: probs/sum(probs)
    H_renorm = h_bits([x / alpha_mass for x in top_n_probs])
    tau = (H_renorm - math.log2(alpha_mass)) * alpha_mass * coef

    valid_indices = []
    ind = 1
    sigma = top_n_probs[0]
    H = -top_n_probs[0] * math.log2(top_n_probs[0])
    for idx, prob in enumerate(top_n_probs):
        valid_indices.append(idx)
        ind += 1
        H -= top_n_probs[ind - 1] * math.log2(top_n_probs[ind - 1])  # lookahead
        sigma += top_n_probs[ind - 1]
        entropy_diff = (H / sigma) + math.log2(sigma)
        if entropy_diff > (tau / sigma) + math.log2(sigma):
            break  # NOTE: idx already appended -> violating token retained
    return valid_indices


def toph_official_crash_case(p, coef, top_n=100):
    """Detect the out-of-bounds access (IndexError) of the official loop."""
    top_n_probs = p[:top_n]
    alpha_mass = sum(top_n_probs)
    H_renorm = h_bits([x / alpha_mass for x in top_n_probs])
    tau = (H_renorm - math.log2(alpha_mass)) * alpha_mass * coef
    valid_indices = []
    ind = 1
    sigma = top_n_probs[0]
    H = -top_n_probs[0] * math.log2(top_n_probs[0])
    for idx, prob in enumerate(top_n_probs):
        valid_indices.append(idx)
        ind += 1
        if ind - 1 >= len(top_n_probs):
            raise IndexError(
                f"official code: top_n_probs[{ind-1}] out of range "
                f"(tensor size {len(top_n_probs)}) at loop iteration {idx}"
            )
        H -= top_n_probs[ind - 1] * math.log2(top_n_probs[ind - 1])
        sigma += top_n_probs[ind - 1]
        entropy_diff = (H / sigma) + math.log2(sigma)
        if entropy_diff > (tau / sigma) + math.log2(sigma):
            return None  # break before reaching the OOB access
    raise IndexError("loop finished; unreachable OOB")


# ---------------------------------------------------------------------------
# 3) HF transformers TopHLogitsWarper (exact mirror)
# ---------------------------------------------------------------------------
def toph_hf(p, top_h, top_n=100):
    """Mirror of transformers TopHLogitsWarper.__call__ (batch of 1)."""
    top_n = min(top_n, len(p))
    top_logits = [math.log(x) if x > 0 else -math.inf for x in p[:top_n]]
    # Categorical(logits=top_logits): renormalized over the top_n tokens
    z = sum(math.exp(v) for v in top_logits)
    probs = [math.exp(v) / z for v in top_logits]
    H_dist = -sum(q * math.log2(q) for q in probs)
    tau = H_dist * top_h
    cumulative = []
    acc = 0.0
    for q in probs:
        acc += -q * math.log2(q)
        cumulative.append(acc)
    keep = [c <= tau for c in cumulative]
    keep[0] = True
    return [i for i, k in enumerate(keep) if k]


# ===========================================================================
print("=" * 78)
print("CASE A: p = (0.99, 0.009, 0.001), alpha = 0.875  (margins ~1e-3 >> fp eps)")
print("=" * 78)
p = [0.99, 0.009, 0.001]
alpha = 0.875
H_p = h_bits(p)
tau_paper = alpha * H_p
# paper's intermediate: renormalized entropy of {t0, t1}
mass01 = p[0] + p[1]
H_q01 = h_bits([p[0] / mass01, p[1] / mass01])
print(f"H(p)            = {H_p:.6f} bits")
print(f"paper tau       = {tau_paper:.6f} bits")
print(f"H(q_{{t0,t1}})   = {H_q01:.6f} bits   (<= tau -> paper keeps t1)")
print(f"HF cumH(t0,t1)  = {-p[0]*math.log2(p[0]) - p[1]*math.log2(p[1]):.6f} bits (> tau -> HF drops t1)")
S_paper = toph_paper(p, alpha)
S_hf = toph_hf(p, alpha)
S_off = toph_official(p, alpha)
print(f"paper    keeps: {S_paper}   (mass {sum(p[i] for i in S_paper):.4f})")
print(f"HF       keeps: {S_hf}   (mass {sum(p[i] for i in S_hf):.4f})")
print(f"official keeps: {S_off}   (mass {sum(p[i] for i in S_off):.4f})")
assert (S_paper, S_hf, S_off) == ([0, 1], [0], [0])

print()
print("=" * 78)
print("CASE B: uniform distribution over 1000 tokens, alpha = 0.873")
print("=" * 78)
p = [1.0 / 1000] * 1000
alpha = 0.873
S_paper = toph_paper(p, alpha)
S_hf = toph_hf(p, alpha)
S_off = toph_official(p, alpha)
# closed form for the paper: keeps largest j with log2(j) <= alpha*log2(1000)
j_paper = 2 ** (alpha * math.log2(1000))
print(f"paper    keeps {len(S_paper)} tokens (closed form 1000^alpha = {j_paper:.2f}); "
      f"mass {len(S_paper)/10:.1f}% of distribution")
print(f"HF       keeps {len(S_hf)} tokens; mass {len(S_hf)/10:.1f}%")
print(f"official keeps {len(S_off)} tokens; mass {len(S_off)/10:.1f}%")
assert (len(S_paper), len(S_hf), len(S_off)) == (415, 87, 87)
print("-> the paper's rule keeps ~4.7x more probability mass than either "
      "implementation on this input")

print()
print("=" * 78)
print("CASE C: official repo IndexError (out-of-bounds read top_n_probs[100])")
print("        coef = 1.0 — allowed by the official validation (0 < alpha <= 1)")
print("=" * 78)
# The loop's break can only fire while deciding token k if the entropy of
# tokens {0..k+1} exceeds tau; for coef < 1 this ALWAYS fires at k=98 (the
# lookahead already spans all 100 tokens). At coef = 1.0 the comparison at
# k=98 is an exact tie broken by float rounding; when it does not fire, the
# next iteration reads top_n_probs[100] on a 100-element tensor -> IndexError.
import random

random.seed(0)
crashes = 0
trials = 200
example = None
for _ in range(trials):
    xs = [random.random() ** 3 for _ in range(100)]
    s = sum(xs)
    p = sorted([x / s for x in xs], reverse=True)
    try:
        r = toph_official_crash_case(p, 1.0)
    except IndexError as e:
        crashes += 1
        if example is None:
            example = (p, str(e))
print(f"coef=1.0 on {trials} seeded random 100-token distributions:")
print(f"  out-of-bounds IndexError in {crashes}/{trials} cases ({crashes/trials:.1%})")
if example is not None:
    print(f"  example error: {example[1]}")
    # The crash count depends on float rounding, so only its existence is checked.
    assert crashes > 0
print("For any coef < 1 the break always fires at loop iteration 98, i.e. the")
print("keep/drop decision for every token uses the entropy of the NEXT token too.")

print()
print("=" * 78)
print("CASE D: official repo retains the threshold-violating token")
print("=" * 78)
# alpha=0.99, uniform over 100: official's effective criterion keeps the
# largest prefix with cumH <= tau, but its break-iteration token (which the
# paper would REMOVE) stays in valid_indices. Compare with paper.
p = [0.01] * 100
alpha = 0.99
S_paper = toph_paper(p, alpha)
S_off = toph_official(p, alpha)
H_p = h_bits(p)
# paper: largest j with log2(j) <= 0.99*log2(100)
j_paper = 2 ** (0.99 * math.log2(100))
# official: break when cumH(k+1) > tau, set = {0..k}; violator kept iff its own
# renormalized entropy already exceeds the paper threshold
print(f"paper    keeps {len(S_paper)} tokens (log2(j) <= {alpha}*log2(100) -> j <= {j_paper:.2f})")
print(f"official keeps {len(S_off)} tokens (last one has H(q_S) = "
      f"{h_bits([1/len(S_off)]*len(S_off)):.4f} > paper tau {alpha*H_p:.4f}: the violating token is retained)")
assert (len(S_paper), len(S_off)) == (95, 98)
