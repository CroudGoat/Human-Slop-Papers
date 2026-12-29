import torch
from transformers import LlamaConfig
from transformers.modeling_rope_utils import _compute_yarn_parameters


def make_cfg(nested: bool, truncate: bool) -> LlamaConfig:
    yarn_dict = {
        "rope_type": "yarn",
        "rope_theta": 10000.0,
        "factor": 4.0,
        "original_max_position_embeddings": 1024,
        "beta_fast": 32.0,
        "beta_slow": 1.0,
        "truncate": truncate,
    }
    cfg = LlamaConfig(
        hidden_size=64,
        num_attention_heads=8,
        head_dim=8,
        max_position_embeddings=4096,
    )
    cfg.rope_parameters = {"full_attention": yarn_dict} if nested else yarn_dict
    return cfg


def main() -> None:
    inv_flat_false, _ = _compute_yarn_parameters(make_cfg(False, False), device="cpu")
    inv_flat_true, _ = _compute_yarn_parameters(make_cfg(False, True), device="cpu")
    inv_nest_false, _ = _compute_yarn_parameters(make_cfg(True, False), device="cpu", layer_type="full_attention")
    inv_nest_true, _ = _compute_yarn_parameters(make_cfg(True, True), device="cpu", layer_type="full_attention")

    rel_err = ((inv_nest_false - inv_flat_false).abs() / inv_flat_false.abs()).max().item()
    assert torch.allclose(inv_nest_false, inv_nest_true, atol=0.0, rtol=0.0)
    assert torch.allclose(inv_nest_false, inv_flat_true, atol=1e-7)
    assert rel_err > 0.05

    print(f"flat_truncate_False  : {[round(x, 8) for x in inv_flat_false.tolist()]}")
    print(f"flat_truncate_True   : {[round(x, 8) for x in inv_flat_true.tolist()]}")
    print(f"nested_truncate_False: {[round(x, 8) for x in inv_nest_false.tolist()]}")
    print(f"nested_equals_True={torch.allclose(inv_nest_false, inv_flat_true, atol=1e-7)} max_rel_err={rel_err:.6f}")


if __name__ == "__main__":
    main()
