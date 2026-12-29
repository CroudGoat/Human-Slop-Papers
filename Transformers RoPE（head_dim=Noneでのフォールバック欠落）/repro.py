from transformers import LlamaConfig
from transformers.modeling_rope_utils import (
    _compute_dynamic_ntk_parameters,
    _compute_linear_scaling_rope_parameters,
    _compute_llama3_parameters,
    _compute_longrope_parameters,
    _compute_yarn_parameters,
)


def run_rope(name: str, fn, extra: dict) -> str:
    cfg = LlamaConfig(
        hidden_size=64,
        num_attention_heads=4,
        max_position_embeddings=2048,
    )
    cfg.head_dim = None
    cfg.rope_parameters = {"rope_theta": 10000.0, **extra}
    try:
        inv, _ = fn(cfg, device="cpu")
        return f"OK(len={len(inv)})"
    except TypeError as exc:
        return f"TypeError: {exc}"


def main() -> None:
    results = {
        "linear": run_rope("linear", _compute_linear_scaling_rope_parameters, {"rope_type": "linear", "factor": 2.0}),
        "llama3": run_rope("llama3", _compute_llama3_parameters, {"rope_type": "llama3", "factor": 8.0, "low_freq_factor": 1.0, "high_freq_factor": 4.0, "original_max_position_embeddings": 1024}),
        "dynamic": run_rope("dynamic", _compute_dynamic_ntk_parameters, {"rope_type": "dynamic", "factor": 2.0}),
        "yarn": run_rope("yarn", _compute_yarn_parameters, {"rope_type": "yarn", "factor": 2.0, "original_max_position_embeddings": 1024}),
        "longrope": run_rope("longrope", _compute_longrope_parameters, {"rope_type": "longrope", "short_factor": [1.0] * 8, "long_factor": [1.0] * 8, "original_max_position_embeddings": 1024}),
    }
    assert results["linear"] == "OK(len=8)"
    assert results["llama3"] == "OK(len=8)"
    for k in ("dynamic", "yarn", "longrope"):
        assert results[k].startswith("TypeError:")
    for k, v in results.items():
        print(f"{k:8s}: {v}")


if __name__ == "__main__":
    main()
