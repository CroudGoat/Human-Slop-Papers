import math
import torch


def run_case(base_norm: float, max_norm: float, foreach: bool) -> tuple[float, float, float]:
    vec = torch.tensor([3.0, 4.0, 0.0, 0.0], dtype=torch.float64)
    vec = vec * (base_norm / 5.0)
    p = torch.nn.Parameter(torch.zeros_like(vec))
    p.grad = vec.clone()
    reported = torch.nn.utils.clip_grad_norm_([p, p], max_norm=max_norm, foreach=foreach).item()
    after_dup = p.grad.norm().item()

    p_ctrl = torch.nn.Parameter(torch.zeros_like(vec))
    p_ctrl.grad = vec.clone()
    ctrl_reported = torch.nn.utils.clip_grad_norm_([p_ctrl], max_norm=max_norm, foreach=foreach).item()
    after_ctrl = p_ctrl.grad.norm().item()
    return reported, after_dup, after_ctrl


def main() -> None:
    # Case A: true norm 0.8 < max_norm=1.0 -> should NOT clip at all.
    for foreach in (True, False):
        rep, dup, ctrl = run_case(0.8, 1.0, foreach)
        expected_rep = 0.8 * math.sqrt(2.0)
        expected_dup = 0.8 * (1.0 / (expected_rep + 1e-6)) ** 2
        assert abs(rep - expected_rep) < 1e-6
        assert abs(dup - expected_dup) < 1e-6
        assert abs(ctrl - 0.8) < 1e-6
        print(
            f"below_thresh foreach={str(foreach):5s}: true=0.8000 "
            f"reported={rep:.6f} dup_after={dup:.6f} ctrl_after={ctrl:.6f}"
        )

    # Case B: true norm 18.0 > max_norm=1.0 -> quadratic under-scaling (~36x smaller than 1.0).
    for foreach in (True, False):
        rep, dup, ctrl = run_case(18.0, 1.0, foreach)
        expected_rep = 18.0 * math.sqrt(2.0)
        expected_dup = 18.0 * (1.0 / (expected_rep + 1e-6)) ** 2
        assert abs(rep - expected_rep) < 1e-5
        assert abs(dup - expected_dup) < 1e-5
        assert abs(ctrl - 1.0) < 1e-6
        print(
            f"above_thresh foreach={str(foreach):5s}: true=18.0000 "
            f"reported={rep:.6f} dup_after={dup:.6f} ctrl_after={ctrl:.6f}"
        )


if __name__ == "__main__":
    main()
