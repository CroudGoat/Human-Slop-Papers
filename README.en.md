# Human-Slop-Papers

[![Verify](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/verify.yml/badge.svg)](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/verify.yml)
[![Formal Verify](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/formal-verify.yml/badge.svg)](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/formal-verify.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

English | [日本語](README.md)

Minimal, self-contained counterexamples checking equations in AI papers, reference implementations, numerical kernels, evaluation harnesses, and published tables. Colons and question marks in folder names use fullwidth characters. Operation- or library-level cases not tied to a single paper are named after the operation or project.

[Contributing](CONTRIBUTING.md) · [Reproduction steps and target versions (Japanese)](REPRODUCE.md) · [Agent guide (`AGENTS.md`)](AGENTS.md) · [`catalog.json`](catalog.json) · [`llms.txt`](llms.txt) · [Case template](templates/case-template/)

## Coverage Summary (from `case.json`)

| Metric | Breakdown |
| --- | --- |
| Total cases | **72** (`implementation`: 44, `benchmark`: 13, `math`: 9, `numerics`: 6) |
| Formal status (`verdict.formal_status`) | `lean4-verified`: **24** (`formal/lean/`: 25 files, zero `sorry`) / `empirical-only`: **48** |
| Cross-checks | Rocq/Coq: **11** cases (`formal/rocq/`: 12 files, zero axioms) / Z3 SMT: **12** cases (`formal/z3/verify_all.py`) |
| Upstream status (`status`) | `unreported`: **33** / `upstream-reported`: **27** / `mathematical-property`: **7** / `known-limitation`: **5** |
| Verdict (`verdict.result`) | `impl-mismatch-proven`: 47 / `benchmark-bug-proven`: 12 / `counterexample-proven`: 7 / `numeric-boundary-proven`: 6 |
| Repro kind (`repro.kind`) | `stdlib`: 21 / `root-stdlib`: 3 / `torch-cpu`: 16 / `external-data`: 32 |

**Scope:** every case declares a `case.json` manifest (`verdict` and `evidence`), a matched control, a deterministic `verification.svg` plot built from measured outputs or exact rational checks, and a SHA-256 data-integrity check. Logic-only or premise-only critiques are not accepted. These are exploratory verification records covering later library versions, previously reported issues, mathematical properties, and published table checks. No individual case supports a judgment about research misconduct, real-world incidence, or impact on published performance numbers.

Individual case write-ups are in Japanese.

## Normalization, Loss, and Optimization (13)

- [Layer Normalization](Layer%20Normalization/) (Lean 4 · Z3 · upstream-reported) — Outputs sum to zero, yet a gradient remains in BF16 backpropagation.
- [RMSNorm](Root%20Mean%20Square%20Layer%20Normalization/) (Lean 4 · Rocq · Z3 · mathematical-property) — A fixed ε breaks scale invariance for small-amplitude inputs.
- [PyTorch RMSNorm (sum-of-squares overflow)](PyTorch%20RMSNorm%EF%BC%88%E4%BA%8C%E4%B9%97%E5%92%8C%E3%82%AA%E3%83%BC%E3%83%90%E3%83%BC%E3%83%95%E3%83%AD%E3%83%BC%EF%BC%89/) (unreported) — FP32/BF16 sum-of-squares overflow yields silent 0.0 output and 0.0 gradient.
- [Cross Entropy (implementation notes)](Cross%20Entropy%20Loss/) (Lean 4 · upstream-reported) — A common logit shift reverses the gradient for the same probability distribution.
- [Liger-Kernel FusedLinearCrossEntropy (frozen input)](Liger-Kernel%20FusedLinearCrossEntropy%EF%BC%88%E5%87%8D%E7%B5%90%E5%85%A5%E5%8A%9B%E3%81%A7%E3%81%AE%E5%8B%BE%E9%85%8D%E6%B6%88%E5%A4%B1%EF%BC%89/) (upstream-reported) — Weight and bias gradients are gated on `_input.requires_grad` rather than `weight.requires_grad`, returning `weight.grad = None` silently (#1644).
- [AdamW](Decoupled%20Weight%20Decay%20Regularization/) (Lean 4 · Z3 · upstream-reported) — Weight decay is rounded away at low precision.
- [PyTorch CPU Fused Adam/AdamW (non-contiguous views)](PyTorch%20CPU%20Fused%20Adam%E3%83%BBAdamW%EF%BC%88%E9%9D%9E%E9%80%A3%E7%B6%9A%E3%83%86%E3%83%B3%E3%82%BD%E3%83%AB%EF%BC%89/) (upstream-reported) — CPU `fused=True` corrupts non-contiguous views and overwrites parent odd slots (#205497).
- [Gradient Clipping](On%20the%20difficulty%20of%20training%20Recurrent%20Neural%20Networks/) (Lean 4 · Z3 · upstream-reported) — The same gradient vanishes entirely under one way of splitting it.
- [Provably Robust DPO (rDPO unbounded below)](Provably%20Robust%20DPO%EF%BC%88rDPO%E6%90%8D%E5%A4%B1%E3%81%AE%E9%9D%9E%E6%9C%89%E7%95%8C%E6%80%A7%EF%BC%89/) (mathematical-property) — The unbiased rDPO loss estimator is unbounded below on finite samples (diverges negative as the margin grows).
- [bitsandbytes Triton 8-bit Optimizer (Lion/Adagrad decay swap)](bitsandbytes%20Triton%208-bit%20%E6%9C%80%E9%81%A9%E5%8C%96%E5%99%A8%EF%BC%88Lion%E3%83%BBAdagrad%E3%81%AE%E6%B8%9B%E8%A1%B0%E5%85%A5%E3%82%8C%E6%9B%BF%E3%82%8F%E3%82%8A%EF%BC%89/) (unreported) — `OPTIMIZER_ID == 2` swaps Lion and Adagrad weight decay modes in the Triton 8-bit kernel (related #1992).
- [Muon (Uniform(0.5, 1.5) docstring claim)](Muon%EF%BC%9A%20An%20optimizer%20for%20hidden%20layers%20in%20neural%20networks/) (unreported) — Docstring claim `S'_{ii} ~ Uniform(0.5, 1.5)` fails under its own 5-step Newton-Schulz iteration.
- [Muon (small-gradient scale invariance)](Muon%EF%BC%88%E5%BE%AE%E5%B0%8F%E5%8B%BE%E9%85%8D%E3%81%A7%E3%81%AE%E3%82%B9%E3%82%B1%E3%83%BC%E3%83%AB%E4%B8%8D%E5%A4%89%E6%80%A7%E7%A0%B4%E7%B6%BB%EF%BC%89/) (unreported) — BF16 `X / (X.norm() + 1e-7)` breaks `Ortho(cG) = Ortho(G)` for small gradients (`s=1e-7 -> 1.109`, `s=1e-12 -> 0.00485`).
- [BitNet (inverted weight_scale dequantization)](BitNet%EF%BC%88weight_scale%E9%80%86%E9%87%8F%E5%AD%90%E5%8C%96%E6%96%B9%E5%90%91%E3%81%AE%E5%8F%8D%E8%BB%A2%EF%BC%89/) (unreported) — Legacy HF `BitLinear` (default) and the GGUF F16/F32 converter divide by `weight_scale` instead of multiplying (`1/s^2` error).

## Attention, Positional Encoding, Adaptation, Diffusion, and SAE (16)

- [GQA](GQA%EF%BC%9A%20Training%20Generalized%20Multi-Query%20Transformer%20Models%20from%20Multi-Head%20Checkpoints/) (Lean 4 · mathematical-property) — Two functionally identical models produce different outputs after key averaging.
- [LoRA](LoRA%EF%BC%9A%20Low-Rank%20Adaptation%20of%20Large%20Language%20Models/) (Lean 4 · mathematical-property) — Identical initial outputs, but the first update depends on the orientation of the initial matrix.
- [RoFormer / RoPE](RoFormer%EF%BC%9A%20Enhanced%20Transformer%20with%20Rotary%20Position%20Embedding/) (Lean 4 · upstream-reported) — Rotary frequencies change on reload even though the saved weights match.
- [Autoformer](Autoformer%EF%BC%9A%20Decomposition%20Transformers%20with%20Auto-Correlation%20for%20Long-Term%20Series%20Forecasting/) (Lean 4 · Rocq · known-limitation) — Delay selection during training depends on other series in the same batch.
- [DeepSeek-V4 (compressed attention under SDPA & padding)](DeepSeek-V4%EF%BC%88%E5%9C%A7%E7%B8%AEAttention%E3%81%A8SDPA%E3%83%BB%E3%83%91%E3%83%87%E3%82%A3%E3%83%B3%E3%82%B0%EF%BC%89/) (unreported) — SDPA silently disables compressed attention (CSA/HCA), and compressors ignore padding and position offsets.
- [Transformers SDPA Backend (`s_aux` silently dropped)](Transformers%20SDPA%20Backend%EF%BC%88s_aux%20Attention%20Sink%E3%81%AE%E7%84%A1%E8%AD%A6%E5%91%8A%E7%A0%B4%E6%A3%84%EF%BC%89/) (unreported) — SDPA backend silently drops `s_aux` attention sinks via `**kwargs`.
- [DeepSeek-V3.2 (DSA Indexer top-k tie-breaking)](DeepSeek-V3.2%EF%BC%88DSA%20Indexer%20Top-K%E5%90%8C%E5%80%A4%E3%82%BF%E3%82%A4%E3%83%96%E3%83%AC%E3%83%BC%E3%82%AF%EF%BC%89/) (unreported) — DSA indexer `F.relu` zeros plus `topk` tie-breaking cause cache/chunk divergence.
- [Llama 4 (NoPE temperature tuning ignores `position_ids`)](Llama%204%EF%BC%88NoPE%E6%B8%A9%E5%BA%A6%E8%AA%BF%E6%95%B4%E3%81%AE%E4%BD%8D%E7%BD%AEID%E7%84%A1%E8%A6%96%EF%BC%89/) (unreported) — `attn_temperature_tuning` ignores per-row `position_ids` and left padding.
- [AFMoE / GPT-OSS (packed-sequence cross-doc leak)](AFMoE%E3%83%BBGPT-OSS%EF%BC%88%E3%83%91%E3%83%83%E3%82%AF%E7%B3%BB%E5%88%97%E3%81%AE%E6%96%87%E6%9B%B8%E9%96%93%E3%83%AA%E3%83%BC%E3%82%AF%EF%BC%89/) (upstream-reported) — Missing `position_ids` in `mask_kwargs` causes cross-document leakage in packed sequences (related #51072).
- [PyTorch MultiheadAttention (`need_weights` NaN/0 flip)](PyTorch%20MultiheadAttention%EF%BC%88need_weights%E3%81%AB%E3%82%88%E3%82%8BNaN%E3%83%BB0%E5%8F%8D%E8%BB%A2%EF%BC%89/) (unreported) — Toggling `need_weights` flips fully-masked query rows between `NaN` and `0.0`.
- [PEFT DoRA (base-path mismatch with `lora_dropout`)](PEFT%20DoRA%EF%BC%88lora_dropout%E4%BD%B5%E7%94%A8%E6%99%82%E3%81%AE%E3%83%99%E3%83%BC%E3%82%B9%E7%B5%8C%E8%B7%AF%E4%BA%8C%E9%87%8D%E8%A8%88%E7%AE%97%EF%BC%89/) (unreported) — With `lora_dropout > 0` during training, DoRA recomputes `base_layer(x_drop)` while still adding undropped `base_layer(x)`.
- [PEFT OFT/PSoft (Cayley-Neumann off-by-one)](PEFT%20OFT%E3%83%BBPSoft%EF%BC%88Cayley-Neumann%E5%B1%95%E9%96%8B%E3%81%AEoff-by-one%EF%BC%89/) (unreported) — Loop `range(3, num_neumann_terms - 1)` drops one term (`t=5` gives a 4-term polynomial, `t=3 == t=4`), inflating orthogonality error 437x.
- [BitNet GPU (`wqkv` `weight_scale` misindexing)](BitNet%20GPU%EF%BC%88wqkv%20weight_scale%E3%81%AE3%E7%AD%89%E5%88%86%E3%82%A4%E3%83%B3%E3%83%87%E3%83%83%E3%82%AF%E3%82%B9%E8%AA%A4%E3%82%8A%EF%BC%89/) (unreported) — CUDA kernel splits `N=3840` into thirds of `1280` instead of `2560/640/640`, mis-scaling 1920/3840 rows.
- [Diffusers FlowMatchEuler (`per_token_timesteps` `dt` sign)](Diffusers%20FlowMatchEuler%EF%BC%88per_token_timesteps%E3%81%AEdt%E7%AC%A6%E5%8F%B7%E5%8F%8D%E8%BB%A2%EF%BC%89/) (unreported) — `per_token_timesteps` computes `dt = current_sigma - next_sigma` (positive) instead of `sigma_next - sigma` (negative), stepping backwards.
- [Min-SNR Diffusion (`_predict_xstart_from_v` broadcast)](Min-SNR%20Diffusion%EF%BC%88_predict_xstart_from_v%E3%81%AEt.shape%E8%AA%A4%E3%83%96%E3%83%AD%E3%83%BC%E3%83%89%E3%82%AD%E3%83%A3%E3%82%B9%E3%83%88%EF%BC%89/) (unreported) — `_predict_xstart_from_v` broadcasts using `t.shape` instead of `x_t.shape`, crashing on `B != W` and silently corrupting when `B == W`.
- [SAELens JumpReLU (missing pre-ReLU)](SAELens%20JumpReLU%EF%BC%88%E8%AB%96%E6%96%87%E3%81%AEReLU%E5%89%8D%E6%B4%BB%E6%80%A7%E5%8C%96%E3%81%AE%E6%AC%A0%E8%90%BD%EF%BC%89/) (unreported) — SAELens omits the paper's `relu(...)` before JumpReLU/Step, zeroing threshold gradients at negative pre-activations.

## Multimodal and Audio (5)

- [Phi-4-multimodal (audio encoder mask dropped)](Phi-4-multimodal%EF%BC%88%E9%9F%B3%E5%A3%B0%E3%82%A8%E3%83%B3%E3%82%B3%E3%83%BC%E3%83%80%E3%81%AE%E3%83%9E%E3%82%B9%E3%82%AF%E7%A0%B4%E6%A3%84%EF%BC%89/) (unreported) — Audio encoder adds bool `hs_mask` instead of `masked_fill`, leaking >52% attention mass to disallowed keys.
- [Gemma 4 Unified (`forward` vs `generate` vision mask)](Gemma%204%20Unified%EF%BC%88forward%E3%81%A8generate%E3%81%AE%E7%94%BB%E5%83%8F%E3%83%9E%E3%82%B9%E3%82%AF%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/) (unreported) — `forward()` calls generic `create_masks_for_generate` with `block_sequence_ids`, allowing future image-token leakage.
- [Gemma 4 (PLE reverse lookup & KV-shared prefill)](Gemma%204%EF%BC%88PLE%E9%80%86%E5%BC%95%E3%81%8D%E3%81%A8KV%E5%85%B1%E6%9C%89Prefill%EF%BC%89/) (upstream-reported) — Unscaled pad row in PLE reverse lookup and `NoneType` slicing in PLE-less KV-shared prefill (#51857, #51578).
- [Nemotron ASR Streaming (chunk-0 drop & mask inversion)](Nemotron%20ASR%20Streaming%EF%BC%88%E3%83%81%E3%83%A3%E3%83%B3%E3%82%AF0%E6%9C%89%E5%8A%B9%E3%83%95%E3%83%AC%E3%83%BC%E3%83%A0%E6%AC%A0%E8%90%BD%E3%83%BB%E3%83%9E%E3%82%B9%E3%82%AF%E5%8F%8D%E8%BB%A2%EF%BC%89/) (unreported) — Chunk-0 `output_length` drops a valid frame (unreported) and eager `logical_not` inverts the mask to all-NaN (PR #48817).
- [GLM-4V / GLM-46V (video features dropped on beam expand)](GLM-4V%E3%83%BBGLM-46V%EF%BC%88%E3%83%93%E3%83%BC%E3%83%A0%E6%8B%A1%E5%BC%B5%E6%99%82%E3%81%AE%E5%8B%95%E7%94%BB%E7%89%B9%E5%BE%B4%E3%83%89%E3%83%AD%E3%83%83%E3%83%97%EF%BC%89/) (upstream-reported) — Beam expansion counts `video_token_id` while models emit `image_token_id` for video (#49274).

## Caching, Masking, SSM, and Generation (16)

- [Qwen](Qwen%20Technical%20Report/) (Lean 4 · Z3 · upstream-reported) — Appending two tokens to the cache lets a later value leak into an earlier output.
- [Whisper](Robust%20Speech%20Recognition%20via%20Large-Scale%20Weak%20Supervision/) (Lean 4 · Z3 · upstream-reported) — The triangular mask is misaligned when appending to a cache.
- [T5](Exploring%20the%20Limits%20of%20Transfer%20Learning%20with%20a%20Unified%20Text-to-Text%20Transformer/) (Lean 4 · Z3 · known-limitation) — In a fully masked row, masked values still affect the output.
- [Transformers](HuggingFace%27s%20Transformers%EF%BC%9A%20State-of-the-art%20Natural%20Language%20Processing/) (Lean 4 · upstream-reported) — Left padding acts as an EOS ban in a generation constraint.
- [Mamba / Jamba (multi-token recurrent state dropped)](Mamba%E3%83%BBJamba%EF%BC%88%E8%A4%87%E6%95%B0%E3%83%88%E3%83%BC%E3%82%AF%E3%83%B3%E6%99%82%E3%81%AE%E5%86%8D%E5%B8%B0%E7%8A%B6%E6%85%8B%E7%A0%B4%E6%A3%84%EF%BC%89/) (upstream-reported) — Multi-token cached forward discards `recurrent_state` and restarts from zero (#50195).
- [Mamba / Mamba2 (`past_key_values=` silently ignored)](Mamba%E3%83%BBMamba2%EF%BC%88past_key_values%E3%81%AE%E7%84%A1%E8%AD%A6%E5%91%8A%E7%84%A1%E8%A6%96%EF%BC%89/) (unreported) — Legacy `past_key_values=` kwarg is silently ignored with 0 warnings on Mamba/Mamba2.
- [Mamba2 / Nemotron-H / Zamba2 (`dt_limit` mismatch)](Mamba2%E3%83%BBNemotron-H%E3%83%BBZamba2%EF%BC%88dt_limit%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/) (upstream-reported) — `dt_limit` is enforced only on the chunk path and skipped during 1-token decode (#49465, #50187).
- [Bamba (cached `position_ids` reset to 0)](Bamba%EF%BC%88%E3%82%AD%E3%83%A3%E3%83%83%E3%82%B7%E3%83%A5%E6%99%82position_ids%E3%81%AE0%E3%83%AA%E3%82%BB%E3%83%83%E3%83%88%EF%BC%89/) (upstream-reported) — Default cached `position_ids` omits `+ past_seen_tokens`, resetting RoPE position to 0 (#52145).
- [StaticSlidingWindowLayer (KV corruption after `crop()`)](StaticSlidingWindowLayer%EF%BC%88crop%E5%BE%8C%E3%81%AEKV%E3%82%AD%E3%83%A3%E3%83%83%E3%82%B7%E3%83%A5%E7%A0%B4%E6%90%8D%EF%BC%89/) (unreported) — Rolling `StaticSlidingWindowLayer` fails to update tensor `cumulative_length`, corrupting KV slots after `crop()`.
- [Top-H Decoding (3-way paper/repo/HF mismatch)](Top-H%20Decoding%EF%BC%9A%20Adapting%20the%20Creativity%20and%20Coherence%20with%20Bounded%20Entropy%20in%20Text%20Generation/) (unreported) — Paper, official repo, and HF implement 3 distinct algorithms (~4.8x mass gap on uniform-1000; OOB crash at `coef=1.0`).
- [Transformers Assisted Decoding (`stop_strings` & Prompt Lookup)](Transformers%20Assisted%20Decoding%EF%BC%88stop_strings%E8%B6%85%E9%81%8E%E3%83%BBPrompt%20Lookup%E5%80%99%E8%A3%9C%E7%A6%81%E6%AD%A2%EF%BC%89/) (upstream-reported) — Mid-block `stop_strings` ignored (#48039) and Prompt Lookup runs warpers on fake uniform logits.
- [Transformers Assisted Decoding (`mm_token_type_ids` unextended)](Transformers%20Assisted%20Decoding%EF%BC%88mm_token_type_ids%E6%9C%AA%E6%8B%A1%E5%BC%B5%EF%BC%89/) (unreported) — `_prepare_token_type_ids` omits `mm_token_type_ids` / `moe_mm_token_type_ids` in assisted decoding.
- [Transformers `token_healing` (BOS→PAD not restored)](Transformers%20token_healing%EF%BC%88BOS%E2%86%92PAD%E6%9C%AA%E5%BE%A9%E5%85%83%EF%BC%89/) (unreported) — `heal_tokens` replaces BOS with PAD and never restores it on skipped rows, stripping whitespace silently.
- [Transformers Beam Search (`pad_token_id=0` falsy)](Transformers%20Beam%20Search%EF%BC%88pad_token_id%3D0%E3%81%AEfalsy%E8%AA%A4%E5%88%A4%E5%AE%9A%EF%BC%89/) (upstream-reported) — `pad_token_id=0` evaluates falsy, filling finished beam rows with EOS (#50857).
- [SynthID Text Watermark (assisted decoding corruption)](SynthID%20Text%20Watermark%EF%BC%88Assisted%20Decoding%E3%81%A7%E3%81%AE%E9%80%8F%E3%81%8B%E3%81%97%E5%B4%A9%E5%A3%8A%EF%BC%89/) (upstream-reported) — Rejected drafts advance stateful SynthID n-gram history (#50051).
- [Universal Speculative Decoding (LM-head permutation & ID mix)](Universal%20Speculative%20Decoding%EF%BC%88LM%20Head%E7%BD%AE%E6%8F%9B%E3%81%A8ID%E7%A9%BA%E9%96%93%E6%B7%B7%E5%9C%A8%EF%BC%89/) (unreported) — Pruned LM-head logit permutation breaks speculative losslessness; `_MapInputEmbedding` mixes ID spaces.

## MoE, Training, and RL (10)

- [Mixtral of Experts](Mixtral%20of%20Experts/) (Lean 4 · upstream-reported) — The router and the auxiliary loss select different experts.
- [Switch Transformers](Switch%20Transformers%EF%BC%9A%20Scaling%20to%20Trillion%20Parameter%20Models%20with%20Simple%20and%20Efficient%20Sparsity/) (Lean 4 · Rocq · Z3 · mathematical-property) — An uneven allocation attains a lower auxiliary loss than a uniform one.
- [Auxiliary-Loss-Free Load Balancing](Auxiliary-Loss-Free%20Load%20Balancing%20Strategy%20for%20Mixture-of-Experts/) (Lean 4 · Rocq · Z3 · mathematical-property) — Balanced on average, yet skewed at every step.
- [DeepSeek-V3](DeepSeek-V3%20Technical%20Report/) (Lean 4 · Rocq · Z3 · mathematical-property) — Two different assignments for the same input.
- [Differential Transformer](Differential%20Transformer/) (Lean 4 · Rocq · known-limitation) — Key repetition order changes which attention maps are subtracted from each other.
- [ORPO](ORPO%EF%BC%9A%20Monolithic%20Preference%20Optimization%20without%20Reference%20Model/) (Lean 4 · Rocq · Z3 · upstream-reported) — Adding only right-side padding reverses the preference order.
- [DeepScaleR / verl](DeepScaleR%EF%BC%9A%20Surpassing%20O1-Preview%20with%20a%201.5B%20Model%20by%20Scaling%20RL/) (Lean 4 · Rocq · Z3 · upstream-reported) — The gradient depends on how the batch is split.
- [verl (`rollout_rs` K1 inverted bounds)](verl%EF%BC%88rollout_rs%20K1%E6%A3%84%E5%8D%B4%E3%82%B5%E3%83%B3%E3%83%97%E3%83%AA%E3%83%B3%E3%82%B0%E3%81%AE%E5%A2%83%E7%95%8C%E5%8F%8D%E8%BB%A2%EF%BC%89/) (unreported) — `-log_ratio` is compared directly against `[log(lower), log(upper)]`, inverting asymmetric ratio thresholds (including doc example `0.6_1.4`).
- [Liger-Kernel LUSPO (padding leak)](Liger-Kernel%20LUSPO%EF%BC%88%E3%83%91%E3%83%87%E3%82%A3%E3%83%B3%E3%82%B0%E6%B7%B7%E5%85%A5%E3%81%A8%E6%AD%A3%E8%A6%8F%E5%8C%96%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/) (upstream-reported) — LUSPO multiplies `per_token_loss` by sequence length without applying `attention_mask`, leaking padding for token-level IS or `beta != 0` (#1710).
- [Liger-Kernel VESPO (unmasked `log(0)` collapse)](Liger-Kernel%20VESPO%EF%BC%88vLLM%20token_mask%E3%81%AElog%280%29%E3%81%AB%E3%82%88%E3%82%8B%E5%8B%BE%E9%85%8D%E6%B6%88%E5%A4%B1%EF%BC%89/) (upstream-reported) — Unmasked `log(vllm_is_ratio)` clamps zeroed tokens to `log(1e-8)` and sums them, collapsing `phi_seq` to `~1e-15` and loss to `0.0` (#1783).

## Benchmarks and Scoring (8)

- [LongBench](LongBench%EF%BC%9A%20A%20Bilingual%2C%20Multitask%20Benchmark%20for%20Long%20Context%20Understanding/) (Lean 4 · Rocq · known-limitation) — Code scoring returns zero even when given the reference answer itself.
- [RULER](RULER%EF%BC%9A%20What%27s%20the%20Real%20Context%20Size%20of%20Your%20Long-Context%20Language%20Models%EF%BC%9F/) (Lean 4 · unreported) — Some frequency tasks can be solved from position alone, without counting words.
- [IFEval](Instruction-Following%20Evaluation%20for%20Large%20Language%20Models/) (Lean 4 · Rocq · upstream-reported) — Output whose language cannot be detected passes the language check.
- [MMLU-Pro](MMLU-Pro%EF%BC%9A%20A%20More%20Robust%20and%20Challenging%20Multi-Task%20Language%20Understanding%20Benchmark/) (Lean 4 · Rocq · known-limitation) — The retry-wrong-answers-only option consults the gold labels.
- [EvalPlus (`Mbpp/164` & `Mbpp/295` special oracles)](EvalPlus%EF%BC%88Mbpp%20164%E3%83%BB295%E3%81%AE%E6%81%92%E7%9C%9F%E5%BC%8F%E3%83%91%E3%82%B9%EF%BC%89/) (unreported) — `exact_match = exact_match or True` makes `Mbpp/164` always pass; `Mbpp/295` passes on constant `0`.
- [SimpleQA (`openai/simple-evals` regex inversion)](SimpleQA%EF%BC%88openai%20simple-evals%E3%81%AE%E5%88%A4%E5%AE%9A%E5%8F%8D%E8%BB%A2%EF%BC%89/) (unreported) — Regex `re.search(r'(A|B|C)', ...)` grabs letters inside words, inverting `CORRECT` and `NOT_ATTEMPTED`.
- [LiveCodeBench (echo drop & unguarded `pass@k`)](LiveCodeBench%EF%BC%88%E5%85%A5%E5%8A%9B%E3%82%A8%E3%82%B3%E3%83%BC%E9%99%A4%E5%A4%96%E3%81%AB%E3%82%88%E3%82%8B%E5%88%86%E6%AF%8D%E7%B8%AE%E5%B0%8F%E3%83%BBpass%40k%E6%9C%AA%E3%82%AC%E3%83%BC%E3%83%89%EF%BC%89/) (upstream-reported) — Substring check `if i in g: pass` drops valid answers and inflates `pass@1`; unguarded `pass@k` returns `1.0` for `k > n` (#158, #187).
- [BIG-Bench Hard (`bbh_cot_fewshot` truncation)](BIG-Bench%20Hard%EF%BC%88lm-eval-harness%E3%81%AEbbh_cot_fewshot%E6%8A%BD%E5%87%BA%E5%88%87%E3%82%8A%E8%A9%B0%E3%82%81%EF%BC%89/) (upstream-reported) — Regex `(?<=the answer is )(.*)(?=.)` requires a trailing char, truncating `123` to `12` (related #4720).

## Published Paper Tables and Arithmetic Forensics (4)

- [Llama 2 (Table 4 `Math` column)](Llama%202%EF%BC%9A%20Open%20Foundation%20and%20Fine-Tuned%20Chat%20Models/) (unreported) — Table 4 `Math` column reports GSM8K-only values (14.6 / 28.7) for 7B/13B instead of avg(GSM8K, MATH) (8.55 / 16.3).
- [WizardLM (GSM8K GRIM test)](WizardLM%EF%BC%9A%20Empowering%20Large%20Pre-Trained%20Language%20Models%20to%20Follow%20Complex%20Instructions/) (unreported) — 24 of 30 two-decimal GSM8K scores fail the GRIM test for `k/1319` under stated greedy decoding.
- [Gemma 2 (Gemma-2 2B `Average (8)`)](Gemma%202%EF%BC%9A%20Improving%20Open%20Language%20Models%20at%20a%20Practical%20Size/) (unreported) — Gemma-2 2B `Average (8)` value `50.0` falls outside `[50.075, 50.175]` from its 8 displayed scores (mean `50.125`).
- [Mistral 7B (Table 2 caption vs NQ)](Mistral%207B/) (unreported) — Table 2 caption 'outperforms Llama 2 13B on all metrics' contradicts the NQ column (28.8 vs 29.0).

## Quick Verification

Requires Python 3.10 or later. Run from the repository root.

```sh
python3 scripts/validate.py --check-catalog --check-visuals --audit-claims  # repository, visuals, checksums, verdicts, and stdlib reproducers
python3 scripts/check_formal_axioms.py --target lean                         # verify Lean 4 proofs (zero sorry / standard axioms only)
python3 scripts/check_formal_axioms.py --target rocq                         # verify Rocq/Coq proofs (zero axioms)
python3 formal/z3/verify_all.py                                              # independent Z3 SMT cross-check
python3 scripts/validate.py --run-torch --strict-torch-diff                  # also run CPU PyTorch reproducers strictly
```

`--run-torch` requires PyTorch; the formal verification commands require Lean 4, Rocq/Coq, and Z3 respectively. All 72 cases include a `case.json` manifest (`external-data` cases additionally require pinned upstream packages or data not installed in default CI). See [REPRODUCE.md](REPRODUCE.md) for target versions and external files.

## License

[MIT](LICENSE). Third-party papers, code, and data referenced here remain under their own terms.
