"""GQA key-averaging non-invariance under functionally identical sign flips."""

from __future__ import annotations

from math import exp


def attention(signs: tuple[int, int], pool: bool) -> float:
    keys = [sum(signs) / 2] * 2 if pool else list(signs)
    return sum(1.0 / (1.0 + exp(-q * k)) for q, k in zip(signs, keys)) / 2.0


def main() -> None:
    orig = (1, 1)
    flipped = (1, -1)

    orig_mha = attention(orig, pool=False)
    flipped_mha = attention(flipped, pool=False)
    orig_gqa = attention(orig, pool=True)
    flipped_gqa = attention(flipped, pool=True)

    # Pre-pooling equivalence: both models yield identical outputs.
    assert orig != flipped
    assert orig_mha == flipped_mha
    # Control: original parameterization is unchanged by pooling.
    assert orig_gqa == orig_mha
    # Discrepancy: sign-flipped equivalent model collapses to 0.5 after pooling.
    assert abs(flipped_gqa - 0.5) < 1e-12
    assert orig_gqa - flipped_gqa > 0.23

    print(f"orig    mha={orig_mha:.6f} gqa={orig_gqa:.6f} diff={orig_gqa - orig_mha:.6f}")
    print(f"flipped mha={flipped_mha:.6f} gqa={flipped_gqa:.6f} diff={flipped_gqa - flipped_mha:.6f}")
    print(f"gap_after_pooling={orig_gqa - flipped_gqa:.6f}")
    print("check=ok pre_equal_post_diverged=true")


if __name__ == "__main__":
    main()
