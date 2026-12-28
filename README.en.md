# Human-Slop-Papers

[![Verify](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/verify.yml/badge.svg)](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/verify.yml)
[![Formal Verify](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/formal-verify.yml/badge.svg)](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/formal-verify.yml)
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


## Additional Verified Cases

- [PyTorch RMSNorm（二乗和オーバーフロー）](PyTorch%20RMSNorm%EF%BC%88%E4%BA%8C%E4%B9%97%E5%92%8C%E3%82%AA%E3%83%BC%E3%83%90%E3%83%BC%E3%83%95%E3%83%AD%E3%83%BC%EF%BC%89/) — FP32/BF16 sum-of-squares overflow yields silent 0.0 output and 0.0 gradient.
- [PyTorch CPU Fused Adam・AdamW（非連続テンソル）](PyTorch%20CPU%20Fused%20Adam%E3%83%BBAdamW%EF%BC%88%E9%9D%9E%E9%80%A3%E7%B6%9A%E3%83%86%E3%83%B3%E3%82%BD%E3%83%AB%EF%BC%89/) — CPU `fused=True` corrupts non-contiguous views and overwrites parent odd slots (reported #205497).
- [Provably Robust DPO（rDPO損失の非有界性）](Provably%20Robust%20DPO%EF%BC%88rDPO%E6%90%8D%E5%A4%B1%E3%81%AE%E9%9D%9E%E6%9C%89%E7%95%8C%E6%80%A7%EF%BC%89/) — Unbiased rDPO loss estimator is unbounded below on finite samples (diverges negative as margin grows).
- [bitsandbytes Triton 8-bit 最適化器（Lion・Adagradの減衰入れ替わり）](bitsandbytes%20Triton%208-bit%20%E6%9C%80%E9%81%A9%E5%8C%96%E5%99%A8%EF%BC%88Lion%E3%83%BBAdagrad%E3%81%AE%E6%B8%9B%E8%A1%B0%E5%85%A5%E3%82%8C%E6%9B%BF%E3%82%8F%E3%82%8A%EF%BC%89/) — `OPTIMIZER_ID == 2` swaps Lion and Adagrad weight decay modes in Triton 8-bit kernel.
- [Muon： An optimizer for hidden layers in neural networks](Muon%EF%BC%9A%20An%20optimizer%20for%20hidden%20layers%20in%20neural%20networks/) — Docstring claim `S'_{ii} ~ Uniform(0.5, 1.5)` fails under its own 5-step Newton-Schulz iteration.
- [DeepSeek-V4（圧縮AttentionとSDPA・パディング）](DeepSeek-V4%EF%BC%88%E5%9C%A7%E7%B8%AEAttention%E3%81%A8SDPA%E3%83%BB%E3%83%91%E3%83%87%E3%82%A3%E3%83%B3%E3%82%B0%EF%BC%89/) — SDPA silently disables compressed attention (CSA/HCA), and compressors ignore padding and position offsets.
- [Transformers SDPA Backend（s_aux Attention Sinkの無警告破棄）](Transformers%20SDPA%20Backend%EF%BC%88s_aux%20Attention%20Sink%E3%81%AE%E7%84%A1%E8%AD%A6%E5%91%8A%E7%A0%B4%E6%A3%84%EF%BC%89/) — SDPA backend silently drops `s_aux` attention sinks via `**kwargs`.
- [DeepSeek-V3.2（DSA Indexer Top-K同値タイブレーク）](DeepSeek-V3.2%EF%BC%88DSA%20Indexer%20Top-K%E5%90%8C%E5%80%A4%E3%82%BF%E3%82%A4%E3%83%96%E3%83%AC%E3%83%BC%E3%82%AF%EF%BC%89/) — DSA indexer `F.relu` zeros plus `topk` tie-breaking cause cache/chunk divergence.
- [Llama 4（NoPE温度調整の位置ID無視）](Llama%204%EF%BC%88NoPE%E6%B8%A9%E5%BA%A6%E8%AA%BF%E6%95%B4%E3%81%AE%E4%BD%8D%E7%BD%AEID%E7%84%A1%E8%A6%96%EF%BC%89/) — `attn_temperature_tuning` ignores per-row `position_ids` and left padding.
- [AFMoE・GPT-OSS（パック系列の文書間リーク）](AFMoE%E3%83%BBGPT-OSS%EF%BC%88%E3%83%91%E3%83%83%E3%82%AF%E7%B3%BB%E5%88%97%E3%81%AE%E6%96%87%E6%9B%B8%E9%96%93%E3%83%AA%E3%83%BC%E3%82%AF%EF%BC%89/) — Missing `position_ids` in `mask_kwargs` causes cross-document leakage in packed sequences (related #51072).
- [Phi-4-multimodal（音声エンコーダのマスク破棄）](Phi-4-multimodal%EF%BC%88%E9%9F%B3%E5%A3%B0%E3%82%A8%E3%83%B3%E3%82%B3%E3%83%BC%E3%83%80%E3%81%AE%E3%83%9E%E3%82%B9%E3%82%AF%E7%A0%B4%E6%A3%84%EF%BC%89/) — Audio encoder adds bool `hs_mask` instead of `masked_fill`, leaking >52% attention mass to disallowed keys.
- [Gemma 4 Unified（forwardとgenerateの画像マスク不一致）](Gemma%204%20Unified%EF%BC%88forward%E3%81%A8generate%E3%81%AE%E7%94%BB%E5%83%8F%E3%83%9E%E3%82%B9%E3%82%AF%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/) — `forward()` calls generic `create_masks_for_generate` with `block_sequence_ids`, allowing future image-token leakage.
- [Gemma 4（PLE逆引きとKV共有Prefill）](Gemma%204%EF%BC%88PLE%E9%80%86%E5%BC%95%E3%81%8D%E3%81%A8KV%E5%85%B1%E6%9C%89Prefill%EF%BC%89/) — Unscaled pad row in PLE reverse lookup and `NoneType` slicing in PLE-less KV-shared prefill (reported #51857, #51578).
- [Nemotron ASR Streaming（チャンク0有効フレーム欠落・マスク反転）](Nemotron%20ASR%20Streaming%EF%BC%88%E3%83%81%E3%83%A3%E3%83%B3%E3%82%AF0%E6%9C%89%E5%8A%B9%E3%83%95%E3%83%AC%E3%83%BC%E3%83%A0%E6%AC%A0%E8%90%BD%E3%83%BB%E3%83%9E%E3%82%B9%E3%82%AF%E5%8F%8D%E8%BB%A2%EF%BC%89/) — Chunk-0 `output_length` drops a valid frame (unreported) and eager `logical_not` inverts mask to all-NaN (PR #48817).
- [GLM-4V・GLM-46V（ビーム拡張時の動画特徴ドロップ）](GLM-4V%E3%83%BBGLM-46V%EF%BC%88%E3%83%93%E3%83%BC%E3%83%A0%E6%8B%A1%E5%BC%B5%E6%99%82%E3%81%AE%E5%8B%95%E7%94%BB%E7%89%B9%E5%BE%B4%E3%83%89%E3%83%AD%E3%83%83%E3%83%97%EF%BC%89/) — Beam expansion counts `video_token_id` while models emit `image_token_id` for video (reported #49274).
- [Mamba・Jamba（複数トークン時の再帰状態破棄）](Mamba%E3%83%BBJamba%EF%BC%88%E8%A4%87%E6%95%B0%E3%83%88%E3%83%BC%E3%82%AF%E3%83%B3%E6%99%82%E3%81%AE%E5%86%8D%E5%B8%B0%E7%8A%B6%E6%85%8B%E7%A0%B4%E6%A3%84%EF%BC%89/) — Multi-token cached forward discards `recurrent_state` and restarts from zero (reported #50195).
- [Mamba・Mamba2（past_key_valuesの無警告無視）](Mamba%E3%83%BBMamba2%EF%BC%88past_key_values%E3%81%AE%E7%84%A1%E8%AD%A6%E5%91%8A%E7%84%A1%E8%A6%96%EF%BC%89/) — Legacy `past_key_values=` kwarg is silently ignored with 0 warnings on Mamba/Mamba2.
- [Mamba2・Nemotron-H・Zamba2（dt_limit不一致）](Mamba2%E3%83%BBNemotron-H%E3%83%BBZamba2%EF%BC%88dt_limit%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/) — `dt_limit` is enforced only on the chunk path and skipped during 1-token decode (reported #49465, #50187).
- [Bamba（キャッシュ時position_idsの0リセット）](Bamba%EF%BC%88%E3%82%AD%E3%83%A3%E3%83%83%E3%82%B7%E3%83%A5%E6%99%82position_ids%E3%81%AE0%E3%83%AA%E3%82%BB%E3%83%83%E3%83%88%EF%BC%89/) — Default cached `position_ids` omits `+ past_seen_tokens`, resetting RoPE position to 0 (reported #52145).
- [StaticSlidingWindowLayer（crop後のKVキャッシュ破損）](StaticSlidingWindowLayer%EF%BC%88crop%E5%BE%8C%E3%81%AEKV%E3%82%AD%E3%83%A3%E3%83%83%E3%82%B7%E3%83%A5%E7%A0%B4%E6%90%8D%EF%BC%89/) — Rolling `StaticSlidingWindowLayer` fails to update tensor `cumulative_length`, corrupting KV slots after `crop()`.
- [Top-H Decoding： Adapting the Creativity and Coherence with Bounded Entropy in Text Generation](Top-H%20Decoding%EF%BC%9A%20Adapting%20the%20Creativity%20and%20Coherence%20with%20Bounded%20Entropy%20in%20Text%20Generation/) — Paper, official repo, and HF implement 3 distinct algorithms (~4.8x mass gap on uniform-1000; 57.5% OOB crash at coef=1.0).
- [Transformers Assisted Decoding（stop_strings超過・Prompt Lookup候補禁止）](Transformers%20Assisted%20Decoding%EF%BC%88stop_strings%E8%B6%85%E9%81%8E%E3%83%BBPrompt%20Lookup%E5%80%99%E8%A3%9C%E7%A6%81%E6%AD%A2%EF%BC%89/) — Mid-block `stop_strings` ignored (reported #48039) and Prompt Lookup runs warpers on fake uniform logits.
- [Transformers token_healing（BOS→PAD未復元）](Transformers%20token_healing%EF%BC%88BOS%E2%86%92PAD%E6%9C%AA%E5%BE%A9%E5%85%83%EF%BC%89/) — `heal_tokens` replaces BOS with PAD and never restores it on skipped rows, stripping whitespace silently.
- [SynthID Text Watermark（Assisted Decodingでの透かし崩壊）](SynthID%20Text%20Watermark%EF%BC%88Assisted%20Decoding%E3%81%A7%E3%81%AE%E9%80%8F%E3%81%8B%E3%81%97%E5%B4%A9%E5%A3%8A%EF%BC%89/) — Rejected drafts advance stateful SynthID n-gram history (reported #50051).
- [EvalPlus（Mbpp 164・295の恒真式パス）](EvalPlus%EF%BC%88Mbpp%20164%E3%83%BB295%E3%81%AE%E6%81%92%E7%9C%9F%E5%BC%8F%E3%83%91%E3%82%B9%EF%BC%89/) — `exact_match = exact_match or True` makes `Mbpp/164` always pass; `Mbpp/295` passes on constant 0.
- [SimpleQA（openai simple-evalsの判定反転）](SimpleQA%EF%BC%88openai%20simple-evals%E3%81%AE%E5%88%A4%E5%AE%9A%E5%8F%8D%E8%BB%A2%EF%BC%89/) — Regex `re.search(r'(A|B|C)', ...)` grabs letters inside words, inverting CORRECT and NOT_ATTEMPTED.
- [LiveCodeBench（入力エコー除外による分母縮小・pass@k未ガード）](LiveCodeBench%EF%BC%88%E5%85%A5%E5%8A%9B%E3%82%A8%E3%82%B3%E3%83%BC%E9%99%A4%E5%A4%96%E3%81%AB%E3%82%88%E3%82%8B%E5%88%86%E6%AF%8D%E7%B8%AE%E5%B0%8F%E3%83%BBpass%40k%E6%9C%AA%E3%82%AC%E3%83%BC%E3%83%89%EF%BC%89/) — Substring check `if i in g: pass` drops valid answers and inflates pass@1; unguarded pass@k returns 1.0 for k>n (#158, #187).
- [BIG-Bench Hard（lm-eval-harnessのbbh_cot_fewshot抽出切り詰め）](BIG-Bench%20Hard%EF%BC%88lm-eval-harness%E3%81%AEbbh_cot_fewshot%E6%8A%BD%E5%87%BA%E5%88%87%E3%82%8A%E8%A9%B0%E3%82%81%EF%BC%89/) — Regex `(?<=the answer is )(.*)(?=.)` requires a trailing char, truncating `123` to `12`.
- [Llama 2： Open Foundation and Fine-Tuned Chat Models](Llama%202%EF%BC%9A%20Open%20Foundation%20and%20Fine-Tuned%20Chat%20Models/) — Table 4 `Math` column reports GSM8K-only values (14.6 / 28.7) for 7B/13B instead of avg(GSM8K, MATH) (8.55 / 16.3).
- [WizardLM： Empowering Large Pre-Trained Language Models to Follow Complex Instructions](WizardLM%EF%BC%9A%20Empowering%20Large%20Pre-Trained%20Language%20Models%20to%20Follow%20Complex%20Instructions/) — 24 of 30 two-decimal GSM8K scores fail GRIM test for `k/1319` under stated greedy decoding.
- [Gemma 2： Improving Open Language Models at a Practical Size](Gemma%202%EF%BC%9A%20Improving%20Open%20Language%20Models%20at%20a%20Practical%20Size/) — Gemma-2 2B `Average (8)` value `50.0` is outside `[50.075, 50.175]` from its 8 displayed scores (mean `50.125`).
- [Mistral 7B](Mistral%207B/) — Table 2 caption 'outperforms Llama 2 13B on all metrics' contradicts NQ column (28.8 vs 29.0).

- [PyTorch MultiheadAttention（need_weightsによるNaN・0反転）](PyTorch%20MultiheadAttention%EF%BC%88need_weights%E3%81%AB%E3%82%88%E3%82%8BNaN%E3%83%BB0%E5%8F%8D%E8%BB%A2%EF%BC%89/) — Toggling `need_weights` flips fully-masked query rows between `NaN` and `0.0`.

- [Universal Speculative Decoding（LM Head置換とID空間混在）](Universal%20Speculative%20Decoding%EF%BC%88LM%20Head%E7%BD%AE%E6%8F%9B%E3%81%A8ID%E7%A9%BA%E9%96%93%E6%B7%B7%E5%9C%A8%EF%BC%89/) — Pruned LM-head logit permutation breaks speculative losslessness; `_MapInputEmbedding` mixes ID spaces.
- [Transformers Assisted Decoding（mm_token_type_ids未拡張）](Transformers%20Assisted%20Decoding%EF%BC%88mm_token_type_ids%E6%9C%AA%E6%8B%A1%E5%BC%B5%EF%BC%89/) — `_prepare_token_type_ids` omits `mm_token_type_ids` / `moe_mm_token_type_ids` in assisted decoding.
- [Transformers Beam Search（pad_token_id=0のfalsy誤判定）](Transformers%20Beam%20Search%EF%BC%88pad_token_id%3D0%E3%81%AEfalsy%E8%AA%A4%E5%88%A4%E5%AE%9A%EF%BC%89/) — `pad_token_id=0` evaluates falsy, filling finished beam rows with EOS (reported #50857).

- [PEFT DoRA（lora_dropout併用時のベース経路二重計算）](PEFT%20DoRA%EF%BC%88lora_dropout%E4%BD%B5%E7%94%A8%E6%99%82%E3%81%AE%E3%83%99%E3%83%BC%E3%82%B9%E7%B5%8C%E8%B7%AF%E4%BA%8C%E9%87%8D%E8%A8%88%E7%AE%97%EF%BC%89/) — With `lora_dropout > 0` during training, DoRA recomputes `base_layer(x_drop)` while still adding undropped `base_layer(x)`.
- [PEFT OFT・PSoft（Cayley-Neumann展開のoff-by-one）](PEFT%20OFT%E3%83%BBPSoft%EF%BC%88Cayley-Neumann%E5%B1%95%E9%96%8B%E3%81%AEoff-by-one%EF%BC%89/) — Loop `range(3, num_neumann_terms - 1)` drops one term (`t=5` gives 4-term polynomial, `t=3 == t=4`), inflating orthogonality error 437x.
- [verl（rollout_rs K1棄却サンプリングの境界反転）](verl%EF%BC%88rollout_rs%20K1%E6%A3%84%E5%8D%B4%E3%82%B5%E3%83%B3%E3%83%97%E3%83%AA%E3%83%B3%E3%82%B0%E3%81%AE%E5%A2%83%E7%95%8C%E5%8F%8D%E8%BB%A2%EF%BC%89/) — `-log_ratio` is compared directly against `[log(lower), log(upper)]`, inverting asymmetric ratio thresholds (even doc example `0.6_1.4`).
- [Liger-Kernel LUSPO（パディング混入と正規化不一致）](Liger-Kernel%20LUSPO%EF%BC%88%E3%83%91%E3%83%87%E3%82%A3%E3%83%B3%E3%82%B0%E6%B7%B7%E5%85%A5%E3%81%A8%E6%AD%A3%E8%A6%8F%E5%8C%96%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/) — LUSPO multiplies `per_token_loss` by sequence length without applying `attention_mask`, leaking padding for token-level IS or `beta != 0` (#1710).
- [Liger-Kernel VESPO（vLLM token_maskのlog(0)による勾配消失）](Liger-Kernel%20VESPO%EF%BC%88vLLM%20token_mask%E3%81%AElog%280%29%E3%81%AB%E3%82%88%E3%82%8B%E5%8B%BE%E9%85%8D%E6%B6%88%E5%A4%B1%EF%BC%89/) — Unmasked `log(vllm_is_ratio)` clamps zeroed tokens to `log(1e-8)` and sums them, collapsing `phi_seq` to `~1e-15` and loss to `0.0` (#1783).
- [Liger-Kernel FusedLinearCrossEntropy（凍結入力での勾配消失）](Liger-Kernel%20FusedLinearCrossEntropy%EF%BC%88%E5%87%8D%E7%B5%90%E5%85%A5%E5%8A%9B%E3%81%A7%E3%81%AE%E5%8B%BE%E9%85%8D%E6%B6%88%E5%A4%B1%EF%BC%89/) — Weight and bias gradients are gated on `_input.requires_grad` rather than `weight.requires_grad`, returning `weight.grad = None` silently (#1644).

- [BitNet GPU（wqkv weight_scaleの3等分インデックス誤り）](BitNet%20GPU%EF%BC%88wqkv%20weight_scale%E3%81%AE3%E7%AD%89%E5%88%86%E3%82%A4%E3%83%B3%E3%83%87%E3%83%83%E3%82%AF%E3%82%B9%E8%AA%A4%E3%82%8A%EF%BC%89/) — CUDA kernel splits `N=3840` into thirds of `1280` instead of `2560/640/640`, mis-scaling 1920/3840 rows.
- [BitNet（weight_scale逆量子化方向の反転）](BitNet%EF%BC%88weight_scale%E9%80%86%E9%87%8F%E5%AD%90%E5%8C%96%E6%96%B9%E5%90%91%E3%81%AE%E5%8F%8D%E8%BB%A2%EF%BC%89/) — Legacy HF `BitLinear` (default) and GGUF F16/F32 converter divide by `weight_scale` instead of multiplying (`1/s^2` error).
- [Diffusers FlowMatchEuler（per_token_timestepsのdt符号反転）](Diffusers%20FlowMatchEuler%EF%BC%88per_token_timesteps%E3%81%AEdt%E7%AC%A6%E5%8F%B7%E5%8F%8D%E8%BB%A2%EF%BC%89/) — `per_token_timesteps` computes `dt = current_sigma - next_sigma` (positive) instead of `sigma_next - sigma` (negative), stepping backwards.
- [Min-SNR Diffusion（_predict_xstart_from_vのt.shape誤ブロードキャスト）](Min-SNR%20Diffusion%EF%BC%88_predict_xstart_from_v%E3%81%AEt.shape%E8%AA%A4%E3%83%96%E3%83%AD%E3%83%BC%E3%83%89%E3%82%AD%E3%83%A3%E3%82%B9%E3%83%88%EF%BC%89/) — `_predict_xstart_from_v` broadcasts using `t.shape` instead of `x_t.shape`, crashing on `B!=W` and silently corrupting when `B==W`.
- [Muon（微小勾配でのスケール不変性破綻）](Muon%EF%BC%88%E5%BE%AE%E5%B0%8F%E5%8B%BE%E9%85%8D%E3%81%A7%E3%81%AE%E3%82%B9%E3%82%B1%E3%83%BC%E3%83%AB%E4%B8%8D%E5%A4%89%E6%80%A7%E7%A0%B4%E7%B6%BB%EF%BC%89/) — BF16 `X / (X.norm() + 1e-7)` breaks `Ortho(cG)=Ortho(G)` for small gradients (`s=1e-7 -> 1.109`, `s=1e-12 -> 0.00485`).
- [SAELens JumpReLU（論文のReLU前活性化の欠落）](SAELens%20JumpReLU%EF%BC%88%E8%AB%96%E6%96%87%E3%81%AEReLU%E5%89%8D%E6%B4%BB%E6%80%A7%E5%8C%96%E3%81%AE%E6%AC%A0%E8%90%BD%EF%BC%89/) — SAELens omits the paper's `relu(...)` before JumpReLU/Step, zeroing threshold gradients at negative pre-activations.

## Quick Verification

Requires Python 3.10 or later. Run from the repository root.

```sh
python3 scripts/validate.py --check-catalog --check-visuals --audit-claims  # repository, visuals, checksums, verdicts, and stdlib reproducers
python3 scripts/check_formal_axioms.py --target lean                         # verify Lean 4 proofs (zero sorry / standard axioms only)
python3 scripts/check_formal_axioms.py --target rocq                         # verify Rocq/Coq proofs (zero axioms)
python3 formal/z3/verify_all.py                                              # independent Z3 SMT cross-check
python3 scripts/validate.py --run-torch --strict-torch-diff                  # also run CPU PyTorch reproducers strictly
```

The second command requires PyTorch. These commands execute only cases that declare a `case.json` manifest, plus the root-level checks. See [REPRODUCE.md](REPRODUCE.md) for the remaining cases, target versions, and external files.

## License

[MIT](LICENSE). Third-party papers, code, and data referenced here remain under their own terms.
