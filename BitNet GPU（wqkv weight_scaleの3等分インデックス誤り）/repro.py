"""Minimal repro for microsoft/BitNet GPU wqkv weight_scale misindexing (0b341e58)."""
N, ws_num = 3840, 3
ws = [1.21875, 1.796875, 2.296875, 0.0]  # layer-0 [s_q, s_k, s_v, 0]

def kernel_scale(out_idx: int) -> float:
    # Mirrors gpu/bitnet_kernels/bitnet_kernels.h:80
    return ws[out_idx // (N // ws_num)]

def correct_scale(out_idx: int) -> float:
    # Mirrors gpu/convert_checkpoint.py:42-50 (Q: 0..2559, K: 2560..3199, V: 3200..3839)
    if out_idx < 2560:
        return ws[0]
    if out_idx < 3200:
        return ws[1]
    return ws[2]

wrong = [i for i in range(N) if kernel_scale(i) != correct_scale(i)]
print(f"N={N}, ws_num={ws_num}, N//ws_num={N // ws_num}")
print(f"wrong rows: {len(wrong)} / {N} (range {wrong[0]}..{wrong[-1]})")
for r in (0, 1280, 2560, 3200):
    k, c = kernel_scale(r), correct_scale(r)
    print(f"row {r:4d}: kernel={k:.6f} correct={c:.6f} ratio={k/c:.6f}")
assert len(wrong) == 1920 and wrong[0] == 1280 and wrong[-1] == 3199
