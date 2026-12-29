import torch
from tokenizers import Tokenizer, decoders, models, pre_tokenizers
from transformers import PreTrainedTokenizerFast
from transformers.generation.stopping_criteria import StopStringCriteria


def make_byte_level_tokenizer() -> PreTrainedTokenizerFast:
    vocab = {
        "<pad>": 0,
        "Hello": 1,
        "Unavailable": 2,
        "world": 3,
        "cab": 4,
        "abc": 5,
        "stop_now": 6,
    }
    tok = Tokenizer(models.WordLevel(vocab=vocab, unk_token="<pad>"))
    tok.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    tok.decoder = decoders.ByteLevel()
    return PreTrainedTokenizerFast(tokenizer_object=tok, pad_token="<pad>")


def main() -> None:
    tokenizer = make_byte_level_tokenizer()

    # Case 1: 'Unavailable' contains 'b' in the middle, does NOT end with 'b'.
    crit_b = StopStringCriteria(tokenizer=tokenizer, stop_strings=["b"])
    ids_unavail = torch.tensor([[1, 2]])  # "HelloUnavailable"
    res_unavail = bool(crit_b(ids_unavail, None).item())
    text_unavail = tokenizer.decode(ids_unavail[0])

    # Case 2: 'stop_now' contains 'stop' at the start, does NOT end with 'stop'.
    crit_stop = StopStringCriteria(tokenizer=tokenizer, stop_strings=["stop"])
    ids_stopnow = torch.tensor([[1, 6]])  # "Hellostop_now"
    res_stopnow = bool(crit_stop(ids_stopnow, None).item())
    text_stopnow = tokenizer.decode(ids_stopnow[0])

    # Control: 'cab' genuinely ends with 'b' -> True; 'world' has no 'b' -> False.
    ids_cab = torch.tensor([[1, 4]])  # "Hellocab"
    ids_world = torch.tensor([[1, 3]])  # "Helloworld"
    res_cab = bool(crit_b(ids_cab, None).item())
    res_world = bool(crit_b(ids_world, None).item())

    assert text_unavail.endswith("b") is False and res_unavail is True
    assert text_stopnow.endswith("stop") is False and res_stopnow is True
    assert tokenizer.decode(ids_cab[0]).endswith("b") is True and res_cab is True
    assert tokenizer.decode(ids_world[0]).endswith("b") is False and res_world is False

    print(f"bug_1 text={text_unavail!r} endswith('b')={text_unavail.endswith('b')} criteria={res_unavail}")
    print(f"bug_2 text={text_stopnow!r} endswith('stop')={text_stopnow.endswith('stop')} criteria={res_stopnow}")
    print(f"ctrl_true text={tokenizer.decode(ids_cab[0])!r} endswith('b')=True criteria={res_cab}")
    print(f"ctrl_false text={tokenizer.decode(ids_world[0])!r} endswith('b')=False criteria={res_world}")


if __name__ == "__main__":
    main()
