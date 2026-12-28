import torch, copy
from transformers import GPT2Config, GPT2LMHeadModel, GenerationConfig, SynthIDTextWatermarkingConfig
from transformers.generation.logits_process import SynthIDTextWatermarkLogitsProcessor
torch.manual_seed(0)
cfg=GPT2Config(vocab_size=32,n_positions=64,n_embd=16,n_layer=1,n_head=2,bos_token_id=1,eos_token_id=2,pad_token_id=0)
target=GPT2LMHeadModel(cfg).eval()
assistant=GPT2LMHeadModel(cfg).eval()
assistant.load_state_dict(target.state_dict())
prompt=torch.tensor([[5,7,9]])
wm=SynthIDTextWatermarkingConfig(keys=[3,5,7,11], ngram_len=5, sampling_table_size=1009, sampling_table_seed=42, context_history_size=8)
# create processor manually to inspect
proc=wm.construct_processor(32, torch.device('cpu'))
print(type(proc))
gc=GenerationConfig(max_new_tokens=6, do_sample=True, temperature=1.0, eos_token_id=2, pad_token_id=0, num_assistant_tokens=4, assistant_confidence_threshold=None)
# First without assistant
torch.manual_seed(123)
out1=target.generate(prompt, generation_config=copy.deepcopy(gc), logits_processor=[proc])
print("no assist out", out1[0].tolist(), "proc num_calls", proc.state.num_calls if proc.state else None)
print("proc context after", proc.state.context.tolist() if proc.state else None)

# With assistant (new processor)
proc2=wm.construct_processor(32, torch.device('cpu'))
torch.manual_seed(123)
out2=target.generate(prompt, generation_config=copy.deepcopy(gc), assistant_model=assistant, logits_processor=[proc2])
print("assist out", out2[0].tolist(), "proc num_calls", proc2.state.num_calls if proc2.state else None)
print("proc context after", proc2.state.context.tolist() if proc2.state else None)
print("num generated tokens", out2.shape[1]-prompt.shape[1])
assert proc.state.num_calls == out1.shape[1] - prompt.shape[1] == 6
assert proc2.state.num_calls > out2.shape[1] - prompt.shape[1]
context = proc2.state.context[0].tolist()
assert all(out2[0, i:i + len(context)].tolist() != context for i in range(out2.shape[1]))
