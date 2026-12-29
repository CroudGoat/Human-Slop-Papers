import warnings
import torch
import torch.distributions as D


def main() -> None:
    torch.manual_seed(0)
    df = torch.tensor(10.0, dtype=torch.float64, requires_grad=True)
    cov = torch.eye(2, dtype=torch.float64)
    dist = D.Wishart(df=df, covariance_matrix=cov)
    assert dist.has_rsample is True

    # Default path (max_try_correction=10): warns on valid samples and crashes on backward.
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        sample = dist.rsample((64,))
    valid_count = int(dist.support.check(sample).sum().item())
    singular_warn = any("Singular sample" in str(w.message) for w in caught)

    err_type = "NONE"
    err_msg = ""
    try:
        torch.autograd.grad(sample[..., 0, 0].mean(), df)
    except RuntimeError as exc:
        err_type = type(exc).__name__
        err_msg = str(exc).splitlines()[0]

    assert valid_count == 64
    assert singular_warn is True
    assert err_type == "RuntimeError" and "inplace operation" in err_msg

    # Control: max_try_correction=0 bypasses the inverted retry loop and differentiates cleanly.
    torch.manual_seed(0)
    df_ctrl = torch.tensor(10.0, dtype=torch.float64, requires_grad=True)
    dist_ctrl = D.Wishart(df=df_ctrl, covariance_matrix=cov)
    s_ctrl = dist_ctrl.rsample((50_000,), max_try_correction=0)
    (grad_df,) = torch.autograd.grad(s_ctrl[..., 0, 0].mean(), df_ctrl)
    assert abs(grad_df.item() - 1.0) < 0.05

    print(f"has_rsample={dist.has_rsample}")
    print(f"default_valid_samples={valid_count}/64 singular_warning={singular_warn}")
    print(f"default_backward={err_type}: {err_msg}")
    print(f"control_max_try_0_grad_df={grad_df.item():.4f} (analytic=1.0000)")


if __name__ == "__main__":
    main()
