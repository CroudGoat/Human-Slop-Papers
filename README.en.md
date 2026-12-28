# Human-Slop-Papers

[![Verify](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/verify.yml/badge.svg)](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/verify.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

English | [日本語](README.md)

Small counterexamples that examine equations in AI papers, public implementations, and evaluators. Each folder is named after a paper or technical report. Colons and question marks in folder names are written as fullwidth characters. Cross entropy is not attributed to a single paper, so its folder is named after the operation.

[Contributing](CONTRIBUTING.md) · [Reproduction steps and target versions (Japanese)](REPRODUCE.md) · [Agent guide (`AGENTS.md`)](AGENTS.md) · [`catalog.json`](catalog.json) · [`llms.txt`](llms.txt) · [Case template](templates/case-template/)

**Scope:** every case includes concrete numeric verification, a matched control, a deterministic `verification.svg` plot built from measured outputs or exact rational checks, and a data-integrity check (logic-only or premise-only critiques are not accepted). These are exploratory verification records covering later libraries, previously reported issues, and paper assumptions. No individual case supports a judgment about research misconduct, real-world incidence, or impact on published performance numbers.

Individual case write-ups are in Japanese.

## Normalization, Loss, and Optimization

- [Layer Normalization](Layer%20Normalization/) — Outputs sum to zero, yet a gradient remains in BF16 backpropagation.
- [RMSNorm](Root%20Mean%20Square%20Layer%20Normalization/) — A fixed ε breaks scale invariance for small-amplitude inputs.
- [Cross Entropy (implementation notes)](Cross%20Entropy%20Loss/) — A common logit shift reverses the gradient for the same probability distribution.
- [AdamW](Decoupled%20Weight%20Decay%20Regularization/) — Weight decay is rounded away at low precision.
- [Gradient Clipping](On%20the%20difficulty%20of%20training%20Recurrent%20Neural%20Networks/) — The same gradient vanishes entirely under one way of splitting it.

## Attention, Positional Encoding, and Adaptation

- [GQA](GQA%EF%BC%9A%20Training%20Generalized%20Multi-Query%20Transformer%20Models%20from%20Multi-Head%20Checkpoints/) — Two functionally identical models produce different outputs after key averaging.
- [LoRA](LoRA%EF%BC%9A%20Low-Rank%20Adaptation%20of%20Large%20Language%20Models/) — Identical initial outputs, but the first update depends on the orientation of the initial matrix.
- [RoFormer / RoPE](RoFormer%EF%BC%9A%20Enhanced%20Transformer%20with%20Rotary%20Position%20Embedding/) — Rotary frequencies change on reload even though the saved weights match.
- [Autoformer](Autoformer%EF%BC%9A%20Decomposition%20Transformers%20with%20Auto-Correlation%20for%20Long-Term%20Series%20Forecasting/) — Delay selection during training depends on other series in the same batch.

## Caching, Masking, and Generation

- [Qwen](Qwen%20Technical%20Report/) — Appending two tokens to the cache lets a later value leak into an earlier output.
- [Whisper](Robust%20Speech%20Recognition%20via%20Large-Scale%20Weak%20Supervision/) — The triangular mask is misaligned when appending to a cache.
- [T5](Exploring%20the%20Limits%20of%20Transfer%20Learning%20with%20a%20Unified%20Text-to-Text%20Transformer/) — In a fully masked row, masked values still affect the output.
- [Transformers](HuggingFace%27s%20Transformers%EF%BC%9A%20State-of-the-art%20Natural%20Language%20Processing/) — Left padding acts as an EOS ban in a generation constraint.

## MoE and Training

- [Mixtral of Experts](Mixtral%20of%20Experts/) — The router and the auxiliary loss select different experts.
- [Switch Transformers](Switch%20Transformers%EF%BC%9A%20Scaling%20to%20Trillion%20Parameter%20Models%20with%20Simple%20and%20Efficient%20Sparsity/) — An uneven allocation attains a lower auxiliary loss than a uniform one.
- [Auxiliary-Loss-Free Load Balancing](Auxiliary-Loss-Free%20Load%20Balancing%20Strategy%20for%20Mixture-of-Experts/) — Balanced on average, yet skewed at every step.
- [DeepSeek-V3](DeepSeek-V3%20Technical%20Report/) — Two different assignments for the same input.
- [Differential Transformer](Differential%20Transformer/) — Key repetition order changes which attention maps are subtracted from each other.
- [ORPO](ORPO%EF%BC%9A%20Monolithic%20Preference%20Optimization%20without%20Reference%20Model/) — Adding only right-side padding reverses the preference order.
- [DeepScaleR / verl](DeepScaleR%EF%BC%9A%20Surpassing%20O1-Preview%20with%20a%201.5B%20Model%20by%20Scaling%20RL/) — The gradient depends on how the batch is split.

## Benchmarks and Scoring

- [LongBench](LongBench%EF%BC%9A%20A%20Bilingual%2C%20Multitask%20Benchmark%20for%20Long%20Context%20Understanding/) — Code scoring returns zero even when given the reference answer itself.
- [RULER](RULER%EF%BC%9A%20What%27s%20the%20Real%20Context%20Size%20of%20Your%20Long-Context%20Language%20Models%EF%BC%9F/) — Some frequency tasks can be solved from position alone, without counting words.
- [IFEval](Instruction-Following%20Evaluation%20for%20Large%20Language%20Models/) — Output whose language cannot be detected passes the language check.
- [MMLU-Pro](MMLU-Pro%EF%BC%9A%20A%20More%20Robust%20and%20Challenging%20Multi-Task%20Language%20Understanding%20Benchmark/) — The retry-wrong-answers-only option consults the gold labels.

## Quick Verification

Requires Python 3.10 or later. Run from the repository root.

```sh
python3 scripts/validate.py --check-catalog --check-visuals --audit-claims  # repository, visuals, checksums, claim assertions, and stdlib reproducers
python3 scripts/validate.py --run-torch --strict-torch-diff                 # also run CPU PyTorch reproducers strictly
```

The second command requires PyTorch. These commands execute only cases that declare a `case.json` manifest, plus the root-level checks. See [REPRODUCE.md](REPRODUCE.md) for the remaining cases, target versions, and external files.

## License

[MIT](LICENSE). Third-party papers, code, and data referenced here remain under their own terms.
