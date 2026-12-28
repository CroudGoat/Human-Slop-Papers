"""Minimal repro for SimpleQA grade-letter regex inversion (openai/simple-evals@652c89d0)."""
import re

CHOICE_LETTER_TO_STRING = {"A": "CORRECT", "B": "INCORRECT", "C": "NOT_ATTEMPTED"}

def extract_grade(grading_response: str) -> str:
    # Mirrors simpleqa_eval.py:125-126
    match = re.search(r"(A|B|C)", grading_response)
    return match.group(0) if match else "C"

cases = [
    ("CORRECT", "CORRECT"),
    ("INCORRECT", "INCORRECT"),
    ("NOT_ATTEMPTED", "NOT_ATTEMPTED"),
    ("A", "CORRECT"),
    ("B", "INCORRECT"),
    ("C", "NOT_ATTEMPTED"),
    ("Grade: CORRECT", "CORRECT"),
    ("Grade: INCORRECT", "INCORRECT"),
    ("Grade: NOT_ATTEMPTED", "NOT_ATTEMPTED"),
]
wrong = 0
for reply, expected in cases:
    got = CHOICE_LETTER_TO_STRING[extract_grade(reply)]
    ok = got == expected
    wrong += not ok
    print(f"{reply!r:24s} -> {got:14s} (expected {expected:14s}) {'OK' if ok else 'INVERTED'}")
print(f"mismatches: {wrong}/{len(cases)}")
assert wrong == 6
assert all(CHOICE_LETTER_TO_STRING[extract_grade(r)] == e for r, e in cases if len(r) == 1)
