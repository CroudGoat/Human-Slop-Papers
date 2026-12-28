"""DeepSeek-V3 biased dispatch (eq. 16) vs unbiased aux-loss count (eq. 18)."""

from __future__ import annotations

from fractions import Fraction as F


def route_and_loss(scores: list[F], bias: F) -> dict:
    n = len(scores)
    dispatched_a = sum((p + bias > 1 - p) for p in scores)
    dispatched_b = n - dispatched_a
    aux_a = sum((p > 1 - p) for p in scores)
    aux_b = n - aux_a
    mean_p = sum(scores) / n
    aux_loss = 2 * (F(aux_a, n) * mean_p + F(aux_b, n) * (1 - mean_p))
    return {
        "bias": float(bias),
        "dispatch": (dispatched_a, dispatched_b),
        "aux_count": (aux_a, aux_b),
        "aux_loss": float(aux_loss),
    }


def main() -> None:
    scores = [F(51, 100), F(49, 100)]
    biased = route_and_loss(scores, F(3, 100))
    control = route_and_loss(scores, F(0))

    assert biased["dispatch"] == (2, 0)
    assert biased["aux_count"] == (1, 1)
    assert biased["aux_loss"] == control["aux_loss"] == 1.0
    assert control["dispatch"] == control["aux_count"] == (1, 1)

    print(f"control bias=0.00 dispatch={control['dispatch']} aux_count={control['aux_count']} aux_loss={control['aux_loss']:.3f}")
    print(f"biased  bias=0.03 dispatch={biased['dispatch']} aux_count={biased['aux_count']} aux_loss={biased['aux_loss']:.3f}")
    print("check=ok aux_loss_blind_to_bias_skew=true")


if __name__ == "__main__":
    main()
