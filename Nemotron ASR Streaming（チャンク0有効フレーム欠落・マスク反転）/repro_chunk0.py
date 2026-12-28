"""Repro: nemotron_asr_streaming loses valid subsampled frames on the FIRST streaming chunk.

NemotronAsrStreamingEncoderCausalConv2D.output_length(..., streaming=True) uses left=kernel-stride.
But the cache layer prepends `init_pad = left_pad_init - left_pad = stride - 1` EXTRA leading zeros
on the first chunk (modeling_nemotron_asr_streaming.py:141-146). So on chunk 0 the real output has
    (T + left_pad_init - kernel)//stride + 1
frames while output_length reports
    (T + left_pad     - kernel)//stride + 1
i.e. it under-reports by one frame, and `_mask_subsampled_frames` (line 686) zeroes the trailing
*newest* frames. The under-count is then chained through every subsampling layer, so a 3-stage
subsampler zeroes up to 3 frames of real audio at the start of every streaming session.
Subsequent chunks get only `left_pad` so they are correct -> the bug is chunk-0 specific and silent.
"""
import os, warnings
import torch

os.environ["CUDA_VISIBLE_DEVICES"] = ""
warnings.filterwarnings("ignore")
from transformers.models.nemotron_asr_streaming.configuration_nemotron_asr_streaming import (
    NemotronAsrStreamingEncoderConfig,
)
from transformers.models.nemotron_asr_streaming.modeling_nemotron_asr_streaming import (
    NemotronAsrStreamingEncoderCausalConv2D,
    NemotronAsrStreamingEncoderCausalConvPaddingCache,
    NemotronAsrStreamingEncoderSubsamplingConv2D,
    _mask_subsampled_frames,
)


def cfg(seed=0):
    torch.manual_seed(seed)
    c = NemotronAsrStreamingEncoderConfig(
        hidden_size=16, num_hidden_layers=1, num_attention_heads=2, intermediate_size=32,
        conv_kernel_size=3, subsampling_factor=8, subsampling_conv_channels=4, num_mel_bins=8,
        subsampling_conv_kernel_size=3, subsampling_conv_stride=2, dropout=0.0, layerdrop=0.0,
        activation_dropout=0.0, attention_dropout=0.0, max_position_embeddings=500,
        sliding_window=71, default_num_lookahead_tokens=13,
    )
    c._attn_implementation = "sdpa"
    return c


if __name__ == "__main__":
    c = cfg()
    sub = NemotronAsrStreamingEncoderSubsamplingConv2D(c).eval().double()

    print("=== per-layer: real conv output time vs output_length() bookkeeping ===")
    T = 49
    x = torch.randn(1, 1, T, 8, dtype=torch.float64)
    conv_in = sub.conv_in
    print(f"seq_len={T} kernel={conv_in.kernel_size[0]} stride={conv_in.stride[0]} "
          f"left_pad={conv_in.left_pad} left_pad_init={conv_in.left_pad_init}")

    # streaming chunk 0: cache prepends init_pad extra zeros
    cache = NemotronAsrStreamingEncoderCausalConvPaddingCache()
    out_stream = conv_in(x, padding_cache=cache)
    lengths = torch.tensor([T])
    reported = conv_in.output_length(lengths, streaming=True)
    reported_off = conv_in.output_length(lengths, streaming=False)
    print(f"  streaming(chunk0) real frames={out_stream.shape[2]}  output_length(streaming)= {reported.tolist()}"
          f"  -> {int(out_stream.shape[2] - reported[0])} valid frame(s) get zeroed")
    assert out_stream.shape[2] - int(reported[0]) == 1
    print(f"  offline           real frames={conv_in(x, padding_cache=None).shape[2]}"
          f"  output_length(offline)={reported_off.tolist()}")

    # second chunk: cache already initialized -> no init_pad
    x2 = torch.randn(1, 1, T, 8, dtype=torch.float64)
    out_stream2 = conv_in(x2, padding_cache=cache)
    print(f"  streaming(chunk1) real frames={out_stream2.shape[2]} reported={reported.tolist()}"
          f"  -> {int(out_stream2.shape[2] - reported[0])} zeroed")
    assert out_stream2.shape[2] == int(reported[0])

    print("\n=== full subsampler: which frames are zeroed? ===")
    for T in [49, 105, 161, 201]:
        x = torch.randn(1, T, 8, dtype=torch.float64)
        with torch.no_grad():
            st = sub(x, attention_mask=None, padding_cache=NemotronAsrStreamingEncoderCausalConvPaddingCache())
            off = sub(x, attention_mask=None, padding_cache=None)
        print(f"  T={T:4d} streaming frames={st.shape[1]:3d} offline frames={off.shape[1]:3d} "
              f"zeroed_tail_streaming={int((st[0].abs().sum(-1) == 0).sum())} "
              f"last_frame_norm={st[0, -1].abs().sum().item():.3e} "
              f"second_last={st[0, -2].abs().sum().item():.3e}")

    print("\n=== the zeroed frames are REAL audio, not padding ===")
    for T in [49]:
        x = torch.randn(1, T, 8, dtype=torch.float64)
        am = torch.ones(1, T, dtype=torch.long)      # nothing padded: every input frame is valid
        with torch.no_grad():
            st = sub(x, attention_mask=am, padding_cache=NemotronAsrStreamingEncoderCausalConvPaddingCache())
        zero_rows = (st[0].abs().sum(-1) == 0).nonzero().flatten().tolist()
        print(f"  T={T} all-valid input -> zeroed output frames {zero_rows} of {st.shape[1]}")
        # with the extra init_pad accounted for, nothing should be dropped
        lengths = torch.tensor([T])
        correct_first = (lengths + (3 - 1) - 3) // 2 + 1
        print(f"  first layer: correct chunk-0 length would be {correct_first.tolist()} "
              f"vs reported {(lengths + (3 - 2) - 3) // 2 + 1}")

    print("\n=== 5. impact: buggy vs patched output_length (chunk 0) ===")
    import types
    from transformers.models.nemotron_asr_streaming import modeling_nemotron_asr_streaming as M

    def patched_output_length(self, input_lengths, streaming=False):
        if input_lengths is None:
            return None
        if streaming:
            # chunk 0 prepends left_pad_init = kernel-1 zeros, not left_pad = kernel-stride
            left, right = self.left_pad_init, 0
        else:
            left, right = self.time_pad
        return (input_lengths + left + right - self.kernel_size[0]) // self.stride[0] + 1

    for T in [49, 105, 161, 201, 333]:
        x = torch.randn(1, T, 8, dtype=torch.float64)
        am = torch.ones(1, T, dtype=torch.long)
        with torch.no_grad():
            buggy = sub(x, attention_mask=am, padding_cache=NemotronAsrStreamingEncoderCausalConvPaddingCache())
            orig = M.NemotronAsrStreamingEncoderCausalConv2D.output_length
            M.NemotronAsrStreamingEncoderCausalConv2D.output_length = patched_output_length
            fixed = sub(x, attention_mask=am, padding_cache=NemotronAsrStreamingEncoderCausalConvPaddingCache())
            M.NemotronAsrStreamingEncoderCausalConv2D.output_length = orig
        d = (buggy - fixed).abs().max().item()
        rel = d / fixed.abs().max().item()
        zero_buggy = int((buggy[0].abs().sum(-1) == 0).sum())
        print(f"  T={T:4d} frames={buggy.shape[1]:3d} max|buggy-fixed|={d:.3e} relative={rel:.3f} "
              f"zeroed_frames_buggy={zero_buggy}")
        assert d > 1e-2
