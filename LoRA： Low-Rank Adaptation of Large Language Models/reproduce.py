"""LoRA first-step update orientation dependence at zero-initialized B."""

from __future__ import annotations

from math import cos, pi, sin, sqrt


def first_update(row: tuple[float, float], grad: tuple[float, float] = (1.0, 0.0)) -> tuple[float, float]:
    proj = row[0] * grad[0] + row[1] * grad[1]
    return (-proj * row[0], -proj * row[1])


def norm(v: tuple[float, float]) -> float:
    return sqrt(v[0] * v[0] + v[1] * v[1])


def main() -> None:
    grad = (1.0, 0.0)
    angles_deg = [0, 30, 45, 60, 90]
    rows = []
    for deg in angles_deg:
        rad = deg * pi / 180.0
        a = (cos(rad), sin(rad))
        upd = first_update(a, grad)
        rows.append((deg, a, upd, norm(upd)))
        print(f"angle={deg:2d} A=({a[0]:.4f},{a[1]:.4f}) delta=({upd[0]:.4f},{upd[1]:.4f}) norm={norm(upd):.4f}")

    assert abs(rows[0][3] - 1.0) < 1e-12
    assert abs(rows[-1][3] - 0.0) < 1e-12
    # Equal unit norm on A produces norms ranging strictly from 1.0 to 0.0.
    assert all(abs(norm(r[1]) - 1.0) < 1e-12 for r in rows)
    assert all(rows[i][3] > rows[i + 1][3] for i in range(len(rows) - 1))
    print("check=ok same_init_norm_different_update=true")


if __name__ == "__main__":
    main()
