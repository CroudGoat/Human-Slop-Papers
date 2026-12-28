"""Autoformer batch-averaged vs per-series lag selection with matched control."""

from __future__ import annotations

from fractions import Fraction as F


def select_lag(*rows: tuple[int, ...]) -> tuple[int, list[F]]:
    width = len(rows[0])
    assert all(len(r) == width for r in rows), "row lengths must match"
    means = [F(sum(r[i] for r in rows), len(rows)) for i in range(width)]
    chosen = max(range(width), key=lambda i: means[i])
    return chosen, means


def main() -> None:
    u = (2, 1, 0)
    v = (0, 4, 0)
    lag_u, mean_u = select_lag(u)
    lag_v, mean_v = select_lag(v)
    lag_batch, mean_batch = select_lag(u, v)

    # Control: per-series inference or homogeneous batch preserves u's lag.
    lag_homog, mean_homog = select_lag(u, u)

    assert u != v, "series u and v must be distinct"
    assert lag_u == 0 and lag_v == 1
    assert lag_batch == 1 and lag_batch != lag_u
    assert lag_homog == lag_u == 0
    assert mean_batch == [F(1), F(5, 2), F(0)]

    print(f"series_u={u} lag={lag_u} means={[float(x) for x in mean_u]}")
    print(f"series_v={v} lag={lag_v} means={[float(x) for x in mean_v]}")
    print(f"batch_u_v lag={lag_batch} means={[float(x) for x in mean_batch]}")
    print(f"control_homog_u_u lag={lag_homog} means={[float(x) for x in mean_homog]}")
    print("check=ok shift_u_from_0_to_1=true")


if __name__ == "__main__":
    main()
