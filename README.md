# Human-Slop-Papers

[![Verify](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/verify.yml/badge.svg)](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/verify.yml)
[![Formal Verify](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/formal-verify.yml/badge.svg)](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/formal-verify.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

日本語 | [English](README.en.md) · [追試ログ / Replications](replications/README.md) · [貢献ガイド / Contributing](CONTRIBUTING.md) · [検算手順 / Reproduce](REPRODUCE.md) · [AI / Agent Guide](AGENTS.md) · [catalog.json](catalog.json) · [llms.txt](llms.txt)

AI論文の式、公開実装、評価器、掲載表を小さな反例で検証する日本語ノート。各フォルダは論文・技術報告・対象プロジェクトの題名に対応し、ファイル名ではコロンと疑問符を全角にしている。特定の論文に帰属しない演算やライブラリ例は演算名・プロジェクト名で独立させた。

> Minimal reproducible counterexamples for AI papers, reference implementations, numerical kernels, and evaluation harnesses. Worldwide Issue and PR contributions are welcome — see [README.en.md](README.en.md) and [CONTRIBUTING.md](CONTRIBUTING.md).

## 収録状況（自動更新）

<!-- AUTO-STATS:START -->
| 項目 | 件数・内訳 |
|---|---|
| 総ケース数 | **83**（`implementation`: 54 / `benchmark`: 12 / `math`: 8 / `numerics`: 9） |
| 判定内訳 (`verdict.result`) | `impl-mismatch-proven`: 54 / `benchmark-bug-proven`: 12 / `counterexample-proven`: 8 / `numeric-boundary-proven`: 9 |
| 形式検証ステータス | `lean4-verified`: **39** / `empirical-only`: 44 |
| 形式検証ファイル | Lean 4: **40** ファイル（ケース連携 39） / Rocq・Coq: **12** ファイル（ケース連携 11） / Z3 SMT: **13** テーマ・**30** 検査（ケース連携 12） |
| 再現種別 (`repro.kind`) | `external-data`: 40 / `stdlib`: 21 / `torch-cpu`: 19 / `root-stdlib`: 3 |
| 上流状況 (`status`) | `upstream-reported`: 26 / `unreported`: 45 / `mathematical-property`: 7 / `known-limitation`: 5 / `upstream-fixed`: 0 |
| 独立追試ログ ([`replications/`](replications/README.md)) | **2 件**（対象 2 ケース：`reproduced`: 2 / `partial`: 0 / `not-reproduced`: 0 / `upstream-fixed`: 0） |
<!-- AUTO-STATS:END -->

<!-- AUTO-CATALOG:START -->
<details>
<summary>全 83 ケースの判定・形式検証・追試一覧（自動生成）</summary>

| # | ケース | カテゴリ | 判定 | 形式検証 | 追試 | 再現種別 | 状態 |
|---:|---|---|---|---|---|---|---|
| 1 | [AFMoE・GPT-OSS（パック系列の文書間リーク）](AFMoE%E3%83%BBGPT-OSS%EF%BC%88%E3%83%91%E3%83%83%E3%82%AF%E7%B3%BB%E5%88%97%E3%81%AE%E6%96%87%E6%9B%B8%E9%96%93%E3%83%AA%E3%83%BC%E3%82%AF%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `upstream-reported` |
| 2 | [Autoformer: Decomposition Transformers with Auto-Correlation for Long-Term Series Forecasting](Autoformer%EF%BC%9A%20Decomposition%20Transformers%20with%20Auto-Correlation%20for%20Long-Term%20Series%20Forecasting/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/Autoformer.lean) · [Rocq](formal/rocq/Autoformer.v) | — | `stdlib` | `known-limitation` |
| 3 | [Auxiliary-Loss-Free Load Balancing Strategy for Mixture-of-Experts](Auxiliary-Loss-Free%20Load%20Balancing%20Strategy%20for%20Mixture-of-Experts/) | `math` | `counterexample-proven` | [Lean](formal/lean/AuxLossFree.lean) · [Rocq](formal/rocq/AuxLossFree.v) · [Z3](formal/z3/verify_all.py) | — | `stdlib` | `mathematical-property` |
| 4 | [BIG-Bench Hard（lm-eval-harnessのbbh_cot_fewshot抽出切り詰め）](BIG-Bench%20Hard%EF%BC%88lm-eval-harness%E3%81%AEbbh_cot_fewshot%E6%8A%BD%E5%87%BA%E5%88%87%E3%82%8A%E8%A9%B0%E3%82%81%EF%BC%89/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/BBHTruncation.lean) | — | `stdlib` | `upstream-reported` |
| 5 | [Bamba（キャッシュ時position_idsの0リセット）](Bamba%EF%BC%88%E3%82%AD%E3%83%A3%E3%83%83%E3%82%B7%E3%83%A5%E6%99%82position_ids%E3%81%AE0%E3%83%AA%E3%82%BB%E3%83%83%E3%83%88%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `upstream-reported` |
| 6 | [BitNet GPU（wqkv weight_scaleの3等分インデックス誤り）](BitNet%20GPU%EF%BC%88wqkv%20weight_scale%E3%81%AE3%E7%AD%89%E5%88%86%E3%82%A4%E3%83%B3%E3%83%87%E3%83%83%E3%82%AF%E3%82%B9%E8%AA%A4%E3%82%8A%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/BitNetWQKVIndex.lean) | — | `stdlib` | `unreported` |
| 7 | [BitNet（weight_scale逆量子化方向の反転）](BitNet%EF%BC%88weight_scale%E9%80%86%E9%87%8F%E5%AD%90%E5%8C%96%E6%96%B9%E5%90%91%E3%81%AE%E5%8F%8D%E8%BB%A2%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `torch-cpu` | `unreported` |
| 8 | [Cross Entropy Loss](Cross%20Entropy%20Loss/) | `numerics` | `numeric-boundary-proven` | [Lean](formal/lean/CrossEntropyShift.lean) | — | `torch-cpu` | `upstream-reported` |
| 9 | [Decoupled Weight Decay Regularization](Decoupled%20Weight%20Decay%20Regularization/) | `numerics` | `numeric-boundary-proven` | [Lean](formal/lean/AdamWDecay.lean) · [Z3](formal/z3/verify_all.py) | — | `torch-cpu` | `upstream-reported` |
| 10 | [DeepScaleR: Surpassing O1-Preview with a 1.5B Model by Scaling RL](DeepScaleR%EF%BC%9A%20Surpassing%20O1-Preview%20with%20a%201.5B%20Model%20by%20Scaling%20RL/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/DeepScaleR.lean) · [Rocq](formal/rocq/DeepScaleR.v) · [Z3](formal/z3/verify_all.py) | — | `root-stdlib` | `upstream-reported` |
| 11 | [DeepSeek-V3 Technical Report](DeepSeek-V3%20Technical%20Report/) | `math` | `counterexample-proven` | [Lean](formal/lean/DeepSeekV3.lean) · [Rocq](formal/rocq/DeepSeekV3.v) · [Z3](formal/z3/verify_all.py) | — | `stdlib` | `mathematical-property` |
| 12 | [DeepSeek-V3.2（DSA Indexer Top-K同値タイブレーク）](DeepSeek-V3.2%EF%BC%88DSA%20Indexer%20Top-K%E5%90%8C%E5%80%A4%E3%82%BF%E3%82%A4%E3%83%96%E3%83%AC%E3%83%BC%E3%82%AF%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 13 | [DeepSeek-V4（圧縮AttentionとSDPA・パディング）](DeepSeek-V4%EF%BC%88%E5%9C%A7%E7%B8%AEAttention%E3%81%A8SDPA%E3%83%BB%E3%83%91%E3%83%87%E3%82%A3%E3%83%B3%E3%82%B0%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 14 | [Differential Transformer](Differential%20Transformer/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/DifferentialTransformer.lean) · [Rocq](formal/rocq/DifferentialTransformer.v) | — | `root-stdlib` | `known-limitation` |
| 15 | [Diffusers FlowMatchEuler（per_token_timestepsのdt符号反転）](Diffusers%20FlowMatchEuler%EF%BC%88per_token_timesteps%E3%81%AEdt%E7%AC%A6%E5%8F%B7%E5%8F%8D%E8%BB%A2%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/DiffusersFlowMatchSign.lean) | — | `stdlib` | `unreported` |
| 16 | [EvalPlus（Mbpp 164・295の恒真式パス）](EvalPlus%EF%BC%88Mbpp%20164%E3%83%BB295%E3%81%AE%E6%81%92%E7%9C%9F%E5%BC%8F%E3%83%91%E3%82%B9%EF%BC%89/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/EvalPlusTautology.lean) | — | `stdlib` | `unreported` |
| 17 | [Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer](Exploring%20the%20Limits%20of%20Transfer%20Learning%20with%20a%20Unified%20Text-to-Text%20Transformer/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/T5AllMasked.lean) · [Z3](formal/z3/verify_all.py) | — | `external-data` | `known-limitation` |
| 18 | [GLM-4V・GLM-46V（ビーム拡張時の動画特徴ドロップ）](GLM-4V%E3%83%BBGLM-46V%EF%BC%88%E3%83%93%E3%83%BC%E3%83%A0%E6%8B%A1%E5%BC%B5%E6%99%82%E3%81%AE%E5%8B%95%E7%94%BB%E7%89%B9%E5%BE%B4%E3%83%89%E3%83%AD%E3%83%83%E3%83%97%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `upstream-reported` |
| 19 | [GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints](GQA%EF%BC%9A%20Training%20Generalized%20Multi-Query%20Transformer%20Models%20from%20Multi-Head%20Checkpoints/) | `math` | `counterexample-proven` | [Lean](formal/lean/GQA.lean) | — | `stdlib` | `mathematical-property` |
| 20 | [Gemma 2： Improving Open Language Models at a Practical Size](Gemma%202%EF%BC%9A%20Improving%20Open%20Language%20Models%20at%20a%20Practical%20Size/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/Gemma2TableAverage.lean) | — | `stdlib` | `unreported` |
| 21 | [Gemma 4 Unified（forwardとgenerateの画像マスク不一致）](Gemma%204%20Unified%EF%BC%88forward%E3%81%A8generate%E3%81%AE%E7%94%BB%E5%83%8F%E3%83%9E%E3%82%B9%E3%82%AF%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 22 | [Gemma 4（PLE逆引きとKV共有Prefill）](Gemma%204%EF%BC%88PLE%E9%80%86%E5%BC%95%E3%81%8D%E3%81%A8KV%E5%85%B1%E6%9C%89Prefill%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `upstream-reported` |
| 23 | [HuggingFace's Transformers: State-of-the-art Natural Language Processing](HuggingFace%27s%20Transformers%EF%BC%9A%20State-of-the-art%20Natural%20Language%20Processing/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/HFLeftPad.lean) | — | `external-data` | `upstream-reported` |
| 24 | [Instruction-Following Evaluation for Large Language Models](Instruction-Following%20Evaluation%20for%20Large%20Language%20Models/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/IFEvalFallback.lean) · [Rocq](formal/rocq/IFEvalFallback.v) | — | `external-data` | `upstream-reported` |
| 25 | [Layer Normalization](Layer%20Normalization/) | `numerics` | `numeric-boundary-proven` | [Lean](formal/lean/LayerNormRounding.lean) · [Z3](formal/z3/verify_all.py) | 1 reproduced | `torch-cpu` | `upstream-reported` |
| 26 | [Liger-Kernel FusedLinearCrossEntropy（凍結入力での勾配消失）](Liger-Kernel%20FusedLinearCrossEntropy%EF%BC%88%E5%87%8D%E7%B5%90%E5%85%A5%E5%8A%9B%E3%81%A7%E3%81%AE%E5%8B%BE%E9%85%8D%E6%B6%88%E5%A4%B1%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `stdlib` | `upstream-reported` |
| 27 | [Liger-Kernel LUSPO（パディング混入と正規化不一致）](Liger-Kernel%20LUSPO%EF%BC%88%E3%83%91%E3%83%87%E3%82%A3%E3%83%B3%E3%82%B0%E6%B7%B7%E5%85%A5%E3%81%A8%E6%AD%A3%E8%A6%8F%E5%8C%96%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `torch-cpu` | `upstream-reported` |
| 28 | [Liger-Kernel VESPO（vLLM token_maskのlog(0)による勾配消失）](Liger-Kernel%20VESPO%EF%BC%88vLLM%20token_mask%E3%81%AElog%280%29%E3%81%AB%E3%82%88%E3%82%8B%E5%8B%BE%E9%85%8D%E6%B6%88%E5%A4%B1%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `torch-cpu` | `upstream-reported` |
| 29 | [LiveCodeBench（入力エコー除外による分母縮小・pass@k未ガード）](LiveCodeBench%EF%BC%88%E5%85%A5%E5%8A%9B%E3%82%A8%E3%82%B3%E3%83%BC%E9%99%A4%E5%A4%96%E3%81%AB%E3%82%88%E3%82%8B%E5%88%86%E6%AF%8D%E7%B8%AE%E5%B0%8F%E3%83%BBpass%40k%E6%9C%AA%E3%82%AC%E3%83%BC%E3%83%89%EF%BC%89/) | `benchmark` | `benchmark-bug-proven` | `empirical-only` | — | `external-data` | `upstream-reported` |
| 30 | [Llama 2： Open Foundation and Fine-Tuned Chat Models](Llama%202%EF%BC%9A%20Open%20Foundation%20and%20Fine-Tuned%20Chat%20Models/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/Llama2Table4.lean) | — | `stdlib` | `unreported` |
| 31 | [Llama 4（NoPE温度調整の位置ID無視）](Llama%204%EF%BC%88NoPE%E6%B8%A9%E5%BA%A6%E8%AA%BF%E6%95%B4%E3%81%AE%E4%BD%8D%E7%BD%AEID%E7%84%A1%E8%A6%96%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 32 | [LoRA: Low-Rank Adaptation of Large Language Models](LoRA%EF%BC%9A%20Low-Rank%20Adaptation%20of%20Large%20Language%20Models/) | `math` | `counterexample-proven` | [Lean](formal/lean/LoRA.lean) | — | `stdlib` | `mathematical-property` |
| 33 | [LongBench: A Bilingual, Multitask Benchmark for Long Context Understanding](LongBench%EF%BC%9A%20A%20Bilingual%2C%20Multitask%20Benchmark%20for%20Long%20Context%20Understanding/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/LongBenchScoring.lean) · [Rocq](formal/rocq/LongBenchScoring.v) | — | `external-data` | `known-limitation` |
| 34 | [MMLU-Pro: A More Robust and Challenging Multi-Task Language Understanding Benchmark](MMLU-Pro%EF%BC%9A%20A%20More%20Robust%20and%20Challenging%20Multi-Task%20Language%20Understanding%20Benchmark/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/MMLUProRetry.lean) · [Rocq](formal/rocq/MMLUProRetry.v) | — | `external-data` | `known-limitation` |
| 35 | [Mamba2・Nemotron-H・Zamba2（dt_limit不一致）](Mamba2%E3%83%BBNemotron-H%E3%83%BBZamba2%EF%BC%88dt_limit%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `upstream-reported` |
| 36 | [Mamba・Jamba（複数トークン時の再帰状態破棄）](Mamba%E3%83%BBJamba%EF%BC%88%E8%A4%87%E6%95%B0%E3%83%88%E3%83%BC%E3%82%AF%E3%83%B3%E6%99%82%E3%81%AE%E5%86%8D%E5%B8%B0%E7%8A%B6%E6%85%8B%E7%A0%B4%E6%A3%84%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `upstream-reported` |
| 37 | [Mamba・Mamba2（past_key_valuesの無警告無視）](Mamba%E3%83%BBMamba2%EF%BC%88past_key_values%E3%81%AE%E7%84%A1%E8%AD%A6%E5%91%8A%E7%84%A1%E8%A6%96%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 38 | [Min-SNR Diffusion（_predict_xstart_from_vのt.shape誤ブロードキャスト）](Min-SNR%20Diffusion%EF%BC%88_predict_xstart_from_v%E3%81%AEt.shape%E8%AA%A4%E3%83%96%E3%83%AD%E3%83%BC%E3%83%89%E3%82%AD%E3%83%A3%E3%82%B9%E3%83%88%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `torch-cpu` | `unreported` |
| 39 | [Mistral 7B](Mistral%207B/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/Mistral7BTable2.lean) | — | `stdlib` | `unreported` |
| 40 | [Mixtral of Experts](Mixtral%20of%20Experts/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/MixtralAuxTopK.lean) | — | `external-data` | `upstream-reported` |
| 41 | [Muon（微小勾配でのスケール不変性破綻）](Muon%EF%BC%88%E5%BE%AE%E5%B0%8F%E5%8B%BE%E9%85%8D%E3%81%A7%E3%81%AE%E3%82%B9%E3%82%B1%E3%83%BC%E3%83%AB%E4%B8%8D%E5%A4%89%E6%80%A7%E7%A0%B4%E7%B6%BB%EF%BC%89/) | `numerics` | `numeric-boundary-proven` | `empirical-only` | — | `torch-cpu` | `unreported` |
| 42 | [Muon： An optimizer for hidden layers in neural networks](Muon%EF%BC%9A%20An%20optimizer%20for%20hidden%20layers%20in%20neural%20networks/) | `math` | `counterexample-proven` | `empirical-only` | — | `torch-cpu` | `unreported` |
| 43 | [Nemotron ASR Streaming（チャンク0有効フレーム欠落・マスク反転）](Nemotron%20ASR%20Streaming%EF%BC%88%E3%83%81%E3%83%A3%E3%83%B3%E3%82%AF0%E6%9C%89%E5%8A%B9%E3%83%95%E3%83%AC%E3%83%BC%E3%83%A0%E6%AC%A0%E8%90%BD%E3%83%BB%E3%83%9E%E3%82%B9%E3%82%AF%E5%8F%8D%E8%BB%A2%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 44 | [ORPO: Monolithic Preference Optimization without Reference Model](ORPO%EF%BC%9A%20Monolithic%20Preference%20Optimization%20without%20Reference%20Model/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/ORPO.lean) · [Rocq](formal/rocq/ORPO.v) · [Z3](formal/z3/verify_all.py) | — | `root-stdlib` | `upstream-reported` |
| 45 | [On the difficulty of training Recurrent Neural Networks](On%20the%20difficulty%20of%20training%20Recurrent%20Neural%20Networks/) | `numerics` | `numeric-boundary-proven` | [Lean](formal/lean/GradientClipping.lean) · [Z3](formal/z3/verify_all.py) | — | `torch-cpu` | `upstream-reported` |
| 46 | [PEFT DoRA（lora_dropout併用時のベース経路二重計算）](PEFT%20DoRA%EF%BC%88lora_dropout%E4%BD%B5%E7%94%A8%E6%99%82%E3%81%AE%E3%83%99%E3%83%BC%E3%82%B9%E7%B5%8C%E8%B7%AF%E4%BA%8C%E9%87%8D%E8%A8%88%E7%AE%97%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `torch-cpu` | `unreported` |
| 47 | [PEFT OFT・PSoft（Cayley-Neumann展開のoff-by-one）](PEFT%20OFT%E3%83%BBPSoft%EF%BC%88Cayley-Neumann%E5%B1%95%E9%96%8B%E3%81%AEoff-by-one%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/PEFTCayleyOffByOne.lean) | — | `torch-cpu` | `unreported` |
| 48 | [Phi-4-multimodal（音声エンコーダのマスク破棄）](Phi-4-multimodal%EF%BC%88%E9%9F%B3%E5%A3%B0%E3%82%A8%E3%83%B3%E3%82%B3%E3%83%BC%E3%83%80%E3%81%AE%E3%83%9E%E3%82%B9%E3%82%AF%E7%A0%B4%E6%A3%84%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 49 | [Provably Robust DPO（rDPO損失の非有界性）](Provably%20Robust%20DPO%EF%BC%88rDPO%E6%90%8D%E5%A4%B1%E3%81%AE%E9%9D%9E%E6%9C%89%E7%95%8C%E6%80%A7%EF%BC%89/) | `math` | `counterexample-proven` | [Lean](formal/lean/RDPOUnbounded.lean) | — | `stdlib` | `mathematical-property` |
| 50 | [PyTorch CPU Fused Adam・AdamW（非連続テンソル）](PyTorch%20CPU%20Fused%20Adam%E3%83%BBAdamW%EF%BC%88%E9%9D%9E%E9%80%A3%E7%B6%9A%E3%83%86%E3%83%B3%E3%82%BD%E3%83%AB%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `torch-cpu` | `upstream-reported` |
| 51 | [PyTorch F.cosine_similarity（FP16既定epsアンダーフローによるNaN崩壊）](PyTorch%20F.cosine_similarity%EF%BC%88FP16%E6%97%A2%E5%AE%9Aeps%E3%82%A2%E3%83%B3%E3%83%80%E3%83%BC%E3%83%95%E3%83%AD%E3%83%BC%E3%81%AB%E3%82%88%E3%82%8BNaN%E5%B4%A9%E5%A3%8A%EF%BC%89/) | `numerics` | `numeric-boundary-proven` | `empirical-only` | — | `torch-cpu` | `unreported` |
| 52 | [PyTorch MultiheadAttention（need_weightsによるNaN・0反転）](PyTorch%20MultiheadAttention%EF%BC%88need_weights%E3%81%AB%E3%82%88%E3%82%8BNaN%E3%83%BB0%E5%8F%8D%E8%BB%A2%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `torch-cpu` | `unreported` |
| 53 | [PyTorch RMSNorm（二乗和オーバーフロー）](PyTorch%20RMSNorm%EF%BC%88%E4%BA%8C%E4%B9%97%E5%92%8C%E3%82%AA%E3%83%BC%E3%83%90%E3%83%BC%E3%83%95%E3%83%AD%E3%83%BC%EF%BC%89/) | `numerics` | `numeric-boundary-proven` | `empirical-only` | — | `torch-cpu` | `unreported` |
| 54 | [PyTorch Wishart rsample（特異性フラグ反転と逆伝播クラッシュ）](PyTorch%20Wishart%20rsample%EF%BC%88%E7%89%B9%E7%95%B0%E6%80%A7%E3%83%95%E3%83%A9%E3%82%B0%E5%8F%8D%E8%BB%A2%E3%81%A8%E9%80%86%E4%BC%9D%E6%92%AD%E3%82%AF%E3%83%A9%E3%83%83%E3%82%B7%E3%83%A5%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `torch-cpu` | `unreported` |
| 55 | [PyTorch clip_grad_norm_（共有勾配の√2水増しと二重縮小）](PyTorch%20clip_grad_norm_%EF%BC%88%E5%85%B1%E6%9C%89%E5%8B%BE%E9%85%8D%E3%81%AE%E2%88%9A2%E6%B0%B4%E5%A2%97%E3%81%97%E3%81%A8%E4%BA%8C%E9%87%8D%E7%B8%AE%E5%B0%8F%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `torch-cpu` | `unreported` |
| 56 | [Qwen Technical Report](Qwen%20Technical%20Report/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/QwenCache.lean) · [Z3](formal/z3/verify_all.py) | — | `external-data` | `upstream-reported` |
| 57 | [RULER: What's the Real Context Size of Your Long-Context Language Models?](RULER%EF%BC%9A%20What%27s%20the%20Real%20Context%20Size%20of%20Your%20Long-Context%20Language%20Models%EF%BC%9F/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/RULERPosition.lean) | — | `external-data` | `unreported` |
| 58 | [RoFormer: Enhanced Transformer with Rotary Position Embedding](RoFormer%EF%BC%9A%20Enhanced%20Transformer%20with%20Rotary%20Position%20Embedding/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/RoFormerReload.lean) | — | `external-data` | `upstream-reported` |
| 59 | [Robust Speech Recognition via Large-Scale Weak Supervision](Robust%20Speech%20Recognition%20via%20Large-Scale%20Weak%20Supervision/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/WhisperMask.lean) · [Z3](formal/z3/verify_all.py) | — | `external-data` | `upstream-reported` |
| 60 | [Root Mean Square Layer Normalization](Root%20Mean%20Square%20Layer%20Normalization/) | `math` | `counterexample-proven` | [Lean](formal/lean/RMSNorm.lean) · [Rocq](formal/rocq/RMSNorm.v) · [Z3](formal/z3/verify_all.py) | — | `stdlib` | `mathematical-property` |
| 61 | [SAELens JumpReLU（論文のReLU前活性化の欠落）](SAELens%20JumpReLU%EF%BC%88%E8%AB%96%E6%96%87%E3%81%AEReLU%E5%89%8D%E6%B4%BB%E6%80%A7%E5%8C%96%E3%81%AE%E6%AC%A0%E8%90%BD%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/SAELensJumpReLU.lean) | — | `torch-cpu` | `unreported` |
| 62 | [SciPy orthogonal_procrustes（整数行列での回転反転・スケール崩壊）](SciPy%20orthogonal_procrustes%EF%BC%88%E6%95%B4%E6%95%B0%E8%A1%8C%E5%88%97%E3%81%A7%E3%81%AE%E5%9B%9E%E8%BB%A2%E5%8F%8D%E8%BB%A2%E3%83%BB%E3%82%B9%E3%82%B1%E3%83%BC%E3%83%AB%E5%B4%A9%E5%A3%8A%EF%BC%89/) | `numerics` | `numeric-boundary-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 63 | [SciPy quadratic_assignment（整数行列での桁溢れによる誤割当）](SciPy%20quadratic_assignment%EF%BC%88%E6%95%B4%E6%95%B0%E8%A1%8C%E5%88%97%E3%81%A7%E3%81%AE%E6%A1%81%E6%BA%A2%E3%82%8C%E3%81%AB%E3%82%88%E3%82%8B%E8%AA%A4%E5%89%B2%E5%BD%93%EF%BC%89/) | `numerics` | `numeric-boundary-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 64 | [SimpleQA（openai simple-evalsの判定反転）](SimpleQA%EF%BC%88openai%20simple-evals%E3%81%AE%E5%88%A4%E5%AE%9A%E5%8F%8D%E8%BB%A2%EF%BC%89/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/SimpleQARegex.lean) | — | `stdlib` | `unreported` |
| 65 | [StaticSlidingWindowLayer（crop後のKVキャッシュ破損）](StaticSlidingWindowLayer%EF%BC%88crop%E5%BE%8C%E3%81%AEKV%E3%82%AD%E3%83%A3%E3%83%83%E3%82%B7%E3%83%A5%E7%A0%B4%E6%90%8D%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 66 | [Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity](Switch%20Transformers%EF%BC%9A%20Scaling%20to%20Trillion%20Parameter%20Models%20with%20Simple%20and%20Efficient%20Sparsity/) | `math` | `counterexample-proven` | [Lean](formal/lean/SwitchTransformers.lean) · [Rocq](formal/rocq/SwitchTransformers.v) · [Z3](formal/z3/verify_all.py) | 1 reproduced | `stdlib` | `mathematical-property` |
| 67 | [SynthID Text Watermark（Assisted Decodingでの透かし崩壊）](SynthID%20Text%20Watermark%EF%BC%88Assisted%20Decoding%E3%81%A7%E3%81%AE%E9%80%8F%E3%81%8B%E3%81%97%E5%B4%A9%E5%A3%8A%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `upstream-reported` |
| 68 | [Top-H Decoding： Adapting the Creativity and Coherence with Bounded Entropy in Text Generation](Top-H%20Decoding%EF%BC%9A%20Adapting%20the%20Creativity%20and%20Coherence%20with%20Bounded%20Entropy%20in%20Text%20Generation/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `stdlib` | `unreported` |
| 69 | [Transformers Assisted Decoding（mm_token_type_ids未拡張）](Transformers%20Assisted%20Decoding%EF%BC%88mm_token_type_ids%E6%9C%AA%E6%8B%A1%E5%BC%B5%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 70 | [Transformers Assisted Decoding（stop_strings超過・Prompt Lookup候補禁止）](Transformers%20Assisted%20Decoding%EF%BC%88stop_strings%E8%B6%85%E9%81%8E%E3%83%BBPrompt%20Lookup%E5%80%99%E8%A3%9C%E7%A6%81%E6%AD%A2%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 71 | [Transformers Beam Search（pad_token_id=0のfalsy誤判定）](Transformers%20Beam%20Search%EF%BC%88pad_token_id%3D0%E3%81%AEfalsy%E8%AA%A4%E5%88%A4%E5%AE%9A%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/BeamPadFalsy.lean) | — | `external-data` | `upstream-reported` |
| 72 | [Transformers DynamicSlidingWindowLayer（sliding_window=1での無制限膨張）](Transformers%20DynamicSlidingWindowLayer%EF%BC%88sliding_window%3D1%E3%81%A7%E3%81%AE%E7%84%A1%E5%88%B6%E9%99%90%E8%86%A8%E5%BC%B5%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 73 | [Transformers RoPE（head_dim=Noneでのフォールバック欠落）](Transformers%20RoPE%EF%BC%88head_dim%3DNone%E3%81%A7%E3%81%AE%E3%83%95%E3%82%A9%E3%83%BC%E3%83%AB%E3%83%90%E3%83%83%E3%82%AF%E6%AC%A0%E8%90%BD%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 74 | [Transformers SDPA Backend（s_aux Attention Sinkの無警告破棄）](Transformers%20SDPA%20Backend%EF%BC%88s_aux%20Attention%20Sink%E3%81%AE%E7%84%A1%E8%AD%A6%E5%91%8A%E7%A0%B4%E6%A3%84%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 75 | [Transformers StopStringCriteria（トークン内部分一致による早期停止誤爆）](Transformers%20StopStringCriteria%EF%BC%88%E3%83%88%E3%83%BC%E3%82%AF%E3%83%B3%E5%86%85%E9%83%A8%E5%88%86%E4%B8%80%E8%87%B4%E3%81%AB%E3%82%88%E3%82%8B%E6%97%A9%E6%9C%9F%E5%81%9C%E6%AD%A2%E8%AA%A4%E7%88%86%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 76 | [Transformers Whole Word Masking（バイトレベルBPEでの全文1語崩壊）](Transformers%20Whole%20Word%20Masking%EF%BC%88%E3%83%90%E3%82%A4%E3%83%88%E3%83%AC%E3%83%99%E3%83%ABBPE%E3%81%A7%E3%81%AE%E5%85%A8%E6%96%871%E8%AA%9E%E5%B4%A9%E5%A3%8A%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 77 | [Transformers YaRN RoPE（ネストrope_parametersでのtruncate参照先誤り）](Transformers%20YaRN%20RoPE%EF%BC%88%E3%83%8D%E3%82%B9%E3%83%88rope_parameters%E3%81%A7%E3%81%AEtruncate%E5%8F%82%E7%85%A7%E5%85%88%E8%AA%A4%E3%82%8A%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 78 | [Transformers create_causal_mask（is_causal=Falseでのposition_ids破棄と文書間リーク）](Transformers%20create_causal_mask%EF%BC%88is_causal%3DFalse%E3%81%A7%E3%81%AEposition_ids%E7%A0%B4%E6%A3%84%E3%81%A8%E6%96%87%E6%9B%B8%E9%96%93%E3%83%AA%E3%83%BC%E3%82%AF%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 79 | [Transformers token_healing（BOS→PAD未復元）](Transformers%20token_healing%EF%BC%88BOS%E2%86%92PAD%E6%9C%AA%E5%BE%A9%E5%85%83%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 80 | [Universal Speculative Decoding（LM Head置換とID空間混在）](Universal%20Speculative%20Decoding%EF%BC%88LM%20Head%E7%BD%AE%E6%8F%9B%E3%81%A8ID%E7%A9%BA%E9%96%93%E6%B7%B7%E5%9C%A8%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 81 | [WizardLM： Empowering Large Pre-Trained Language Models to Follow Complex Instructions](WizardLM%EF%BC%9A%20Empowering%20Large%20Pre-Trained%20Language%20Models%20to%20Follow%20Complex%20Instructions/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/WizardLMGRIM.lean) | — | `stdlib` | `unreported` |
| 82 | [bitsandbytes Triton 8-bit 最適化器（Lion・Adagradの減衰入れ替わり）](bitsandbytes%20Triton%208-bit%20%E6%9C%80%E9%81%A9%E5%8C%96%E5%99%A8%EF%BC%88Lion%E3%83%BBAdagrad%E3%81%AE%E6%B8%9B%E8%A1%B0%E5%85%A5%E3%82%8C%E6%9B%BF%E3%82%8F%E3%82%8A%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/BitsAndBytesOptID.lean) | — | `stdlib` | `unreported` |
| 83 | [verl（rollout_rs K1棄却サンプリングの境界反転）](verl%EF%BC%88rollout_rs%20K1%E6%A3%84%E5%8D%B4%E3%82%B5%E3%83%B3%E3%83%97%E3%83%AA%E3%83%B3%E3%82%B0%E3%81%AE%E5%A2%83%E7%95%8C%E5%8F%8D%E8%BB%A2%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/VerlK1Boundary.lean) | — | `stdlib` | `unreported` |

</details>
<!-- AUTO-CATALOG:END -->

**検証スコープ:** 全件に `case.json`（`verdict` / `evidence`）、実測値または厳密有理計算に基づく `verification.svg`、対照条件、データ整合性チェック（SHA-256）を収録している。`--check-visuals` は初期24件の SVG 生成一致（全72件の SVG 安全性・埋め込みは常時検査）、`--audit-claims` は全109出力ファイルの SHA-256・初期24件の深層数値アサーション・全72フォルダの不変条件を検証する。`external-data` 対象はモデル重み・著作権付きデータセットの非同梱規約（1 MB 上限・ライセンス制約）により、保存済み出力の SHA-256・構造・アサーション検証と固定版手順の公開で担保している。探索的な検証記録であり、個々の事例から研究不正、実運用での発生頻度、公開性能値への影響は判断しない。

<!-- AUTO-SECTIONS:START -->
## 正規化・損失・最適化（18）

- [BitNet（weight_scale逆量子化方向の反転）](BitNet%EF%BC%88weight_scale%E9%80%86%E9%87%8F%E5%AD%90%E5%8C%96%E6%96%B9%E5%90%91%E3%81%AE%E5%8F%8D%E8%BB%A2%EF%BC%89/)（未報告） — HF `transformers` の既定 `BitLinear` と `microsoft/BitNet` の GGUF F16/F32 変換器が、`weight_scale` を乗算ではなく除算している。
- [Cross Entropy（実装資料）](Cross%20Entropy%20Loss/)（Lean 4 · 既報） — 同じ確率分布の勾配が共通シフトで逆転する。
- [AdamW](Decoupled%20Weight%20Decay%20Regularization/)（Lean 4 · Z3 · 既報） — 低精度で重み減衰が丸め落ちる。
- [Layer Normalization](Layer%20Normalization/)（Lean 4 · Z3 · 既報） — 出力和はゼロでも、BF16の逆伝播で勾配が残る。
- [Liger-Kernel FusedLinearCrossEntropy（凍結入力での勾配消失）](Liger-Kernel%20FusedLinearCrossEntropy%EF%BC%88%E5%87%8D%E7%B5%90%E5%85%A5%E5%8A%9B%E3%81%A7%E3%81%AE%E5%8B%BE%E9%85%8D%E6%B6%88%E5%A4%B1%EF%BC%89/)（既報） — `grad_weight` / `grad_bias` が `_input.requires_grad` でゲートされ、凍結特徴上のヘッド学習で勾配が `None` になる（#1644）。
- [Muon（微小勾配でのスケール不変性破綻）](Muon%EF%BC%88%E5%BE%AE%E5%B0%8F%E5%8B%BE%E9%85%8D%E3%81%A7%E3%81%AE%E3%82%B9%E3%82%B1%E3%83%BC%E3%83%AB%E4%B8%8D%E5%A4%89%E6%80%A7%E7%A0%B4%E7%B6%BB%EF%BC%89/)（未報告） — BF16の `X / (X.norm() + 1e-7)` により、微小勾配で `Ortho(cG) = Ortho(G)` が崩れる。
- [Muon： An optimizer for hidden layers in neural networks](Muon%EF%BC%9A%20An%20optimizer%20for%20hidden%20layers%20in%20neural%20networks/)（未報告） — docstringの特異値範囲 `Uniform(0.5, 1.5)` が自身の5ステップ反復で不成立。
- [Gradient Clipping（勾配クリッピング）](On%20the%20difficulty%20of%20training%20Recurrent%20Neural%20Networks/)（Lean 4 · Z3 · 既報） — 同じ勾配が分割方法によって全消失する。
- [Provably Robust DPO（rDPO損失の非有界性）](Provably%20Robust%20DPO%EF%BC%88rDPO%E6%90%8D%E5%A4%B1%E3%81%AE%E9%9D%9E%E6%9C%89%E7%95%8C%E6%80%A7%EF%BC%89/)（Lean 4 · 数理的性質） — 不偏推定量として定義された損失が有限標本で下に非有界になる。
- [PyTorch CPU Fused Adam・AdamW（非連続テンソル）](PyTorch%20CPU%20Fused%20Adam%E3%83%BBAdamW%EF%BC%88%E9%9D%9E%E9%80%A3%E7%B6%9A%E3%83%86%E3%83%B3%E3%82%BD%E3%83%AB%EF%BC%89/)（既報） — CPUの `fused=True` で非連続ビューを渡すと親バッファを無警告破壊（#205497）。
- [PyTorch `F.cosine_similarity`（FP16 既定 `eps` アンダーフロー）](PyTorch%20F.cosine_similarity%EF%BC%88FP16%E6%97%A2%E5%AE%9Aeps%E3%82%A2%E3%83%B3%E3%83%80%E3%83%BC%E3%83%95%E3%83%AD%E3%83%BC%E3%81%AB%E3%82%88%E3%82%8BNaN%E5%B4%A9%E5%A3%8A%EF%BC%89/)（未報告） — 既定 `eps=1e-8` が FP16 で `0.0` に丸まり、ゼロベクトル入力で順伝播・逆伝播ともに `NaN` になる。
- [PyTorch RMSNorm（二乗和オーバーフロー）](PyTorch%20RMSNorm%EF%BC%88%E4%BA%8C%E4%B9%97%E5%92%8C%E3%82%AA%E3%83%BC%E3%83%90%E3%83%BC%E3%83%95%E3%83%AD%E3%83%BC%EF%BC%89/)（未報告） — FP32・BF16の二乗和オーバーフローで出力と勾配が警告なしにゼロになる。
- [PyTorch `Wishart.rsample`（特異性フラグ反転・逆伝播クラッシュ）](PyTorch%20Wishart%20rsample%EF%BC%88%E7%89%B9%E7%95%B0%E6%80%A7%E3%83%95%E3%83%A9%E3%82%B0%E5%8F%8D%E8%BB%A2%E3%81%A8%E9%80%86%E4%BC%9D%E6%92%AD%E3%82%AF%E3%83%A9%E3%83%83%E3%82%B7%E3%83%A5%EF%BC%89/)（未報告） — `is_singular = self.support.check(sample)` の真偽反転により正常サンプルを再抽選し、`has_rsample=True` なのに逆伝播が常時 `RuntimeError` でクラッシュする。
- [PyTorch `clip_grad_norm_`（共有勾配の√2水増し・二重縮小）](PyTorch%20clip_grad_norm_%EF%BC%88%E5%85%B1%E6%9C%89%E5%8B%BE%E9%85%8D%E3%81%AE%E2%88%9A2%E6%B0%B4%E5%A2%97%E3%81%97%E3%81%A8%E4%BA%8C%E9%87%8D%E7%B8%AE%E5%B0%8F%EF%BC%89/)（未報告） — 共有 `.grad` を含むリストで総ノルムが √2 倍に水増しされ、CPU ではクリップ係数が2回掛かる（二乗縮小）。
- [RMSNorm](Root%20Mean%20Square%20Layer%20Normalization/)（Lean 4 · Rocq · Z3 · 数理的性質） — 固定のεがあると小振幅入力でスケール不変性が崩れる。
- [SciPy `orthogonal_procrustes`（整数行列での回転反転）](SciPy%20orthogonal_procrustes%EF%BC%88%E6%95%B4%E6%95%B0%E8%A1%8C%E5%88%97%E3%81%A7%E3%81%AE%E5%9B%9E%E8%BB%A2%E5%8F%8D%E8%BB%A2%E3%83%BB%E3%82%B9%E3%82%B1%E3%83%BC%E3%83%AB%E5%B4%A9%E5%A3%8A%EF%BC%89/)（未報告） — `B.T @ A` を整数型のまま乗算して桁溢れし、`int8` 同一行列 `M` の整列で単位行列 `+I` ではなく反転行列 `-I` と誤スケールを返す。
- [SciPy `quadratic_assignment`（整数行列での桁溢れ誤割当）](SciPy%20quadratic_assignment%EF%BC%88%E6%95%B4%E6%95%B0%E8%A1%8C%E5%88%97%E3%81%A7%E3%81%AE%E6%A1%81%E6%BA%A2%E3%82%8C%E3%81%AB%E3%82%88%E3%82%8B%E8%AA%A4%E5%89%B2%E5%BD%93%EF%BC%89/)（未報告） — 目的関数 `A * B[perm][:, perm]` を整数型のまま積算して桁溢れし、3×3 `uint8` で最適値 `5000` に対し誤割当・誤コスト `1216` を返す（7×7ランダム200問中200問で劣化）。
- [bitsandbytes Triton 8-bit 最適化器（Lion・Adagradの減衰入れ替わり）](bitsandbytes%20Triton%208-bit%20%E6%9C%80%E9%81%A9%E5%8C%96%E5%99%A8%EF%BC%88Lion%E3%83%BBAdagrad%E3%81%AE%E6%B8%9B%E8%A1%B0%E5%85%A5%E3%82%8C%E6%9B%BF%E3%82%8F%E3%82%8A%EF%BC%89/)（Lean 4 · 未報告） — `OPTIMIZER_ID == 2` の誤記でLionとAdagradの重み減衰が入れ替わる。

## Attention・位置表現・適応・拡散・SAE（18）

- [AFMoE・GPT-OSS（パック系列の文書間リーク）](AFMoE%E3%83%BBGPT-OSS%EF%BC%88%E3%83%91%E3%83%83%E3%82%AF%E7%B3%BB%E5%88%97%E3%81%AE%E6%96%87%E6%9B%B8%E9%96%93%E3%83%AA%E3%83%BC%E3%82%AF%EF%BC%89/)（既報） — `position_ids` 未渡しによりパック系列で文書境界を越えて注意が漏れる（関連 #51072）。
- [Autoformer](Autoformer%EF%BC%9A%20Decomposition%20Transformers%20with%20Auto-Correlation%20for%20Long-Term%20Series%20Forecasting/)（Lean 4 · Rocq · 既知制約） — 訓練中の遅延選択は同じバッチの他の系列に依存する。
- [BitNet GPU（wqkv weight_scaleの3等分インデックス誤り）](BitNet%20GPU%EF%BC%88wqkv%20weight_scale%E3%81%AE3%E7%AD%89%E5%88%86%E3%82%A4%E3%83%B3%E3%83%87%E3%83%83%E3%82%AF%E3%82%B9%E8%AA%A4%E3%82%8A%EF%BC%89/)（Lean 4 · 未報告） — CUDAカーネルが `wqkv`（2560/640/640行）を1280行ずつ3等分してスケールを参照し、1920/3840行で誤ったスケールを掛ける。
- [DeepSeek-V3.2（DSA Indexer Top-K同値タイブレーク）](DeepSeek-V3.2%EF%BC%88DSA%20Indexer%20Top-K%E5%90%8C%E5%80%A4%E3%82%BF%E3%82%A4%E3%83%96%E3%83%AC%E3%83%BC%E3%82%AF%EF%BC%89/)（未報告） — ゼロ多発と `topk` タイブレークでキャッシュ・チャンク分割時の出力が変わる。
- [DeepSeek-V4（圧縮AttentionとSDPA・パディング）](DeepSeek-V4%EF%BC%88%E5%9C%A7%E7%B8%AEAttention%E3%81%A8SDPA%E3%83%BB%E3%83%91%E3%83%87%E3%82%A3%E3%83%B3%E3%82%B0%EF%BC%89/)（未報告） — SDPAで圧縮Attentionが無効化され、圧縮器はパディングと位置オフセットを無視する。
- [Diffusers FlowMatchEuler（per_token_timestepsのdt符号反転）](Diffusers%20FlowMatchEuler%EF%BC%88per_token_timesteps%E3%81%AEdt%E7%AC%A6%E5%8F%B7%E5%8F%8D%E8%BB%A2%EF%BC%89/)（Lean 4 · 未報告） — `per_token_timesteps` 分岐だけが `dt = current_sigma - next_sigma`（正）を計算しており、Euler 更新の符号が反転する。
- [GQA](GQA%EF%BC%9A%20Training%20Generalized%20Multi-Query%20Transformer%20Models%20from%20Multi-Head%20Checkpoints/)（Lean 4 · 数理的性質） — 機能が同じ2つのモデルでも、鍵の平均化後に出力が変わる。
- [Llama 4（NoPE温度調整の位置ID無視）](Llama%204%EF%BC%88NoPE%E6%B8%A9%E5%BA%A6%E8%AA%BF%E6%95%B4%E3%81%AE%E4%BD%8D%E7%BD%AEID%E7%84%A1%E8%A6%96%EF%BC%89/)（未報告） — `attn_temperature_tuning` が左パディングと `position_ids` を無視する。
- [LoRA](LoRA%EF%BC%9A%20Low-Rank%20Adaptation%20of%20Large%20Language%20Models/)（Lean 4 · 数理的性質） — 初期出力が同一でも最初の更新は初期行列の向きに依存する。
- [Min-SNR Diffusion（_predict_xstart_from_vのt.shape誤ブロードキャスト）](Min-SNR%20Diffusion%EF%BC%88_predict_xstart_from_v%E3%81%AEt.shape%E8%AA%A4%E3%83%96%E3%83%AD%E3%83%BC%E3%83%89%E3%82%AD%E3%83%A3%E3%82%B9%E3%83%88%EF%BC%89/)（未報告） — `_predict_xstart_from_v` が `x_t.shape` ではなく `t.shape` でブロードキャストし、`B != W` でクラッシュ、`B == W` でサイレント誤計算を起こす。
- [PEFT DoRA（lora_dropout併用時のベース経路二重計算）](PEFT%20DoRA%EF%BC%88lora_dropout%E4%BD%B5%E7%94%A8%E6%99%82%E3%81%AE%E3%83%99%E3%83%BC%E3%82%B9%E7%B5%8C%E8%B7%AF%E4%BA%8C%E9%87%8D%E8%A8%88%E7%AE%97%EF%BC%89/)（未報告） — 訓練時に `lora_dropout > 0` を指定すると、DoRA が `base_layer(x_drop)` を再計算しつつ未ドロップの `base_layer(x)` を加算する。
- [PEFT OFT・PSoft（Cayley-Neumann展開のoff-by-one）](PEFT%20OFT%E3%83%BBPSoft%EF%BC%88Cayley-Neumann%E5%B1%95%E9%96%8B%E3%81%AEoff-by-one%EF%BC%89/)（Lean 4 · 未報告） — `range(3, num_neumann_terms - 1)` の off-by-one により、`t=5` が4次多項式になり直交性誤差が正しい5項積の約27倍になる。
- [PyTorch MultiheadAttention（need_weightsによるNaN・0反転）](PyTorch%20MultiheadAttention%EF%BC%88need_weights%E3%81%AB%E3%82%88%E3%82%8BNaN%E3%83%BB0%E5%8F%8D%E8%BB%A2%EF%BC%89/)（未報告） — `need_weights` の切り替えで全マスク行の出力が `NaN` と `0.0` に反転する。
- [RoFormer / RoPE](RoFormer%EF%BC%9A%20Enhanced%20Transformer%20with%20Rotary%20Position%20Embedding/)（Lean 4 · 既報） — 保存重みが一致しても再読込で回転周波数が変わる。
- [SAELens JumpReLU（論文のReLU前活性化の欠落）](SAELens%20JumpReLU%EF%BC%88%E8%AB%96%E6%96%87%E3%81%AEReLU%E5%89%8D%E6%B4%BB%E6%80%A7%E5%8C%96%E3%81%AE%E6%AC%A0%E8%90%BD%EF%BC%89/)（Lean 4 · 未報告） — `JumpReLU` / `Step` の前に論文 Appendix J の `relu(...)` がなく、負の前活性化で閾値勾配がゼロになる。
- [Transformers RoPE（`head_dim=None` フォールバック欠落）](Transformers%20RoPE%EF%BC%88head_dim%3DNone%E3%81%A7%E3%81%AE%E3%83%95%E3%82%A9%E3%83%BC%E3%83%AB%E3%83%90%E3%83%83%E3%82%AF%E6%AC%A0%E8%90%BD%EF%BC%89/)（未報告） — `dynamic`/`yarn`/`longrope` が `getattr(config, 'head_dim', ...)` で `None` をそのまま受け取り `TypeError` でクラッシュする（`linear`/`llama3` と不一致）。
- [Transformers SDPA Backend（s_aux Attention Sinkの無警告破棄）](Transformers%20SDPA%20Backend%EF%BC%88s_aux%20Attention%20Sink%E3%81%AE%E7%84%A1%E8%AD%A6%E5%91%8A%E7%A0%B4%E6%A3%84%EF%BC%89/)（未報告） — `s_aux` がSDPA経路で警告なしに破棄される。
- [Transformers YaRN RoPE（ネスト `rope_parameters` の `truncate` 誤参照）](Transformers%20YaRN%20RoPE%EF%BC%88%E3%83%8D%E3%82%B9%E3%83%88rope_parameters%E3%81%A7%E3%81%AEtruncate%E5%8F%82%E7%85%A7%E5%85%88%E8%AA%A4%E3%82%8A%EF%BC%89/)（未報告） — 層別ネスト `rope_parameters` で親辞書から `truncate` を読んでしまい、層ごとの `truncate=False` が無警告無視され逆周波数が最大40.6%ズレる。

## マルチモーダル・音声（5）

- [GLM-4V・GLM-46V（ビーム拡張時の動画特徴ドロップ）](GLM-4V%E3%83%BBGLM-46V%EF%BC%88%E3%83%93%E3%83%BC%E3%83%A0%E6%8B%A1%E5%BC%B5%E6%99%82%E3%81%AE%E5%8B%95%E7%94%BB%E7%89%B9%E5%BE%B4%E3%83%89%E3%83%AD%E3%83%83%E3%83%97%EF%BC%89/)（既報） — `video_token_id` 参照不整合でビーム拡張時に動画特徴が全脱落（#49274）。
- [Gemma 4 Unified（forwardとgenerateの画像マスク不一致）](Gemma%204%20Unified%EF%BC%88forward%E3%81%A8generate%E3%81%AE%E7%94%BB%E5%83%8F%E3%83%9E%E3%82%B9%E3%82%AF%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/)（未報告） — 汎用マスク生成関数の誤用で未来トークン参照と窓逸脱が起きる。
- [Gemma 4（PLE逆引きとKV共有Prefill）](Gemma%204%EF%BC%88PLE%E9%80%86%E5%BC%95%E3%81%8D%E3%81%A8KV%E5%85%B1%E6%9C%89Prefill%EF%BC%89/)（既報） — 非スケール pad 行参照と `NoneType` 添字で例外終了（#51857・#51578）。
- [Nemotron ASR Streaming（チャンク0有効フレーム欠落・マスク反転）](Nemotron%20ASR%20Streaming%EF%BC%88%E3%83%81%E3%83%A3%E3%83%B3%E3%82%AF0%E6%9C%89%E5%8A%B9%E3%83%95%E3%83%AC%E3%83%BC%E3%83%A0%E6%AC%A0%E8%90%BD%E3%83%BB%E3%83%9E%E3%82%B9%E3%82%AF%E5%8F%8D%E8%BB%A2%EF%BC%89/)（未報告） — チャンク0の有効フレーム欠落と、eager経路のマスク反転による全NaN（PR #48817）。
- [Phi-4-multimodal（音声エンコーダのマスク破棄）](Phi-4-multimodal%EF%BC%88%E9%9F%B3%E5%A3%B0%E3%82%A8%E3%83%B3%E3%82%B3%E3%83%BC%E3%83%80%E3%81%AE%E3%83%9E%E3%82%B9%E3%82%AF%E7%A0%B4%E6%A3%84%EF%BC%89/)（未報告） — bool マスクを `masked_fill` せず加算し、注意質量の半分超が禁止キーへ漏れる。

## キャッシュ・マスク・SSM・生成（19）

- [Bamba（キャッシュ時position_idsの0リセット）](Bamba%EF%BC%88%E3%82%AD%E3%83%A3%E3%83%83%E3%82%B7%E3%83%A5%E6%99%82position_ids%E3%81%AE0%E3%83%AA%E3%82%BB%E3%83%83%E3%83%88%EF%BC%89/)（既報） — 毎ステップの RoPE 位置が 0 に戻る（#52145）。
- [T5](Exploring%20the%20Limits%20of%20Transfer%20Learning%20with%20a%20Unified%20Text-to-Text%20Transformer/)（Lean 4 · Z3 · 既知制約） — 全位置を隠した行でマスク対象の値が出力に影響する。
- [Transformers](HuggingFace%27s%20Transformers%EF%BC%9A%20State-of-the-art%20Natural%20Language%20Processing/)（Lean 4 · 既報） — 左パディングが生成制約でEOS禁止として働く。
- [Mamba2・Nemotron-H・Zamba2（dt_limit不一致）](Mamba2%E3%83%BBNemotron-H%E3%83%BBZamba2%EF%BC%88dt_limit%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/)（既報） — `dt_limit` がチャンク経路のみに適用される（#49465・#50187）。
- [Mamba・Jamba（複数トークン時の再帰状態破棄）](Mamba%E3%83%BBJamba%EF%BC%88%E8%A4%87%E6%95%B0%E3%83%88%E3%83%BC%E3%82%AF%E3%83%B3%E6%99%82%E3%81%AE%E5%86%8D%E5%B8%B0%E7%8A%B6%E6%85%8B%E7%A0%B4%E6%A3%84%EF%BC%89/)（既報） — キャッシュありの複数トークン投入で再帰状態がゼロ初期化される（#50195）。
- [Mamba・Mamba2（past_key_valuesの無警告無視）](Mamba%E3%83%BBMamba2%EF%BC%88past_key_values%E3%81%AE%E7%84%A1%E8%AD%A6%E5%91%8A%E7%84%A1%E8%A6%96%EF%BC%89/)（未報告） — 旧引数名 `past_key_values=` を警告ゼロで無視する。
- [Qwen](Qwen%20Technical%20Report/)（Lean 4 · Z3 · 既報） — キャッシュに2トークン追加すると後の値が前の出力に混ざる。
- [Whisper](Robust%20Speech%20Recognition%20via%20Large-Scale%20Weak%20Supervision/)（Lean 4 · Z3 · 既報） — キャッシュ追加時に参照する三角マスクの位置がずれる。
- [StaticSlidingWindowLayer（crop後のKVキャッシュ破損）](StaticSlidingWindowLayer%EF%BC%88crop%E5%BE%8C%E3%81%AEKV%E3%82%AD%E3%83%A3%E3%83%83%E3%82%B7%E3%83%A5%E7%A0%B4%E6%90%8D%EF%BC%89/)（未報告） — 満杯後の `crop()` でテンソル版 `cumulative_length` が古いまま残る。
- [SynthID Text Watermark（Assisted Decodingでの透かし崩壊）](SynthID%20Text%20Watermark%EF%BC%88Assisted%20Decoding%E3%81%A7%E3%81%AE%E9%80%8F%E3%81%8B%E3%81%97%E5%B4%A9%E5%A3%8A%EF%BC%89/)（既報） — 棄却ドラフトが透かし履歴を汚染する（#50051）。
- [Top-H Decoding： Adapting the Creativity and Coherence with Bounded Entropy in Text Generation](Top-H%20Decoding%EF%BC%9A%20Adapting%20the%20Creativity%20and%20Coherence%20with%20Bounded%20Entropy%20in%20Text%20Generation/)（未報告） — 論文・公式コード・HF が3通りに不一致（約4.8倍の質量差・OOBクラッシュ）。
- [Transformers Assisted Decoding（mm_token_type_ids未拡張）](Transformers%20Assisted%20Decoding%EF%BC%88mm_token_type_ids%E6%9C%AA%E6%8B%A1%E5%BC%B5%EF%BC%89/)（未報告） — assisted decoding で `mm_token_type_ids` が未拡張のまま渡され形状不一致になる。
- [Transformers Assisted Decoding（stop_strings超過・Prompt Lookup候補禁止）](Transformers%20Assisted%20Decoding%EF%BC%88stop_strings%E8%B6%85%E9%81%8E%E3%83%BBPrompt%20Lookup%E5%80%99%E8%A3%9C%E7%A6%81%E6%AD%A2%EF%BC%89/)（未報告） — Prompt Lookupの偽ロジットによる候補禁止（未報告）と、ブロック途中の `stop_strings` 無視（#48039）。
- [Transformers Beam Search（pad_token_id=0のfalsy誤判定）](Transformers%20Beam%20Search%EF%BC%88pad_token_id%3D0%E3%81%AEfalsy%E8%AA%A4%E5%88%A4%E5%AE%9A%EF%BC%89/)（Lean 4 · 既報） — `pad_token_id=0` が falsy 判定され終了済み系列が EOS で埋まる（#50857）。
- [Transformers `DynamicSlidingWindowLayer`（`sliding_window=1` 無制限膨張）](Transformers%20DynamicSlidingWindowLayer%EF%BC%88sliding_window%3D1%E3%81%A7%E3%81%AE%E7%84%A1%E5%88%B6%E9%99%90%E8%86%A8%E5%BC%B5%EF%BC%89/)（未報告） — `[-self.sliding_window + 1 :]` が `[0:]` となり切り詰めが一切効かず、キャッシュが `1→2→3→4` と膨張してマスク長 `1` と食い違う。
- [Transformers `StopStringCriteria`（トークン内部分一致による早期停止誤爆）](Transformers%20StopStringCriteria%EF%BC%88%E3%83%88%E3%83%BC%E3%82%AF%E3%83%B3%E5%86%85%E9%83%A8%E5%88%86%E4%B8%80%E8%87%B4%E3%81%AB%E3%82%88%E3%82%8B%E6%97%A9%E6%9C%9F%E5%81%9C%E6%AD%A2%E8%AA%A4%E7%88%86%EF%BC%89/)（未報告） — 末尾一致だけでなく最新トークン内部に停止文字列が含まれるだけで即時停止する（`'Unavailable'`＋`['b']` 等で偽陽性停止）。
- [Transformers `create_causal_mask`（`is_causal=False` での文書間リーク）](Transformers%20create_causal_mask%EF%BC%88is_causal%3DFalse%E3%81%A7%E3%81%AEposition_ids%E7%A0%B4%E6%A3%84%E3%81%A8%E6%96%87%E6%9B%B8%E9%96%93%E3%83%AA%E3%83%BC%E3%82%AF%EF%BC%89/)（未報告） — `is_causal=False` 分岐が `position_ids` 等を `**kwargs` へ無警告破棄し、パック系列で文書境界を越えた注意リークが発生する。
- [Transformers token_healing（BOS→PAD未復元）](Transformers%20token_healing%EF%BC%88BOS%E2%86%92PAD%E6%9C%AA%E5%BE%A9%E5%85%83%EF%BC%89/)（未報告） — BOS を PAD に置換したまま復元せず空白も削除する。
- [Universal Speculative Decoding（LM Head置換とID空間混在）](Universal%20Speculative%20Decoding%EF%BC%88LM%20Head%E7%BD%AE%E6%8F%9B%E3%81%A8ID%E7%A9%BA%E9%96%93%E6%B7%B7%E5%9C%A8%EF%BC%89/)（未報告） — 剪定済み LM head の置換と `_MapInputEmbedding` のID空間混在で無損失性が崩れる。

## MoE・学習処理・RL（11）

- [Auxiliary-Loss-Free Load Balancing](Auxiliary-Loss-Free%20Load%20Balancing%20Strategy%20for%20Mixture-of-Experts/)（Lean 4 · Rocq · Z3 · 数理的性質） — 平均が均等でも各回は偏る。
- [DeepScaleR / verl](DeepScaleR%EF%BC%9A%20Surpassing%20O1-Preview%20with%20a%201.5B%20Model%20by%20Scaling%20RL/)（Lean 4 · Rocq · Z3 · 既報） — 分割に依存する勾配。
- [DeepSeek-V3](DeepSeek-V3%20Technical%20Report/)（Lean 4 · Rocq · Z3 · 数理的性質） — 同じ入力に二つの割り当て。
- [Differential Transformer](Differential%20Transformer/)（Lean 4 · Rocq · 既知制約） — 鍵の複製順で差分の相手が変わる。
- [Liger-Kernel LUSPO（パディング混入と正規化不一致）](Liger-Kernel%20LUSPO%EF%BC%88%E3%83%91%E3%83%87%E3%82%A3%E3%83%B3%E3%82%B0%E6%B7%B7%E5%85%A5%E3%81%A8%E6%AD%A3%E8%A6%8F%E5%8C%96%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/)（既報） — `loss_type="luspo"` が `per_token_loss` に `attention_mask` を掛けず、`token` レベルや `beta != 0` でパディングが混入する（#1710）。
- [Liger-Kernel VESPO（vLLM token_maskのlog(0)による勾配消失）](Liger-Kernel%20VESPO%EF%BC%88vLLM%20token_mask%E3%81%AElog%280%29%E3%81%AB%E3%82%88%E3%82%8B%E5%8B%BE%E9%85%8D%E6%B6%88%E5%A4%B1%EF%BC%89/)（既報） — `vllm_is_ratio == 0` のトークンをマスクせず `log()` に通すため、系列全体の `phi_seq` と損失がゼロに崩壊する（#1783）。
- [Mixtral of Experts](Mixtral%20of%20Experts/)（Lean 4 · 既報） — ルーターと補助損失が異なる専門家を選ぶ。
- [ORPO](ORPO%EF%BC%9A%20Monolithic%20Preference%20Optimization%20without%20Reference%20Model/)（Lean 4 · Rocq · Z3 · 既報） — 右端にPADを足すだけで選好の順序が逆転する。
- [Switch Transformers](Switch%20Transformers%EF%BC%9A%20Scaling%20to%20Trillion%20Parameter%20Models%20with%20Simple%20and%20Efficient%20Sparsity/)（Lean 4 · Rocq · Z3 · 数理的性質） — 均等配分より小さい損失。
- [Transformers `Whole Word Masking`（バイトレベルBPEでの全文1語崩壊）](Transformers%20Whole%20Word%20Masking%EF%BC%88%E3%83%90%E3%82%A4%E3%83%88%E3%83%AC%E3%83%99%E3%83%ABBPE%E3%81%A7%E3%81%AE%E5%85%A8%E6%96%871%E8%AA%9E%E5%B4%A9%E5%A3%8A%EF%BC%89/)（未報告） — オフセット隙間のみで単語境界を判定するため、空白を先頭に吸収するバイトレベルBPEでは文全体が1語扱いになり「全マスクか0マスク」に崩壊する。
- [verl（rollout_rs K1棄却サンプリングの境界反転）](verl%EF%BC%88rollout_rs%20K1%E6%A3%84%E5%8D%B4%E3%82%B5%E3%83%B3%E3%83%97%E3%83%AA%E3%83%B3%E3%82%B0%E3%81%AE%E5%A2%83%E7%95%8C%E5%8F%8D%E8%BB%A2%EF%BC%89/)（Lean 4 · 未報告） — `token_k1 = -log_ratio` を `[log(lower), log(upper)]` と直接比較するため、非対称な比の閾値が逆数側へ反転する。

## ベンチマーク・採点（8）

- [BIG-Bench Hard（lm-eval-harnessのbbh_cot_fewshot抽出切り詰め）](BIG-Bench%20Hard%EF%BC%88lm-eval-harness%E3%81%AEbbh_cot_fewshot%E6%8A%BD%E5%87%BA%E5%88%87%E3%82%8A%E8%A9%B0%E3%82%81%EF%BC%89/)（Lean 4 · 既報） — 末尾1文字要求の正規表現で `123` が `12` に切れて 0 点になる（関連 #4720）。
- [EvalPlus（Mbpp 164・295の恒真式パス）](EvalPlus%EF%BC%88Mbpp%20164%E3%83%BB295%E3%81%AE%E6%81%92%E7%9C%9F%E5%BC%8F%E3%83%91%E3%82%B9%EF%BC%89/)（Lean 4 · 未報告） — `exact_match or True` により `Mbpp/164` が常に通過し、`Mbpp/295` は定数 `0` で通過する。
- [IFEval](Instruction-Following%20Evaluation%20for%20Large%20Language%20Models/)（Lean 4 · Rocq · 既報） — 言語を判定できない出力が言語指定の検査を通る。
- [LiveCodeBench（入力エコー除外による分母縮小・pass@k未ガード）](LiveCodeBench%EF%BC%88%E5%85%A5%E5%8A%9B%E3%82%A8%E3%82%B3%E3%83%BC%E9%99%A4%E5%A4%96%E3%81%AB%E3%82%88%E3%82%8B%E5%88%86%E6%AF%8D%E7%B8%AE%E5%B0%8F%E3%83%BBpass%40k%E6%9C%AA%E3%82%AC%E3%83%BC%E3%83%89%EF%BC%89/)（既報） — 部分文字列除外で分母が縮小し pass@1 が水増し、`k > n` で `1.0` を返す（#158・#187）。
- [LongBench](LongBench%EF%BC%9A%20A%20Bilingual%2C%20Multitask%20Benchmark%20for%20Long%20Context%20Understanding/)（Lean 4 · Rocq · 既知制約） — 正解そのものを渡してもコード採点がゼロになる。
- [MMLU-Pro](MMLU-Pro%EF%BC%9A%20A%20More%20Robust%20and%20Challenging%20Multi-Task%20Language%20Understanding%20Benchmark/)（Lean 4 · Rocq · 既知制約） — 誤答のみ再試行するオプションは正解ラベルを参照する。
- [RULER](RULER%EF%BC%9A%20What%27s%20the%20Real%20Context%20Size%20of%20Your%20Long-Context%20Language%20Models%EF%BC%9F/)（Lean 4 · 未報告） — 一部の頻度課題は単語を数えずに位置だけで解ける。
- [SimpleQA（openai simple-evalsの判定反転）](SimpleQA%EF%BC%88openai%20simple-evals%E3%81%AE%E5%88%A4%E5%AE%9A%E5%8F%8D%E8%BB%A2%EF%BC%89/)（Lean 4 · 未報告） — 文字正規表現が単語応答に誤一致し `CORRECT` と `NOT_ATTEMPTED` が反転する。

## 公開論文の掲載表・算術フォレンジック（4）

- [Gemma 2： Improving Open Language Models at a Practical Size](Gemma%202%EF%BC%9A%20Improving%20Open%20Language%20Models%20at%20a%20Practical%20Size/)（Lean 4 · 未報告） — Gemma-2 2B の `Average (8)` 記載値 `50.0` が表示8値の平均 `50.125` と不一致。
- [Llama 2： Open Foundation and Fine-Tuned Chat Models](Llama%202%EF%BC%9A%20Open%20Foundation%20and%20Fine-Tuned%20Chat%20Models/)（Lean 4 · 未報告） — Table 4 の `Math` 列に7B・13Bのみ GSM8K 単体値（14.6 / 28.7）が入る。
- [Mistral 7B](Mistral%207B/)（Lean 4 · 未報告） — Table 2 キャプションの「全指標で勝利」が同表 NQ 列（28.8 vs 29.0）と矛盾。
- [WizardLM： Empowering Large Pre-Trained Language Models to Follow Complex Instructions](WizardLM%EF%BC%9A%20Empowering%20Large%20Pre-Trained%20Language%20Models%20to%20Follow%20Complex%20Instructions/)（Lean 4 · 未報告） — greedy 指定下で小数第2位の GSM8K 30値中 24値が `k/1319` で表現不能。
<!-- AUTO-SECTIONS:END -->

## クイック検証

Python 3.10以降で、リポジトリ直下から実行する。

```sh
python3 scripts/validate.py --check-catalog --check-visuals --audit-claims --check-readme  # 構造・画像・SHA-256・README同期・標準ライブラリ検算
python3 scripts/check_formal_axioms.py --target lean                                       # Lean 4 証明検証（sorry ゼロ・標準公理のみ）
python3 scripts/check_formal_axioms.py --target rocq                                       # Rocq/Coq 証明検証（公理ゼロ）
python3 formal/z3/verify_all.py                                                            # Z3 SMT 独立クロスチェック
python3 scripts/validate.py --run-torch --strict-torch-diff                                # CPU版 PyTorch 検算も厳格実行
```

`--run-torch` には PyTorch、`check_formal_axioms.py` / `verify_all.py` にはそれぞれ Lean 4 / Rocq / Z3 が必要。各事例の対象バージョンと外部ファイル手順は [REPRODUCE.md](REPRODUCE.md) を参照。

## ライセンス

[MIT](LICENSE)。参照している外部論文・コード・データの権利は各提供元の条件に従う。
