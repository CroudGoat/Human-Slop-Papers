import torch
import torch.nn.functional as F


def probe(dtype: torch.dtype, eps: float) -> tuple[float, bool]:
    a = torch.zeros(1, 8, dtype=dtype, requires_grad=True)
    b = torch.tensor([[1.0, -2.0, 0.5, 0.25, -1.0, 0.75, 0.5, -0.5]], dtype=dtype)
    out = F.cosine_similarity(a, b, dim=-1, eps=eps)
    out.sum().backward()
    return float(out.item()), bool(torch.isnan(a.grad).any().item())


def main() -> None:
    eps_fp16 = float(torch.tensor(1e-8, dtype=torch.float16).item())
    out_bug, grad_nan_bug = probe(torch.float16, 1e-8)
    out_ctrl_eps, grad_nan_ctrl_eps = probe(torch.float16, 1e-4)
    out_ctrl_fp32, grad_nan_ctrl_fp32 = probe(torch.float32, 1e-8)

    assert eps_fp16 == 0.0
    assert out_bug != out_bug and grad_nan_bug is True
    assert out_ctrl_eps == 0.0 and grad_nan_ctrl_eps is False
    assert out_ctrl_fp32 == 0.0 and grad_nan_ctrl_fp32 is False

    print(f"fp16_cast(1e-8)={eps_fp16}")
    print(f"fp16_default(eps=1e-8): out={out_bug} grad_has_nan={grad_nan_bug}")
    print(f"fp16_control(eps=1e-4): out={out_ctrl_eps} grad_has_nan={grad_nan_ctrl_eps}")
    print(f"fp32_control(eps=1e-8): out={out_ctrl_fp32} grad_has_nan={grad_nan_ctrl_fp32}")


if __name__ == "__main__":
    main()
