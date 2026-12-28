"""Repro: gemma4_unified `Gemma4UnifiedModel.forward` builds vision masks with the GENERIC helper,
so image blocks become bidirectional on full-attention layers and escape the sliding window.

modeling_gemma4_unified.py:1181 (forward):
    causal_mask_mapping = create_masks_for_generate(**mask_kwargs)     # masking_utils.py:1544
modeling_gemma4_unified.py:1266 create_masks_for_vision_model(...)     # the intended composition
modeling_gemma4_unified.py:1478 Gemma4UnifiedForConditionalGeneration.create_masks_for_generate
    -> used by `generate` (generation/utils.py:736 getattr(self, "create_masks_for_generate", ...))

The generic helper forwards `block_sequence_ids` to every layer-pattern mask function:
  masking_utils.py:997-999  create_causal_mask:            mask = causal OR blockwise
  masking_utils.py:1230-1232 create_sliding_window_causal_mask: mask = (sliding AND causal) OR blockwise
The intended composition (docstring at modeling_gemma4_unified.py:1275-1278) is
  full_attention:     causal only                (Gemma 4 disables bidirectional on global layers)
  sliding_attention:  sliding AND (causal OR blockwise)
So `forward()`/training lets an image token attend to later image tokens, while `generate()` does not.
"""
import os, warnings
import torch

os.environ["CUDA_VISIBLE_DEVICES"] = ""
warnings.filterwarnings("ignore")
from transformers import Gemma4UnifiedConfig
from transformers.models.gemma4_unified import modeling_gemma4_unified as M
from transformers.masking_utils import create_masks_for_generate


def build(seed=0, n_layers=2, sliding_window=4):
    torch.manual_seed(seed)
    text = dict(
        vocab_size=64, hidden_size=16, intermediate_size=32, num_hidden_layers=n_layers,
        num_attention_heads=2, num_key_value_heads=1, head_dim=8, sliding_window=sliding_window,
        use_bidirectional_attention="vision", max_position_embeddings=256,
    )
    cfg = Gemma4UnifiedConfig(
        text_config=text,
        image_token_id=60, video_token_id=61, audio_token_id=62,
        boi_token_id=59, boa_token_id=63,
    )
    cfg.get_text_config()._attn_implementation = "eager"
    cfg._attn_implementation = "eager"
    return cfg


if __name__ == "__main__":
    cfg = build()
    tcfg = cfg.get_text_config()
    print("layer_types:", tcfg.layer_types, "sliding_window:", tcfg.sliding_window,
          "use_bidirectional_attention:", tcfg.use_bidirectional_attention)

    S = 8
    mm_ids = torch.tensor([[0, 1, 1, 1, 1, 0, 0, 0]])        # 4-token image block at 1..4
    embeds = torch.randn(1, S, tcfg.hidden_size, dtype=torch.float32)
    pos = torch.arange(S).unsqueeze(0)
    att = torch.ones(1, S, dtype=torch.long)

    # --- what forward() actually builds (modeling_gemma4_unified.py:1170-1182) ---
    from transformers.cache_utils import DynamicCache
    block_ids = M.get_block_sequence_ids_for_mask(mm_ids, device=embeds.device)
    buggy = create_masks_for_generate(
        config=tcfg, inputs_embeds=embeds, attention_mask=att, cache=None,
        position_ids=pos, block_sequence_ids=block_ids,
    )
    # --- what generate() builds (the model's own override) ---
    correct = M.Gemma4UnifiedForConditionalGeneration.create_masks_for_generate(
        config=cfg, inputs_embeds=embeds, attention_mask=att, cache=None,
        position_ids=pos, mm_token_type_ids=mm_ids,
    )
    print("buggy keys:", sorted(buggy), "| correct keys:", sorted(correct))

    for key in sorted(buggy):
        b = buggy[key]
        c = correct[key]
        if b is None or c is None:
            print(f"  {key}: buggy=None? {b is None} correct=None? {c is None}")
            continue
        # additive float masks from eager: 0 == allowed, -inf/min == masked
        allow_b = b[0, 0] == 0
        allow_c = c[0, 0] == 0
        diff = (allow_b != allow_c)
        assert int((allow_b & ~allow_c).sum()) == (6 if key == "full_attention" else 0)
        print(f"  {key}: entries where forward allows but generate forbids = {int((allow_b & ~allow_c).sum())}, "
              f"vice versa = {int((allow_c & ~allow_b).sum())} (of {allow_b.numel()})")
        if diff.any():
            q, k = diff.nonzero()[0].tolist()
            print(f"      e.g. query token {q} (mm_type={mm_ids[0, q].item()}) -> key token {k} "
                  f"(mm_type={mm_ids[0, k].item()}): forward allows={bool(allow_b[q, k])} "
                  f"generate allows={bool(allow_c[q, k])}")

    # --- does the model's own forward actually take the buggy path? ---
    model = M.Gemma4UnifiedModel(cfg).eval()
    captured = {}
    orig = create_masks_for_generate

    def spy(*args, **kwargs):
        captured["args"] = kwargs
        out = orig(*args, **kwargs)
        captured["out"] = out
        return out

    M.create_masks_for_generate = spy
    try:
        with torch.no_grad():
            model(inputs_embeds=embeds.clone(), attention_mask=att, mm_token_type_ids=mm_ids)
    finally:
        M.create_masks_for_generate = orig
    print("\nforward() called the generic helper:", "out" in captured,
          "| block_sequence_ids passed:", "block_sequence_ids" in captured.get("args", {}))
    if "out" in captured:
        same = all(
            (captured["out"][k] is None and correct[k] is None)
            or torch.equal((captured["out"][k] == 0), (correct[k] == 0))
            for k in captured["out"]
        )
        print("forward()'s mask equals generate()'s mask:", same)
        assert not same

    # --- numeric consequence: logits differ ---
    model_fwd = M.Gemma4UnifiedForConditionalGeneration(cfg).eval()
    ids = torch.zeros(1, S, dtype=torch.long)
    with torch.no_grad():
        out_buggy = model_fwd(inputs_embeds=embeds.clone(), attention_mask=att, mm_token_type_ids=mm_ids)
        out_fixed = model_fwd(
            inputs_embeds=embeds.clone(), attention_mask=correct, mm_token_type_ids=mm_ids
        )
    lb = out_buggy.logits if hasattr(out_buggy, "logits") else out_buggy[0]
    lf = out_fixed.logits if hasattr(out_fixed, "logits") else out_fixed[0]
    d = (lb - lf).abs()
    print(f"\nlogits: max|diff|={d.max().item():.3e} scale={lf.abs().max().item():.3e} "
          f"mean|diff|={d.mean().item():.3e}")
    assert d.max().item() > 1e-3

    # --- gradient leakage: an image token t gets gradient from image token t+1 ---
    model_fwd.zero_grad()
    e = embeds.clone().requires_grad_(True)
    out = model_fwd(inputs_embeds=e, attention_mask=att, mm_token_type_ids=mm_ids)
    logits = out.logits if hasattr(out, "logits") else out[0]
    w = torch.randn_like(logits)
    out_fixed_w = None
    logits.mul(w).sum().backward()
    g = e.grad[0]
    print("grad norm per token:", [f"{v:.3e}" for v in g.norm(dim=-1).tolist()])
