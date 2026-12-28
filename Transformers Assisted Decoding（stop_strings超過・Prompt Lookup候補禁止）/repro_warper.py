"""PromptLookupCandidateGenerator applies *sampling warpers* to fake uniform logits to
detect 'forbidden' candidate tokens. TopP on uniform logits masks a contiguous block of
low token ids with -inf, which prompt lookup then treats as a hard ban.

Expected (no warper): candidates [5, 6, 0, 1]
Observed (TopP 0.9 in list): candidates [5, 6]  (tokens 0/1 spuriously 'forbidden')
"""
import torch
from transformers.generation.candidate_generator import PromptLookupCandidateGenerator
from transformers.generation.logits_process import LogitsProcessorList, TopPLogitsWarper

V = 32
input_ids = torch.tensor([[5, 6, 0, 1, 2, 5, 6, 0, 1, 2]])  # suffix (0,1,2) recurs at idx 2
# continuation candidates that intersect the TopP(0.5) fake-logit mask {16..25, ...}
input_b = torch.tensor([[5, 6, 16, 17, 2, 5, 6, 16, 17, 2]])  # suffix (16,17,2) recurs

def run(lp, ids=input_ids):
    gen = PromptLookupCandidateGenerator(
        eos_token_id=None, num_output_tokens=4, max_matching_ngram_size=3,
        max_length=100, logits_processor=lp, vocab_size=V,
    )
    cand, logits = gen.get_candidates(ids)
    return cand[0, ids.shape[1]:].tolist()

print("no warper        ->", run(None))
print("empty list       ->", run(LogitsProcessorList()))

lp = LogitsProcessorList([TopPLogitsWarper(top_p=0.9)])
fake = torch.ones(1, V)
out = lp(input_ids, fake)
banned = (out[0] == -float("inf")).nonzero().flatten().tolist()
print("TopP(0.9) on fake uniform logits masks token ids:", banned)
print("with TopP(0.9) warper ->", run(lp))

# top_p=0.5 masks half the vocab on the fake pass -> candidates containing any of
# those ids are silently cropped even though no rule forbids them
lp_half = LogitsProcessorList([TopPLogitsWarper(top_p=0.5)])
out_half = lp_half(input_ids, torch.ones(1, V))
banned_half = (out_half[0] == -float("inf")).nonzero().flatten().tolist()
print(f"TopP(0.5) masks {len(banned_half)}/{V} token ids on fake logits:", banned_half)
print("no warper, intersecting seq ->", run(None, input_b))
cand_with = run(lp_half, input_b)
print("with TopP(0.5) warper ->", cand_with, " <- silently cropped, no error/warning")

# sanity: what a real -inf processor (bad words) does -- the intended use case
from transformers.generation.logits_process import NoBadWordsLogitsProcessor
lp_bad = LogitsProcessorList([NoBadWordsLogitsProcessor(bad_words_ids=[[1]])])
print("with NoBadWords([[1]]) ->", run(lp_bad), "(expected [5,6,0]: crop AT 1)")
assert run(None) == run(LogitsProcessorList()) == [5, 6, 0, 1]
assert run(None, input_b) == [5, 6, 16, 17] and run(lp_half, input_b) == [5, 6]
assert run(lp_bad) == [5, 6, 0]
