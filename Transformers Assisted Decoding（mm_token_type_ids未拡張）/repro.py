import torch, traceback, math
print("="*70)
print("F1: mm_token_type_ids not extended in assisted decoding")
print("="*70)
from transformers import GPT2Config, GPT2LMHeadModel
class MMGPT2(GPT2LMHeadModel):
    def forward(self, input_ids=None, attention_mask=None, mm_token_type_ids=None, position_ids=None, use_cache=True, return_dict=True, **kwargs):
        if mm_token_type_ids is not None:
            print("  forward input_ids", tuple(input_ids.shape), "mm_token_type_ids", tuple(mm_token_type_ids.shape))
            assert mm_token_type_ids.shape == input_ids.shape, (mm_token_type_ids.shape, input_ids.shape)
        return super().forward(input_ids=input_ids, attention_mask=attention_mask, position_ids=position_ids, use_cache=use_cache, return_dict=return_dict, **kwargs)
torch.manual_seed(0)
cfg=GPT2Config(vocab_size=20,n_positions=32,n_embd=8,n_layer=1,n_head=1,eos_token_id=None,pad_token_id=0)
target=MMGPT2(cfg).eval(); assistant=MMGPT2(cfg).eval()
prompt=torch.tensor([[1,2,3,4]]); mm=torch.tensor([[0,0,0,0]])
# non-assisted control works
out=target.generate(prompt, mm_token_type_ids=mm.clone(), do_sample=False, max_new_tokens=2, use_cache=True)
print("  non-assisted control OK", out.tolist())
failed = False
try:
    target.generate(prompt, mm_token_type_ids=mm.clone(), assistant_model=assistant, do_sample=False, max_new_tokens=4, num_assistant_tokens=2, use_cache=True)
    print("  assisted UNEXPECTEDLY OK")
except AssertionError as e:
    print("  assisted FAILED shape assertion:", e)
    failed = True
from transformers.generation.candidate_generator import _prepare_token_type_ids
kw={"mm_token_type_ids":torch.zeros(1,4,dtype=torch.long), "moe_mm_token_type_ids":torch.zeros(1,4,dtype=torch.long)}
_prepare_token_type_ids(kw, 7)
print("  _prepare_token_type_ids left mm shape", tuple(kw["mm_token_type_ids"].shape), "moe_mm shape", tuple(kw["moe_mm_token_type_ids"].shape), "expected (1,7)")
assert failed
assert all(tuple(v.shape) == (1, 4) for v in kw.values())
