import torch, torch.nn as nn
from tokenizers import Tokenizer, models, pre_tokenizers
from transformers import PreTrainedTokenizerFast
from transformers.generation.candidate_generator import AssistantToTargetTranslator, _MapInputEmbedding

def make_tok(vocab):
    tok=Tokenizer(models.WordLevel(vocab=vocab, unk_token="<unk>"))
    tok.pre_tokenizer=pre_tokenizers.Whitespace()
    return PreTrainedTokenizerFast(tokenizer_object=tok)
class DummyAssist(nn.Module):
    def __init__(self,n=6,d=4):
        super().__init__()
        self.emb=nn.Embedding(n,d); self.head=nn.Linear(d,n,bias=False)
        self.device=torch.device('cpu')
    def get_output_embeddings(self): return self.head
    def set_output_embeddings(self,m): self.head=m
    def get_input_embeddings(self): return self.emb
    def set_input_embeddings(self,m): self.emb=m

print("="*70); print("F2: USD pruned lm-head maps logits to wrong target tokens"); print("="*70)
t=make_tok({"a":0,"b":1,"c":2,"d":3,"<unk>":4})
a=make_tok({"e":0,"a":1,"c":2,"b":3,"f":4,"<unk>":5})
print("target get_vocab order:", t.get_vocab())
print("assistant get_vocab order:", a.get_vocab())
am=DummyAssist()
tr=AssistantToTargetTranslator(t,a,target_vocab_size=5,assistant_model=am,assistant_prune_lm_head=True)
K=len(tr.assistant_overlap_token_ids)
logits=torch.arange(1,K+1,dtype=torch.float).view(1,1,K)
mapped=tr.get_target_logits(logits)[0,0]
expected=torch.full((5,),-float('inf'))
for j,aid in enumerate(tr.assistant_overlap_token_ids.tolist()):
    tid=tr._assistant_to_target_input_ids[aid].item(); expected[tid]=logits[0,0,j]
print("pruned col -> assistant id:", tr.assistant_overlap_token_ids.tolist())
print("pruned col -> target id   :", [tr._assistant_to_target_input_ids[x].item() for x in tr.assistant_overlap_token_ids.tolist()])
print("true target logits (expected):", expected.tolist())
print("mapped target logits (actual):", mapped.tolist())
print("mapping correct?", torch.equal(mapped, expected))
# Exact one-step speculative decoding output distribution: candidate sampled from q_true,
# acceptance/fallback uses q_mapped (which is what _speculative_sampling sees)
q_true=torch.softmax(expected[expected.isfinite()],dim=-1)  # only supported tokens with true logits
# build full target-sized q vectors over tokens 0..4
q_true_full=torch.zeros(5); q_true_full[expected.isfinite()]=q_true
q_map_raw=torch.softmax(mapped[mapped.isfinite()],dim=-1)
q_map_full=torch.zeros(5); q_map_full[mapped.isfinite()]=q_map_raw
p=torch.tensor([0.40,0.20,0.15,0.05,0.20],dtype=torch.float64)
accept=torch.clamp(p/q_map_full, max=1.0)
accept=torch.where(torch.isfinite(accept),accept,torch.zeros_like(accept))
out=torch.zeros(5,dtype=torch.float64)
for c in range(5):
    if q_true_full[c]>0:
        out[c]+=q_true_full[c]*accept[c]
beta=1-out.sum()
resid=torch.clamp(p-q_map_full,min=0); resid=resid/resid.sum()
out=out+beta*resid
print("p_target        :", [round(x,6) for x in p.tolist()])
print("output dist (TV):", [round(x,6) for x in out.tolist()], "TV=", round(float(0.5*(p-out).abs().sum()),6))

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
# map=True path only translates the last token, and collapses multi-token inputs to length 1
w.map=True
inp=torch.tensor([[1,2]])
out=w(inp)
print("map=True input shape", tuple(inp.shape), "-> embedding output shape", tuple(out.shape), "(expected [1,2,4]); last-token-only row", out[0,0,0].item())
# Now feed the original assistant id <unk>=5 that _prepare_assistant_input_ids appends while map=True
try:
    w(torch.tensor([[1,5]]))
    print("original assistant id 5 mapped OK (unexpected)")
except Exception as e:
    print("original assistant id 5 with map=True ->", type(e).__name__, str(e))
print("overlap mapping tensor length", len(tr.assistant_overlap_token_ids), "values", tr.assistant_overlap_token_ids.tolist())
