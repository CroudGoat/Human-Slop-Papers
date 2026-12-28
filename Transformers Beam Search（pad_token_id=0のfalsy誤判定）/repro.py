import torch, math
from transformers.generation.logits_process import TopHLogitsWarper
print("="*70); print("F4: TopHLogitsWarper entropy criterion mismatch + top_n=100 truncation"); print("="*70)
p=torch.tensor([0.8,0.1,0.1],dtype=torch.float64)
logits=torch.log(p).view(1,3)
top_h=0.6
H=float(-(p*torch.log(p)).sum())
tau=top_h*H
def renorm_H(probs):
    q=probs/probs.sum()
    return float(-(q*torch.log(q)).sum())
print("probs",p.tolist(),"H(full)=",round(H,6),"tau=top_h*H=",round(tau,6))
for k in [1,2,3]:
    print(f"  doc criterion k={k}: renorm H={renorm_H(p[:k]):.6f} <= tau? {renorm_H(p[:k])<=tau}")
w=TopHLogitsWarper(top_h=top_h)
out=w(torch.ones(1,1,dtype=torch.long),logits.clone())
kept=(torch.isfinite(out[0])).nonzero().flatten().tolist()
print("  code kept indices",kept,"(doc-derived expected [0,1])")
# top_h=1.0 identity check on uniform V=1000
V=1000
out1=TopHLogitsWarper(top_h=1.0)(torch.ones(1,1,dtype=torch.long), torch.zeros(1,V))
kept1=int(torch.isfinite(out1).sum())
print("  top_h=1.0 uniform V=1000: kept",kept1,"tokens; entropy logV=",round(math.log(V),3),"vs log(kept)=",round(math.log(kept1),3),"TV from target uniform =",1-kept1/V)

print()
print("="*70); print("F5: beam search output_fill_value truthiness bug with pad_token_id=0"); print("="*70)
from transformers import PreTrainedModel, PretrainedConfig
from transformers.modeling_outputs import CausalLMOutputWithPast
from transformers.generation.utils import GenerationMixin
class ToyConfig(PretrainedConfig):
    model_type="toy"
    def __init__(self, vocab_size=5, **kw):
        super().__init__(**kw); self.vocab_size=vocab_size; self.is_encoder_decoder=False
class ToyModel(PreTrainedModel, GenerationMixin):
    config_class=ToyConfig
    def __init__(self, table):
        super().__init__(ToyConfig(vocab_size=table.shape[-1]))
        self.register_buffer("table",table); self.dummy=torch.nn.Parameter(torch.zeros(1))
    def forward(self, input_ids=None, attention_mask=None, use_cache=False, return_dict=True, **kw):
        B,S=input_ids.shape; last=input_ids[:,-1]
        return CausalLMOutputWithPast(logits=self.table[last].unsqueeze(1).expand(B,S,-1).clone())
    def _supports_default_dynamic_cache(self): return False
V=8; table=torch.zeros(V,V)
table[1,2]=10.0    # prompt token1 -> EOS=2 quickly
table[4,3]=10.0; table[3,3]=10.0; table[2,3]=10.0; table[0,3]=10.0; table[5:,3]=10.0
model=ToyModel(table)
prompts=torch.tensor([[1],[4]])
rows={}
for pad in [0,7]:
    out=model.generate(prompts, num_beams=2, max_new_tokens=4, do_sample=False, early_stopping=False, length_penalty=0.0, use_cache=False, eos_token_id=2, pad_token_id=pad, return_dict_in_generate=True)
    print(f"  pad_token_id={pad}: sequences={out.sequences.tolist()} beam_indices={out.beam_indices.tolist()}")
    rows[pad]=out.sequences[0].tolist()
print("  expected row0 padding tokens = pad_token_id (0); actual at pad=0 are EOS=2")
assert kept == [0] and kept1 == 100
assert rows == {0: [1, 2, 2, 2, 2], 7: [1, 2, 7, 7, 7]}
