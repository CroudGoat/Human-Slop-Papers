import itertools
import torch, torch.nn as nn
from tokenizers import Tokenizer, models, pre_tokenizers
from transformers import PreTrainedTokenizerFast
from transformers.generation.candidate_generator import AssistantToTargetTranslator

TARGET_VOCAB={"a":0,"b":1,"c":2,"d":3,"<unk>":4}
ASSIST_VOCAB={"e":0,"a":1,"c":2,"b":3,"f":4,"<unk>":5}
# The fast tokenizer's get_vocab() iteration order is random per process; pin it.
SWAPPED_ORDER=["<unk>","b","a","c","e","f"]
SORTED_ORDER=sorted(ASSIST_VOCAB,key=ASSIST_VOCAB.get)

def make_tok(vocab,order):
    tok=Tokenizer(models.WordLevel(vocab=vocab, unk_token="<unk>"))
    tok.pre_tokenizer=pre_tokenizers.Whitespace()
    fast=PreTrainedTokenizerFast(tokenizer_object=tok)
    fast.get_vocab=lambda: {k:vocab[k] for k in order}
    return fast
class DummyAssist(nn.Module):
    def __init__(self,n=6,d=4):
        super().__init__()
        self.emb=nn.Embedding(n,d); self.head=nn.Linear(d,n,bias=False)
        self.device=torch.device('cpu')
    def get_output_embeddings(self): return self.head
    def set_output_embeddings(self,m): self.head=m
    def get_input_embeddings(self): return self.emb
    def set_input_embeddings(self,m): self.emb=m

def one_step(assistant_order):
    t=make_tok(TARGET_VOCAB,list(TARGET_VOCAB))
    a=make_tok(ASSIST_VOCAB,assistant_order)
    am=DummyAssist()
    tr=AssistantToTargetTranslator(t,a,target_vocab_size=5,assistant_model=am,assistant_prune_lm_head=True)
    K=len(tr.assistant_overlap_token_ids)
    logits=torch.arange(1,K+1,dtype=torch.float).view(1,1,K)
    mapped=tr.get_target_logits(logits)[0,0]
    expected=torch.full((5,),-float('inf'))
    for j,aid in enumerate(tr.assistant_overlap_token_ids.tolist()):
        tid=tr._assistant_to_target_input_ids[aid].item(); expected[tid]=logits[0,0,j]
    # Exact one-step speculative decoding output distribution: candidate sampled from q_true,
    # acceptance/fallback uses q_mapped (which is what _speculative_sampling sees)
    q_true=torch.softmax(expected.double(),dim=-1)
    q_map=torch.softmax(mapped.double(),dim=-1)
    p=torch.tensor([0.40,0.20,0.15,0.05,0.20],dtype=torch.float64)
    accept=torch.clamp(p/q_map, max=1.0)
    accept=torch.where(torch.isfinite(accept),accept,torch.zeros_like(accept))
    out=torch.where(q_true>0,q_true*accept,torch.zeros_like(q_true))
    beta=1-out.sum()
    resid=torch.clamp(p-q_map,min=0)
    if resid.sum()>0:
        out=out+beta*resid/resid.sum()
    tv=float(0.5*(p-out).abs().sum())
    return t,a,am,tr,mapped,expected,p,out,tv

def report(tr,mapped,expected,p,out,tv):
    print("pruned col -> assistant id:", tr.assistant_overlap_token_ids.tolist())
    print("pruned col -> target id   :", [tr._assistant_to_target_input_ids[x].item() for x in tr.assistant_overlap_token_ids.tolist()])
    print("true target logits (expected):", expected.tolist())
    print("mapped target logits (actual):", mapped.tolist())
    print("mapping correct?", torch.equal(mapped, expected))
    print("p_target        :", [round(x,6) for x in p.tolist()])
    print("output dist (TV):", [round(x,6) for x in out.tolist()], "TV=", round(tv,6))

print("="*70); print("F2: USD pruned lm-head maps logits to wrong target tokens"); print("="*70)
t,a,am,tr,mapped,expected,p,out,tv=one_step(SWAPPED_ORDER)
print("target get_vocab order:", t.get_vocab())
print("assistant get_vocab order:", a.get_vocab())
report(tr,mapped,expected,p,out,tv)
assert not torch.equal(mapped, expected)
assert tv > 0.1

print()
print("-- control: assistant get_vocab order sorted by id --")
_,a_ctrl,_,tr_ctrl,mapped_ctrl,expected_ctrl,p,out_ctrl,tv_ctrl=one_step(SORTED_ORDER)
print("assistant get_vocab order:", a_ctrl.get_vocab())
report(tr_ctrl,mapped_ctrl,expected_ctrl,p,out_ctrl,tv_ctrl)
assert torch.equal(mapped_ctrl, expected_ctrl)
assert tv_ctrl < 1e-12

print()
print("-- sweep: all 24 iteration orders of the 4 shared tokens --")
sweep=[one_step(list(perm)+["e","f"])[-1] for perm in itertools.permutations(["a","b","c","<unk>"])]
nonzero=[x for x in sweep if x >= 1e-12]
print("orders with TV>0:", len(nonzero), "of", len(sweep), "; TV range over those:", round(min(nonzero),6), "to", round(max(nonzero),6))
assert len(sweep) == 24 and len(nonzero) == 23

print()
print("="*70); print("F3: _MapInputEmbedding drops tokens and mis-indexes original assistant ids"); print("="*70)
w=am.get_input_embeddings()
print("after translator init, assistant embedding type:", type(w).__name__, "map flag:", getattr(w,'map',None))
# Make each original assistant embedding row identifiable by its row id
with torch.no_grad():
    w.original_embedding.weight.copy_(torch.arange(6*4,dtype=torch.float).view(6,4)//4)
# map=False (what USD sets before every assistant prefill via unmap_input_ids) embeds mixed ids verbatim
w.map=False
out_unmapped=w(torch.tensor([[0]]))
print("map=False input [[0]] -> row", out_unmapped[0,0,0].item(), "; true assistant id for pruned col 0 is", tr.assistant_overlap_token_ids[0].item())
assert out_unmapped[0,0,0].item() != tr.assistant_overlap_token_ids[0].item()
# map=True path only translates the last token, and collapses multi-token inputs to length 1
w.map=True
inp=torch.tensor([[1,2]])
emb=w(inp)
print("map=True input shape", tuple(inp.shape), "-> embedding output shape", tuple(emb.shape), "(expected [1,2,4]); last-token-only row", emb[0,0,0].item())
assert tuple(emb.shape) == (1,1,4)
# Now feed the original assistant id <unk>=5 that _prepare_assistant_input_ids appends while map=True
try:
    w(torch.tensor([[1,5]]))
    raise AssertionError("original assistant id 5 was accepted")
except IndexError as e:
    print("original assistant id 5 with map=True ->", type(e).__name__, str(e))
print("overlap mapping tensor length", len(tr.assistant_overlap_token_ids), "values", tr.assistant_overlap_token_ids.tolist())
