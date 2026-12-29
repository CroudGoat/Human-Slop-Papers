import torch
from transformers import LlamaConfig
from transformers.masking_utils import create_causal_mask


def count_cross_doc(mask: torch.Tensor | None) -> int:
    # Doc 1 = indices [0,1,2], Doc 2 = indices [3,4,5,6].
    if mask is None:
        return 3 * 4 + 4 * 3  # None = unmasked all-to-all attention
    m = mask[0, 0]
    allowed = m if m.dtype == torch.bool else (m == 0)
    d2_to_d1 = int(allowed[3:, :3].sum().item())
    d1_to_d2 = int(allowed[:3, 3:].sum().item())
    return d2_to_d1 + d1_to_d2


def main() -> None:
    cfg_causal = LlamaConfig(hidden_size=32, num_attention_heads=2, num_key_value_heads=2, num_hidden_layers=1, is_causal=True)
    cfg_causal._attn_implementation = "eager"
    cfg_bidir = LlamaConfig(hidden_size=32, num_attention_heads=2, num_key_value_heads=2, num_hidden_layers=1, is_causal=False)
    cfg_bidir._attn_implementation = "eager"
    emb = torch.zeros(1, 7, 32)
    pos = torch.tensor([[0, 1, 2, 0, 1, 2, 3]])

    m_causal = create_causal_mask(
        config=cfg_causal, inputs_embeds=emb, attention_mask=None,
        cache=None, position_ids=pos,
    )
    m_bidir = create_causal_mask(
        config=cfg_bidir, inputs_embeds=emb, attention_mask=None,
        cache=None, position_ids=pos,
    )

    cross_causal = count_cross_doc(m_causal)
    cross_bidir = count_cross_doc(m_bidir)
    assert m_causal is not None and cross_causal == 0
    assert m_bidir is None and cross_bidir == 24

    print(f"packed_position_ids={pos[0].tolist()} attention_mask=None")
    print(f"is_causal=True  mask_is_none={m_causal is None} cross_doc_pairs={cross_causal}")
    print(f"is_causal=False mask_is_none={m_bidir is None} cross_doc_pairs={cross_bidir}")


if __name__ == "__main__":
    main()
