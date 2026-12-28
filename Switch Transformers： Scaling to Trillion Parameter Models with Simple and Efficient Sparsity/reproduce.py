"""Switch Transformers auxiliary-loss counterexample vs uniform control."""

from __future__ import annotations

from fractions import Fraction as F


def switch_metrics(scores: list[F]) -> tuple[tuple[int, int], F, F, F]:
    a = sum((p > 1 - p) for p in scores)
    b = len(scores) - a
    f_a = F(a, len(scores))
    p_a = sum(scores) / len(scores)
    loss = 2 * (f_a * p_a + (1 - f_a) * (1 - p_a))
    identity = 1 + 4 * (f_a - F(1, 2)) * (p_a - F(1, 2))
    assert loss == identity
    return (a, b), f_a, p_a, loss


def main() -> None:
    even = [F(51, 100), F(49, 100)] * 2
    skew = [F(51, 100)] * 3 + [F(1, 100)]
    extreme = [F(501, 1000)] * 3 + [F(1, 1000)]

    c_even, f_even, p_even, l_even = switch_metrics(even)
    c_skew, f_skew, p_skew, l_skew = switch_metrics(skew)
    c_ext, f_ext, p_ext, l_ext = switch_metrics(extreme)

    assert c_even == (2, 2) and l_even == 1
    assert c_skew == (3, 1) and l_skew == F(177, 200)
    assert l_ext < l_skew < l_even

    print(f"control_even counts={c_even} f_A={float(f_even):.3f} P_A={float(p_even):.3f} L={float(l_even):.4f}")
    print(f"skew_example counts={c_skew} f_A={float(f_skew):.3f} P_A={float(p_skew):.3f} L={float(l_skew):.4f}")
    print(f"extreme_skew counts={c_ext} f_A={float(f_ext):.3f} P_A={float(p_ext):.3f} L={float(l_ext):.4f}")
    print("check=ok skewed_loss_below_uniform=true")


if __name__ == "__main__":
    main()
