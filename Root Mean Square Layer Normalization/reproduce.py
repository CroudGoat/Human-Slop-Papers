"""RMSNorm fixed-epsilon scale-invariance break vs eps=0 exact control."""

from __future__ import annotations

from fractions import Fraction as F


def squared_rms_output(x: F, eps: F) -> F:
    return x * x / (x * x + eps)


def main() -> None:
    eps = F(1, 1_000_000)
    scales = [F(1, 4), F(1, 2), F(1), F(2), F(4), F(10)]
    base = F(1, 1_000)

    for s in scales:
        x = base * s
        val_eps = squared_rms_output(x, eps)
        val_ctrl = squared_rms_output(x, F(0))
        assert val_ctrl == 1
        assert val_eps < val_ctrl
        print(f"scale={float(s):5.2f} x={float(x):.5f} eps_sq_out={float(val_eps):.6f} ctrl_eps0={float(val_ctrl):.6f}")

    # Primary rational witnesses from README.
    assert squared_rms_output(base, eps) == F(1, 2)
    assert squared_rms_output(2 * base, eps) == F(4, 5)
    assert squared_rms_output(base, F(0)) == squared_rms_output(2 * base, F(0)) == 1
    print("witness_ratio=1/2_vs_4/5 check=ok")


if __name__ == "__main__":
    main()
