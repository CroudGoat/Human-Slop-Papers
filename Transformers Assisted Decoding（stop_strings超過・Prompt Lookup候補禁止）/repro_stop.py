"""Stop strings are evaluated per-token in `_sample` but only at end-of-round in
`_assisted_decoding`. `_assisted_decoding` crops accepted tokens at EOS inline, but has
no equivalent for StopStringCriteria -> a stop string completing mid-block is silently
overshot and generate() returns text past the stop string.

Setup: tiny GPT-2 (real cache) + a stateless processor that forces a fixed token cycle
a->b->c->d->e->f->a..., and prompt-lookup decoding (candidates copied from the prompt,
always accepted). stop_strings=["cd"] must stop generation at the first "d" in plain
decoding; with prompt lookup the stop point is expected to be overshot.
"""
import torch
from tokenizers import Tokenizer, models, pre_tokenizers, decoders, Regex
from transformers import PreTrainedTokenizerFast, GPT2Config, GPT2LMHeadModel
from transformers.generation.logits_process import LogitsProcessor

VOCAB = {"<unk>": 0, "<pad>": 1, "a": 2, "b": 3, "c": 4, "d": 5, "e": 6, "f": 7}
NEXT = {2: 3, 3: 4, 4: 5, 5: 6, 6: 7, 7: 2}

tok = Tokenizer(models.WordLevel(vocab=VOCAB, unk_token="<unk>"))
tok.pre_tokenizer = pre_tokenizers.Split(Regex("."), behavior="isolated")
tok.decoder = decoders.Fuse()
fast = PreTrainedTokenizerFast(tokenizer_object=tok, unk_token="<unk>", pad_token="<pad>")

class ForceCycle(LogitsProcessor):
    """Masks everything except the next token in the a->b->...->f->a cycle."""
    def __call__(self, input_ids, scores):
        out = scores.clone()
        out[:] = -float("inf")
        for b in range(input_ids.shape[0]):
            nxt = NEXT.get(input_ids[b, -1].item(), 3)
            out[b, nxt] = 0.0
        return out

torch.manual_seed(0)
cfg = GPT2Config(vocab_size=8, n_positions=64, n_embd=8, n_layer=1, n_head=2,
                 bos_token_id=0, eos_token_id=None, pad_token_id=1)
model = GPT2LMHeadModel(cfg).eval()

prompt = fast("abcdefabcdef", add_special_tokens=False)["input_ids"]
prompt_t = torch.tensor([prompt])
print("prompt ids:", prompt)

cyc = ForceCycle()

plain = model.generate(
    prompt_t, max_new_tokens=20, do_sample=False,
    stop_strings=["cd"], tokenizer=fast,
    logits_processor=[ForceCycle()], pad_token_id=1,
)
print("plain     :", plain[0].tolist(), "->", repr(fast.decode(plain[0])))

assist = model.generate(
    prompt_t, max_new_tokens=20, do_sample=False,
    stop_strings=["cd"], tokenizer=fast,
    prompt_lookup_num_tokens=5, max_matching_ngram_size=3,
    logits_processor=[ForceCycle()], pad_token_id=1,
)
print("prompt-lkp:", assist[0].tolist(), "->", repr(fast.decode(assist[0])))
print()
print("new tokens plain:", plain.shape[1] - prompt_t.shape[1])
print("new tokens assist:", assist.shape[1] - prompt_t.shape[1])
assert (plain.shape[1] - prompt_t.shape[1], assist.shape[1] - prompt_t.shape[1]) == (4, 20)
