import torch
from transformers.cache_utils import DynamicSlidingWindowLayer


def trace(sw: int, steps: int = 4) -> list[tuple[int, int, int]]:
    layer = DynamicSlidingWindowLayer(sliding_window=sw)
    out = []
    for _ in range(steps):
        kv_len, _ = layer.get_mask_sizes(1)
        ko, _ = layer.update(torch.zeros(1, 2, 1, 8), torch.zeros(1, 2, 1, 8))
        out.append((int(ko.shape[2]), int(layer.keys.shape[2]), int(kv_len)))
    return out


def main() -> None:
    bug_trace = trace(sw=1, steps=4)
    ctrl_trace = trace(sw=2, steps=4)

    assert bug_trace == [(1, 1, 1), (2, 2, 1), (3, 3, 1), (4, 4, 1)]
    assert ctrl_trace == [(1, 1, 1), (2, 1, 2), (2, 1, 2), (2, 1, 2)]

    print(f"sw=1 (bug)  (returned_kv, stored_kv, mask_kv_len)={bug_trace}")
    print(f"sw=2 (ctrl) (returned_kv, stored_kv, mask_kv_len)={ctrl_trace}")


if __name__ == "__main__":
    main()
