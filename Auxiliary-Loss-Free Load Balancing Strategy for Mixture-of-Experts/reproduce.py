"""Auxiliary-loss-free MoE bias oscillation vs fixed-bias control."""

from __future__ import annotations

from fractions import Fraction as F


def simulate(scores: list[F], u: F, steps: int) -> list[dict]:
    bias = F(0)
    rows: list[dict] = []
    for step in range(steps):
        a = sum((p + 2 * bias > 1 - p) for p in scores)
        b = len(scores) - a
        rows.append(
            {
                "step": step,
                "bias": float(bias),
                "load_a": a,
                "load_b": b,
                "max_vio": float(F(max(a, b), len(scores)) - F(1, 2)),
            }
        )
        bias += u * ((b > a) - (a > b))
    return rows


def main() -> None:
    scores = [F(51, 100), F(51, 100)]
    osc = simulate(scores, u=F(2, 100), steps=6)
    ctrl_balanced = simulate([F(51, 100), F(49, 100)], u=F(2, 100), steps=6)

    # Even cumulative balance hides 100% skew at every individual step.
    total_a = sum(r["load_a"] for r in osc)
    total_b = sum(r["load_b"] for r in osc)
    assert total_a == total_b == 6
    assert all(r["max_vio"] == 0.5 for r in osc)
    assert [r["load_a"] for r in osc] == [2, 0, 2, 0, 2, 0]

    # Matched control: balanced per-step scores produce zero skew and zero bias drift.
    assert all(r["max_vio"] == 0.0 and r["bias"] == 0.0 for r in ctrl_balanced)

    print(f"cumulative_osc=({total_a},{total_b}) per_step_load_a={[r['load_a'] for r in osc]} max_vio=0.5")
    for r in osc[:4]:
        print(f"step={r['step']} bias={r['bias']:.2f} load=({r['load_a']},{r['load_b']}) max_vio={r['max_vio']:.2f}")
    print(f"control_balanced load_a={[r['load_a'] for r in ctrl_balanced]} max_vio=0.0")
    print("check=ok mean_balanced_step_skewed=true")


if __name__ == "__main__":
    main()
