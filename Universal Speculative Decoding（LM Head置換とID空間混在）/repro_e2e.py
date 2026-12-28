import torch
from tokenizers import Tokenizer, models, pre_tokenizers, decoders
from transformers import PreTrainedTokenizerFast, GPT2Config, GPT2LMHeadModel, GenerationConfig
from transformers.generation.candidate_generator import _MapInputEmbedding, AssistantVocabTranslatorCache
calls=[]
orig=_MapInputEmbedding.forward
def dbg(self, input_ids):
    calls.append((input_ids.tolist(), bool(self.map)))
    return orig(self, input_ids)
_MapInputEmbedding.forward=dbg
def make_tok(vocab):
    tok=Tokenizer(models.WordLevel(vocab=vocab, unk_token="<unk>"))
    tok.pre_tokenizer=pre_tokenizers.Whitespace(); tok.decoder=decoders.Fuse()
    return PreTrainedTokenizerFast(tokenizer_object=tok)
t=make_tok({"a":0,"b":1,"c":2,"d":3,"<unk>":4})
a=make_tok({"e":0,"a":1,"c":2,"b":3,"f":4,"<unk>":5})
# Real fast-tokenizer get_vocab order is arbitrary (varies across processes); force a concrete
# order != id order here to make the mixed-id mis-embedding visible deterministically.
t.get_vocab=lambda: {"b":1,"<unk>":4,"a":0,"d":3,"c":2}
a.get_vocab=lambda: {"<unk>":5,"b":3,"c":2,"a":1,"f":4,"e":0}
torch.manual_seed(0)
tcfg=GPT2Config(vocab_size=5,n_positions=32,n_embd=8,n_layer=1,n_head=1,bos_token_id=0,eos_token_id=None,pad_token_id=0,tie_word_embeddings=False)
acfg=GPT2Config(vocab_size=6,n_positions=32,n_embd=8,n_layer=1,n_head=1,bos_token_id=0,eos_token_id=None,pad_token_id=0,tie_word_embeddings=False)
target=GPT2LMHeadModel(tcfg).eval(); assistant=GPT2LMHeadModel(acfg).eval()
with torch.no_grad():
    assistant.transformer.wte.weight.copy_(torch.arange(6*8,dtype=torch.float).view(6,8)//8)
assistant.generation_config.assistant_confidence_threshold=None
prompt=torch.tensor([[0,1]])
gc=GenerationConfig(max_new_tokens=4, do_sample=True, temperature=1.0, num_assistant_tokens=2, assistant_confidence_threshold=None)
out=target.generate(prompt, generation_config=gc, assistant_model=assistant, tokenizer=t, assistant_tokenizer=a)
print("generated sequence:", out.tolist())
print("_MapInputEmbedding.forward calls (input_ids, map_before):", calls)
for tk,d in AssistantVocabTranslatorCache._cache.items():
    for ak,tr in d.items():
        print("pruned index -> original assistant id:", {i:int(x) for i,x in enumerate(tr.assistant_overlap_token_ids)})
        call=next(c for c in calls if len(c[0][0])>1)
        first=call[0][0][0]
        print(f"multi-token call input {call[0]} had map_before={call[1]}; token {first} is a pruned index,")
        print(f"  but map=False embeds original row {first} instead of mapped assistant id {int(tr.assistant_overlap_token_ids[first])}")
        assert not call[1] and int(tr.assistant_overlap_token_ids[first]) != first
assert AssistantVocabTranslatorCache._cache
