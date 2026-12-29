import torch
from tokenizers import Tokenizer, decoders, models, pre_tokenizers
from transformers import DataCollatorForLanguageModeling, PreTrainedTokenizerFast


def make_bpe_like_tokenizer() -> PreTrainedTokenizerFast:
    # Gapless ByteLevel offsets: leading space is absorbed into each following token.
    vocab = {
        "<pad>": 0, "<mask>": 1, "The": 2, "Ġquick": 3, "Ġbrown": 4,
        "Ġfox": 5, "Ġjumps": 6, "Ġover": 7,
    }
    tok = Tokenizer(models.WordLevel(vocab=vocab, unk_token="<pad>"))
    tok.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    tok.decoder = decoders.ByteLevel()
    return PreTrainedTokenizerFast(tokenizer_object=tok, pad_token="<pad>", mask_token="<mask>")


def make_wordpiece_tokenizer() -> PreTrainedTokenizerFast:
    vocab = {
        "[PAD]": 0, "[UNK]": 1, "[MASK]": 2, "The": 3, "quick": 4,
        "brown": 5, "fox": 6, "jumps": 7, "over": 8,
    }
    tok = Tokenizer(models.WordPiece(vocab=vocab, unk_token="[UNK]"))
    tok.pre_tokenizer = pre_tokenizers.Whitespace()
    tok.decoder = decoders.WordPiece()
    return PreTrainedTokenizerFast(tokenizer_object=tok, pad_token="[PAD]", mask_token="[MASK]")


def evaluate(tokenizer: PreTrainedTokenizerFast, text: str) -> tuple[int, list[int]]:
    enc = tokenizer(text, return_offsets_mapping=True, return_special_tokens_mask=True)
    collator = DataCollatorForLanguageModeling(
        tokenizer=tokenizer, mlm=True, mlm_probability=0.15, whole_word_mask=True
    )
    offsets = enc["offset_mapping"]
    # Count gap-based word boundaries as data_collator.py:1001 does.
    gaps = 1 + sum(1 for i in range(1, len(offsets)) if offsets[i][0] != offsets[i - 1][1])
    counts = []
    for seed in range(30):
        torch.manual_seed(seed)
        batch = collator([dict(enc)])
        masked = int((batch["labels"][0] != -100).sum().item())
        counts.append(masked)
    return gaps, counts


def main() -> None:
    text = "The quick brown fox jumps over"
    bpe_words, bpe_counts = evaluate(make_bpe_like_tokenizer(), text)
    wp_words, wp_counts = evaluate(make_wordpiece_tokenizer(), text)

    bpe_distinct = sorted(set(bpe_counts))
    wp_partial = sum(1 for c in wp_counts if 0 < c < 6)
    bpe_partial = sum(1 for c in bpe_counts if 0 < c < 6)

    assert bpe_words == 1
    assert bpe_partial == 0 and bpe_distinct == [0, 6]
    assert wp_words == 6 and wp_partial > 0

    print(f"bytelevel_bpe: detected_words={bpe_words} partial_masks={bpe_partial}/30 distinct_counts={bpe_distinct}")
    print(f"wordpiece_ctrl: detected_words={wp_words} partial_masks={wp_partial}/30 distinct_counts={sorted(set(wp_counts))}")


if __name__ == "__main__":
    main()
