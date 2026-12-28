"""Minimal repro for lm-evaluation-harness bbh_cot_fewshot extractor truncation (65a25f43)."""
import re

PAT = re.compile(r"(?<=the answer is )(.*)(?=.)")

def score(resp, gold="123"):
    m = PAT.search(resp)
    ext = m.group(1) if m else "[invalid]"
    return ext, int(ext == gold)

for resp in [
    "So the answer is 123.",
    "So the answer is 123",
    "So the answer is 123. ",
    "The answer is 123.",
]:
    ext, ok = score(resp)
    print(f"{resp!r:28s} -> extracted={ext!r:12s} exact_match={ok}")
assert [score(r) for r in ("So the answer is 123.", "So the answer is 123", "So the answer is 123. ", "The answer is 123.")] == [
    ("123", 1), ("12", 0), ("123.", 0), ("[invalid]", 0)]
