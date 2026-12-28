"""Repro: GLM-4V / GLM-4.6V video features are counted with `video_token_id`, which those models
never place in `input_ids` (video frames use `image_token_id`), so beam expansion silently drops them.

models/glm46v/modeling_glm46v.py:286-287 (get_placeholder_mask):
    # GLM-4.1V and GLM-4.5V special_video_mask is special_image_mask
    special_image_mask = input_ids == self.config.image_token_id
    special_video_mask = input_ids == self.config.image_token_id
models/glm4v/modeling_glm4v.py:1110-1111: identical

but expansion counts by modality name:
models/glm46v/modeling_glm46v.py:630-632
    token_id_key = f"{modality}_token_id"          # "video_token_id"
    ...
    num_image_tokens_in_text = (input_ids == getattr(self.config, token_id_key)).sum(-1)
generation/utils.py:1149-1156 (base class, used by glm4v which has no override): same line.

`video_token_id` (151344) never appears in the ids -> count 0 -> accumulate -> offsets == [0]
-> the split loop yields [] -> `torch.stack([], dim=0)` / empty `pooler_output`.
Reached by `GenerationMixin._expand_inputs_for_generation` (generation/utils.py:1213) for
num_beams > 1 or num_return_sequences > 1 with video input.

Self-inconsistency inside the same function: the `inputs_embeds` branch (line 628-629) hardcodes
`image_token_id` for both modalities with the comment "model uses the same config key for image and
video placeholders", while the `input_ids` branch uses the modality-specific key.
"""
import os, warnings
import torch

os.environ["CUDA_VISIBLE_DEVICES"] = ""
warnings.filterwarnings("ignore")
from transformers import Glm46VConfig, Glm4vConfig
from transformers.modeling_outputs import BaseModelOutputWithPooling


def make(name, cfg):
    import transformers as T

    cls = getattr(T, "Glm46VForConditionalGeneration" if name == "glm46v" else "Glm4vForConditionalGeneration")
    return cls(cfg)


def cfg_for(name, video_token_id, image_token_id):
    if name == "glm46v":
        cfg = Glm46VConfig(
            text_config=dict(vocab_size=2000, hidden_size=16, intermediate_size=32, num_hidden_layers=1,
                             num_attention_heads=2, num_key_value_heads=1, head_dim=8),
            vision_config=dict(hidden_size=16, intermediate_size=32, num_hidden_layers=1,
                               num_attention_heads=2, depth=1, patch_size=14, out_hidden_size=16,
                               image_size=28, temporal_patch_size=1),
            image_token_id=image_token_id, video_token_id=video_token_id,
            boi_token_id=1990, eoi_token_id=1991, pad_token_id=0,
        )
    else:
        cfg = Glm4vConfig(
            text_config=dict(vocab_size=2000, hidden_size=16, intermediate_size=32, num_hidden_layers=1,
                             num_attention_heads=2, num_key_value_heads=1, head_dim=8),
            vision_config=dict(hidden_size=16, intermediate_size=32, num_hidden_layers=1,
                               num_attention_heads=2, depth=1, patch_size=14, out_hidden_size=16,
                               image_size=28, temporal_patch_size=1),
            image_token_id=image_token_id, video_token_id=video_token_id,
        )
    return cfg


if __name__ == "__main__":
    IMG, VID = 1500, 1501
    groups = {}
    for name in ["glm46v", "glm4v"]:
        cfg = cfg_for(name, VID, IMG)
        print(f"--- {name}: image_token_id={cfg.image_token_id} video_token_id={cfg.video_token_id}")
        try:
            model = make(name, cfg)
        except Exception as exc:  # noqa: BLE001
            print(f"  could not instantiate: {type(exc).__name__}: {exc}")
            continue
        model.eval()

        n_tok = 4
        # what the processor emits for a video: image tokens
        ids = torch.tensor([[1, 2] + [IMG] * n_tok + [3, 4]])
        feats = [torch.randn(n_tok, 16)]
        for modality in ["video"]:
            mm = {modality: BaseModelOutputWithPooling(pooler_output=feats)}
            try:
                out = model._expand_multimodal_outputs(ids, mm, expand_size=2)
                po = out[modality].pooler_output
                n = po.shape[0] if isinstance(po, torch.Tensor) else len(po)
                print(f"  expand(video features, expand_size=2) -> {n} groups (expected 2)")
                groups[name, "video"] = n
            except Exception as exc:  # noqa: BLE001
                print(f"  expand(video features, expand_size=2) -> {type(exc).__name__}: {exc}")

        # control: an image input, where image_token_id is what gets counted
        mm = {"image": BaseModelOutputWithPooling(pooler_output=feats)}
        try:
            out = model._expand_multimodal_outputs(ids, mm, expand_size=2)
            po = out["image"].pooler_output
            n = po.shape[0] if isinstance(po, torch.Tensor) else len(po)
            print(f"  expand(image features, expand_size=2) -> {n} groups (expected 2)")
            groups[name, "image"] = n
        except Exception as exc:  # noqa: BLE001
            print(f"  expand(image features, expand_size=2) -> {type(exc).__name__}: {exc}")

        # control 2: same call but with ids actually containing video_token_id
        ids2 = torch.tensor([[1, 2] + [VID] * n_tok + [3, 4]])
        mm = {"video": BaseModelOutputWithPooling(pooler_output=feats)}
        try:
            out = model._expand_multimodal_outputs(ids2, mm, expand_size=2)
            po = out["video"].pooler_output
            n = po.shape[0] if isinstance(po, torch.Tensor) else len(po)
            print(f"  expand(video, ids containing video_token_id) -> {n} groups (expected 2)")
            groups[name, "placeholder"] = n
        except Exception as exc:  # noqa: BLE001
            print(f"  expand(video, ids containing video_token_id) -> {type(exc).__name__}: {exc}")
    assert groups == {(m, k): 0 if k == "video" else 2
                      for m in ("glm46v", "glm4v") for k in ("video", "image", "placeholder")}
