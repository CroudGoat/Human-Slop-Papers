"""token_healing silently rewrites the prompt even when NO healing applies:
 1. BOS -> PAD replacement (line: `torch.where(input_ids == bos, pad, ...)`) is never
    restored for rows that skip healing -> outer generate conditions on PAD, not BOS.
 2. The prompt is decoded -> `.strip()` -> re-encoded: trailing whitespace tokens are
    silently dropped from the conditioning prompt.
Both happen whenever generation_config.token_healing=True, with no warning.
"""
import torch
from tokenizers import Tokenizer, models, pre_tokenizers, decoders, Regex
from tokenizers.processors import TemplateProcessing
from transformers import PreTrainedTokenizerFast, GPT2Config, GPT2LMHeadModel

VOCAB = {"<unk>": 0, "<pad>": 1, "<bos>": 2, "a": 3, "ab": 4, "abc": 5, "b": 6, " ": 7}

tok = Tokenizer(models.WordLevel(vocab=VOCAB, unk_token="<unk>"))
tok.pre_tokenizer = pre_tokenizers.Split(Regex("."), behavior="isolated")
tok.decoder = decoders.Fuse()
tok.post_processor = TemplateProcessing(single="<bos> $A", pair="<bos> $A $B", special_tokens=[("<bos>", 2)])
fast = PreTrainedTokenizerFast(
    tokenizer_object=tok, unk_token="<unk>", pad_token="<pad>", bos_token="<bos>"
)

torch.manual_seed(0)
cfg = GPT2Config(vocab_size=8, n_positions=64, n_embd=8, n_layer=1, n_head=2,
                 bos_token_id=2, eos_token_id=None, pad_token_id=1)
model = GPT2LMHeadModel(cfg).eval()

# Prompt "ab " (trailing space): ids [bos, "ab", " "]
enc = fast("ab ", add_special_tokens=True)
print("original prompt ids:", enc.input_ids)          # expect [2, 4, 7]
orig = torch.tensor([enc.input_ids])

healed = model.heal_tokens(orig.clone(), fast)
print("healed prompt ids   :", healed[0].tolist())
print("BOS still present?  ", (healed[0] == 2).any().item())
print("PAD where BOS was?  ", healed[0, 0].item() == 1)
print("trailing space kept?", 7 in healed[0].tolist())
print("decoded healed      :", repr(fast.decode(healed[0])))
assert orig[0].tolist() == [2, 3, 6, 7] and healed[0].tolist() == [1, 3, 6]
