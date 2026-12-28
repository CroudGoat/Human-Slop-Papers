"""Minimal logic repro for EvalPlus Mbpp/164 and Mbpp/295 special oracles (commit 26d6d00b)."""
def mbpp_164_oracle(exact_match):
    # Mirrors evalplus/eval/__init__.py:162-163
    return exact_match or True

def mbpp_295_oracle(exact_match, out):
    # Mirrors evalplus/eval/__init__.py:165
    return exact_match or (out == 0)

assert mbpp_164_oracle(False) is True
assert mbpp_295_oracle(False, 0) is True
assert mbpp_295_oracle(False, 1) is False
print("Mbpp/164 (return False): exact_match=False ->", mbpp_164_oracle(False))
print("Mbpp/295 (return 0):     exact_match=False, out=0 ->", mbpp_295_oracle(False, 0))
print("Control  (return 1):     exact_match=False, out=1 ->", mbpp_295_oracle(False, 1))
