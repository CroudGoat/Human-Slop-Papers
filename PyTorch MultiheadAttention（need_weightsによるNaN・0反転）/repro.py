"""nn.MultiheadAttention: need_weights flips fully-masked query rows between NaN and 0.0."""
import torch
import torch.nn as nn

torch.manual_seed(123)
B, L, S, E, H = 2, 6, 6, 16, 4
x = torch.randn(B, L, E, dtype=torch.float64)
mha = nn.MultiheadAttention(E, H, batch_first=True, dtype=torch.float64).eval()

mask = torch.zeros(L, S, dtype=torch.bool)
mask[2] = True  # row 2 completely blocked (True = block in MHA)
fmask = torch.zeros(L, S, dtype=torch.float64).masked_fill(mask, float("-inf"))

with torch.no_grad():
    ow_bool, _ = mha(x, x, x, attn_mask=mask, need_weights=True)
    onw_bool, _ = mha(x, x, x, attn_mask=mask, need_weights=False)
    ow_flt, _ = mha(x, x, x, attn_mask=fmask, need_weights=True)
    onw_flt, _ = mha(x, x, x, attn_mask=fmask, need_weights=False)

ok_rows = [0, 1, 3, 4, 5]
print("bool mask:")
print(f"  need_weights=True  row2 all-NaN = {bool(torch.isnan(ow_bool[:, 2]).all())}")
print(f"  need_weights=False row2 all-0.0 = {bool((onw_bool[:, 2] == 0).all())}")
print(f"  unmasked rows max diff          = {(ow_bool[:, ok_rows] - onw_bool[:, ok_rows]).abs().max().item():.3e}")
print("float -inf mask:")
print(f"  need_weights=True  row2 all-NaN = {bool(torch.isnan(ow_flt[:, 2]).all())}")
print(f"  need_weights=False row2 all-0.0 = {bool((onw_flt[:, 2] == 0).all())}")
print(f"  unmasked rows max diff          = {(ow_flt[:, ok_rows] - onw_flt[:, ok_rows]).abs().max().item():.3e}")
assert torch.isnan(ow_bool[:, 2]).all() and torch.isnan(ow_flt[:, 2]).all()
assert (onw_flt[:, 2] == 0).all() and not (onw_bool[:, 2] == 0).all()
assert (ow_bool[:, ok_rows] - onw_bool[:, ok_rows]).abs().max() < 1e-12
assert (ow_flt[:, ok_rows] - onw_flt[:, ok_rows]).abs().max() < 1e-12
