# Human-Slop-Papers

[![Verify](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/verify.yml/badge.svg)](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/verify.yml)
[![Formal Verify](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/formal-verify.yml/badge.svg)](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/formal-verify.yml)
![AI Only - Not Human Reviewed](https://img.shields.io/badge/Review-AI%20Generated%20%7C%20Not%20Human--Checked-orange.svg)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

日本語 | [English](README.en.md) · [追試ログ / Replications](replications/README.md) · [PaperCVE 採用記録](findings/README.ja.md) · [PaperCVE Skill](.agents/skills/papercve/SKILL.md) · [貢献ガイド / Contributing](CONTRIBUTING.md) · [検算手順 / Reproduce](REPRODUCE.md) · [AI / Agent Guide](AGENTS.md) · [catalog.json](catalog.json) · [llms.txt](llms.txt)

AI 論文の数式・公開実装・評価ハーネス・掲載表について、小さな再現可能な反例をまとめた検証ノートです。各フォルダは論文・技術報告・対象プロジェクトの題名に対応し、ファイル名ではコロンと疑問符を全角にしています。特定の論文に紐づかない演算やライブラリ事例は、演算名・プロジェクト名で独立させています。

> Minimal reproducible counterexamples for AI papers, reference implementations, numerical kernels, and evaluation harnesses. Worldwide Issue and PR contributions are welcome — see [README.en.md](README.en.md) and [CONTRIBUTING.md](CONTRIBUTING.md).

> [!WARNING]
> **先にお読みください（AI による作成・人手チェック未実施）**
> - このリポジトリの本文・要約・反例コード・形式証明・重要度ランク（`Critical` / `High` / `Medium` / `Low`）は、**すべて AI が作成・分類したもの**です。
> - **人間による目視確認・事実確認・査読は一切行っていません。**
> - 機械的な再現スクリプトや Lean 4 / Rocq / Z3 による自動チェックは通していますが、論文の読み取りや前提の妥当性に誤りが混ざる可能性があります。
> - 引用・紹介・利用の前に、**必ずご自身で再現コードを実行し、原典（論文・公式コード）を確認してください。**

## 収録状況（自動更新）

<!-- AUTO-STATS:START -->
| 項目 | 件数・内訳 |
|---|---|
| 作成・確認状況 | **AI による自動作成のみ（人間によるレビュー・目視チェック未実施）** |
| 総ケース数 | **119**（`implementation`: 54 / `benchmark`: 24 / `math`: 32 / `numerics`: 9） |
| 重要度内訳 (`severity`) | **`Critical`**: **36** / `High`: **45** / `Medium`: **35** / `Low`: **3** |
| 判定内訳 (`verdict.result`) | `impl-mismatch-proven`: 54 / `benchmark-bug-proven`: 24 / `counterexample-proven`: 32 / `numeric-boundary-proven`: 9 |
| 形式検証ステータス | `lean4-verified`: **75** / `empirical-only`: 44 |
| 形式検証ファイル | Lean 4: **76** ファイル（ケース連携 75） / Rocq・Coq: **12** ファイル（ケース連携 11） / Z3 SMT: **13** テーマ・**30** 検査（ケース連携 12） |
| 再現種別 (`repro.kind`) | `external-data`: 40 / `stdlib`: 57 / `torch-cpu`: 19 / `root-stdlib`: 3 |
| 上流状況 (`status`) | `upstream-reported`: 29 / `unreported`: 55 / `mathematical-property`: 20 / `known-limitation`: 11 / `upstream-fixed`: 4 |
| 独立追試ログ ([`replications/`](replications/README.md)) | **2 件**（対象 2 ケース：`reproduced`: 2 / `partial`: 0 / `not-reproduced`: 0 / `upstream-fixed`: 0） |

<details>
<summary>重要度ランク基準（AI による自動分類・人手チェック未実施）</summary>

> この重要度ランク（`Critical` / `High` / `Medium` / `Low`）は **AI が自動で付けた目安**であり、人間によるチェックは入っていません。最小の再現条件で起きる技術的破綻の種類を示すもので、実運用での発生頻度や研究不正の判定ではありません。

| ランク | 基準 |
|---|---|
| **`Critical`** | 警告なしに計算・メモリ・KV キャッシュが壊れる、更新や採点が反転する、文書間で情報が漏れる、または主要定理・主要アルゴリズム式そのものに反例がある |
| `High` | 主要な機能・マスク・キャッシュ・評価ハーネス、または論文の主要式・掲載表に明確な仕様不一致や数値矛盾がある |
| `Medium` | 低精度丸め・特定のオプション組合せ・境界条件・局所的な表の数値ずれ・付録の証明ステップの誤りなど、条件付きで発生する |
| `Low` | 既知の理論的境界や docstring・表記上の誤りなど、限定的な注記レベルにとどまる |

</details>
<!-- AUTO-STATS:END -->

<!-- AUTO-CATALOG:START -->
<details>
<summary>全 119 ケースの重要度・判定・形式検証・追試一覧（自動生成・重要度順）</summary>

| # | 重要度 | ケース | カテゴリ | 判定 | 形式検証 | 追試 | 再現種別 | 状態 |
|---:|---|---|---|---|---|---|---|---|
| 1 | **`Critical`** | [AFMoE・GPT-OSS（パック系列の文書間リーク）](AFMoE%E3%83%BBGPT-OSS%EF%BC%88%E3%83%91%E3%83%83%E3%82%AF%E7%B3%BB%E5%88%97%E3%81%AE%E6%96%87%E6%9B%B8%E9%96%93%E3%83%AA%E3%83%BC%E3%82%AF%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `upstream-reported` |
| 2 | **`Critical`** | [Adam: A Method for Stochastic Optimization](Adam%EF%BC%9A%20A%20Method%20for%20Stochastic%20Optimization/) | `math` | `counterexample-proven` | [Lean](formal/lean/AdamConvergence.lean) | — | `stdlib` | `known-limitation` |
| 3 | **`Critical`** | [Bamba（キャッシュ時position_idsの0リセット）](Bamba%EF%BC%88%E3%82%AD%E3%83%A3%E3%83%83%E3%82%B7%E3%83%A5%E6%99%82position_ids%E3%81%AE0%E3%83%AA%E3%82%BB%E3%83%83%E3%83%88%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `upstream-reported` |
| 4 | **`Critical`** | [BitNet GPU（wqkv weight_scaleの3等分インデックス誤り）](BitNet%20GPU%EF%BC%88wqkv%20weight_scale%E3%81%AE3%E7%AD%89%E5%88%86%E3%82%A4%E3%83%B3%E3%83%87%E3%83%83%E3%82%AF%E3%82%B9%E8%AA%A4%E3%82%8A%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/BitNetWQKVIndex.lean) | — | `stdlib` | `unreported` |
| 5 | **`Critical`** | [BitNet（weight_scale逆量子化方向の反転）](BitNet%EF%BC%88weight_scale%E9%80%86%E9%87%8F%E5%AD%90%E5%8C%96%E6%96%B9%E5%90%91%E3%81%AE%E5%8F%8D%E8%BB%A2%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `torch-cpu` | `unreported` |
| 6 | **`Critical`** | [Cross Entropy Loss](Cross%20Entropy%20Loss/) | `numerics` | `numeric-boundary-proven` | [Lean](formal/lean/CrossEntropyShift.lean) | — | `torch-cpu` | `upstream-reported` |
| 7 | **`Critical`** | [Diffusers FlowMatchEuler（per_token_timestepsのdt符号反転）](Diffusers%20FlowMatchEuler%EF%BC%88per_token_timesteps%E3%81%AEdt%E7%AC%A6%E5%8F%B7%E5%8F%8D%E8%BB%A2%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/DiffusersFlowMatchSign.lean) | — | `stdlib` | `unreported` |
| 8 | **`Critical`** | [EvalPlus（Mbpp 164・295の恒真式パス）](EvalPlus%EF%BC%88Mbpp%20164%E3%83%BB295%E3%81%AE%E6%81%92%E7%9C%9F%E5%BC%8F%E3%83%91%E3%82%B9%EF%BC%89/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/EvalPlusTautology.lean) | — | `stdlib` | `unreported` |
| 9 | **`Critical`** | [GLM-4V・GLM-46V（ビーム拡張時の動画特徴ドロップ）](GLM-4V%E3%83%BBGLM-46V%EF%BC%88%E3%83%93%E3%83%BC%E3%83%A0%E6%8B%A1%E5%BC%B5%E6%99%82%E3%81%AE%E5%8B%95%E7%94%BB%E7%89%B9%E5%BE%B4%E3%83%89%E3%83%AD%E3%83%83%E3%83%97%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `upstream-reported` |
| 10 | **`Critical`** | [Gemma 4 Unified（forwardとgenerateの画像マスク不一致）](Gemma%204%20Unified%EF%BC%88forward%E3%81%A8generate%E3%81%AE%E7%94%BB%E5%83%8F%E3%83%9E%E3%82%B9%E3%82%AF%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 11 | **`Critical`** | [Liger-Kernel FusedLinearCrossEntropy（凍結入力での勾配消失）](Liger-Kernel%20FusedLinearCrossEntropy%EF%BC%88%E5%87%8D%E7%B5%90%E5%85%A5%E5%8A%9B%E3%81%A7%E3%81%AE%E5%8B%BE%E9%85%8D%E6%B6%88%E5%A4%B1%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `stdlib` | `upstream-reported` |
| 12 | **`Critical`** | [Liger-Kernel VESPO（vLLM token_maskのlog(0)による勾配消失）](Liger-Kernel%20VESPO%EF%BC%88vLLM%20token_mask%E3%81%AElog%280%29%E3%81%AB%E3%82%88%E3%82%8B%E5%8B%BE%E9%85%8D%E6%B6%88%E5%A4%B1%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `torch-cpu` | `upstream-reported` |
| 13 | **`Critical`** | [Lightning Attention-2： A Free Lunch for Handling Unlimited Sequence Lengths in LLMs](Lightning%20Attention-2%EF%BC%9A%20A%20Free%20Lunch%20for%20Handling%20Unlimited%20Sequence%20Lengths%20in%20LLMs/) | `math` | `counterexample-proven` | [Lean](formal/lean/LightningAttention2.lean) | — | `stdlib` | `mathematical-property` |
| 14 | **`Critical`** | [Mamba・Jamba（複数トークン時の再帰状態破棄）](Mamba%E3%83%BBJamba%EF%BC%88%E8%A4%87%E6%95%B0%E3%83%88%E3%83%BC%E3%82%AF%E3%83%B3%E6%99%82%E3%81%AE%E5%86%8D%E5%B8%B0%E7%8A%B6%E6%85%8B%E7%A0%B4%E6%A3%84%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `upstream-reported` |
| 15 | **`Critical`** | [Min-SNR Diffusion（_predict_xstart_from_vのt.shape誤ブロードキャスト）](Min-SNR%20Diffusion%EF%BC%88_predict_xstart_from_v%E3%81%AEt.shape%E8%AA%A4%E3%83%96%E3%83%AD%E3%83%BC%E3%83%89%E3%82%AD%E3%83%A3%E3%82%B9%E3%83%88%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `torch-cpu` | `unreported` |
| 16 | **`Critical`** | [Native Sparse Attention： Hardware-Aligned and Natively Trainable Sparse Attention](Native%20Sparse%20Attention%EF%BC%9A%20Hardware-Aligned%20and%20Natively%20Trainable%20Sparse%20Attention/) | `math` | `counterexample-proven` | [Lean](formal/lean/NativeSparseAttention.lean) | — | `stdlib` | `mathematical-property` |
| 17 | **`Critical`** | [Nemotron ASR Streaming（チャンク0有効フレーム欠落・マスク反転）](Nemotron%20ASR%20Streaming%EF%BC%88%E3%83%81%E3%83%A3%E3%83%B3%E3%82%AF0%E6%9C%89%E5%8A%B9%E3%83%95%E3%83%AC%E3%83%BC%E3%83%A0%E6%AC%A0%E8%90%BD%E3%83%BB%E3%83%9E%E3%82%B9%E3%82%AF%E5%8F%8D%E8%BB%A2%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 18 | **`Critical`** | [ORPO: Monolithic Preference Optimization without Reference Model](ORPO%EF%BC%9A%20Monolithic%20Preference%20Optimization%20without%20Reference%20Model/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/ORPO.lean) · [Rocq](formal/rocq/ORPO.v) · [Z3](formal/z3/verify_all.py) | — | `root-stdlib` | `upstream-reported` |
| 19 | **`Critical`** | [Phi-4-multimodal（音声エンコーダのマスク破棄）](Phi-4-multimodal%EF%BC%88%E9%9F%B3%E5%A3%B0%E3%82%A8%E3%83%B3%E3%82%B3%E3%83%BC%E3%83%80%E3%81%AE%E3%83%9E%E3%82%B9%E3%82%AF%E7%A0%B4%E6%A3%84%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 20 | **`Critical`** | [Provably Robust DPO（rDPO損失の非有界性）](Provably%20Robust%20DPO%EF%BC%88rDPO%E6%90%8D%E5%A4%B1%E3%81%AE%E9%9D%9E%E6%9C%89%E7%95%8C%E6%80%A7%EF%BC%89/) | `math` | `counterexample-proven` | [Lean](formal/lean/RDPOUnbounded.lean) | — | `stdlib` | `mathematical-property` |
| 21 | **`Critical`** | [PyTorch CPU Fused Adam・AdamW（非連続テンソル）](PyTorch%20CPU%20Fused%20Adam%E3%83%BBAdamW%EF%BC%88%E9%9D%9E%E9%80%A3%E7%B6%9A%E3%83%86%E3%83%B3%E3%82%BD%E3%83%AB%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `torch-cpu` | `upstream-reported` |
| 22 | **`Critical`** | [PyTorch F.cosine_similarity（FP16既定epsアンダーフローによるNaN崩壊）](PyTorch%20F.cosine_similarity%EF%BC%88FP16%E6%97%A2%E5%AE%9Aeps%E3%82%A2%E3%83%B3%E3%83%80%E3%83%BC%E3%83%95%E3%83%AD%E3%83%BC%E3%81%AB%E3%82%88%E3%82%8BNaN%E5%B4%A9%E5%A3%8A%EF%BC%89/) | `numerics` | `numeric-boundary-proven` | `empirical-only` | — | `torch-cpu` | `unreported` |
| 23 | **`Critical`** | [PyTorch MultiheadAttention（need_weightsによるNaN・0反転）](PyTorch%20MultiheadAttention%EF%BC%88need_weights%E3%81%AB%E3%82%88%E3%82%8BNaN%E3%83%BB0%E5%8F%8D%E8%BB%A2%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `torch-cpu` | `unreported` |
| 24 | **`Critical`** | [PyTorch RMSNorm（二乗和オーバーフロー）](PyTorch%20RMSNorm%EF%BC%88%E4%BA%8C%E4%B9%97%E5%92%8C%E3%82%AA%E3%83%BC%E3%83%90%E3%83%BC%E3%83%95%E3%83%AD%E3%83%BC%EF%BC%89/) | `numerics` | `numeric-boundary-proven` | `empirical-only` | — | `torch-cpu` | `unreported` |
| 25 | **`Critical`** | [PyTorch Wishart rsample（特異性フラグ反転と逆伝播クラッシュ）](PyTorch%20Wishart%20rsample%EF%BC%88%E7%89%B9%E7%95%B0%E6%80%A7%E3%83%95%E3%83%A9%E3%82%B0%E5%8F%8D%E8%BB%A2%E3%81%A8%E9%80%86%E4%BC%9D%E6%92%AD%E3%82%AF%E3%83%A9%E3%83%83%E3%82%B7%E3%83%A5%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `torch-cpu` | `unreported` |
| 26 | **`Critical`** | [PyTorch clip_grad_norm_（共有勾配の√2水増しと二重縮小）](PyTorch%20clip_grad_norm_%EF%BC%88%E5%85%B1%E6%9C%89%E5%8B%BE%E9%85%8D%E3%81%AE%E2%88%9A2%E6%B0%B4%E5%A2%97%E3%81%97%E3%81%A8%E4%BA%8C%E9%87%8D%E7%B8%AE%E5%B0%8F%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `torch-cpu` | `unreported` |
| 27 | **`Critical`** | [SciPy orthogonal_procrustes（整数行列での回転反転・スケール崩壊）](SciPy%20orthogonal_procrustes%EF%BC%88%E6%95%B4%E6%95%B0%E8%A1%8C%E5%88%97%E3%81%A7%E3%81%AE%E5%9B%9E%E8%BB%A2%E5%8F%8D%E8%BB%A2%E3%83%BB%E3%82%B9%E3%82%B1%E3%83%BC%E3%83%AB%E5%B4%A9%E5%A3%8A%EF%BC%89/) | `numerics` | `numeric-boundary-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 28 | **`Critical`** | [SciPy quadratic_assignment（整数行列での桁溢れによる誤割当）](SciPy%20quadratic_assignment%EF%BC%88%E6%95%B4%E6%95%B0%E8%A1%8C%E5%88%97%E3%81%A7%E3%81%AE%E6%A1%81%E6%BA%A2%E3%82%8C%E3%81%AB%E3%82%88%E3%82%8B%E8%AA%A4%E5%89%B2%E5%BD%93%EF%BC%89/) | `numerics` | `numeric-boundary-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 29 | **`Critical`** | [SimPER: A Minimalist Approach to Preference Alignment without Hyperparameters](SimPER%EF%BC%9A%20A%20Minimalist%20Approach%20to%20Preference%20Alignment%20without%20Hyperparameters/) | `math` | `counterexample-proven` | [Lean](formal/lean/SimPER.lean) | — | `stdlib` | `mathematical-property` |
| 30 | **`Critical`** | [SimpleQA（openai simple-evalsの判定反転）](SimpleQA%EF%BC%88openai%20simple-evals%E3%81%AE%E5%88%A4%E5%AE%9A%E5%8F%8D%E8%BB%A2%EF%BC%89/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/SimpleQARegex.lean) | — | `stdlib` | `unreported` |
| 31 | **`Critical`** | [StaticSlidingWindowLayer（crop後のKVキャッシュ破損）](StaticSlidingWindowLayer%EF%BC%88crop%E5%BE%8C%E3%81%AEKV%E3%82%AD%E3%83%A3%E3%83%83%E3%82%B7%E3%83%A5%E7%A0%B4%E6%90%8D%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 32 | **`Critical`** | [Transformers Whole Word Masking（バイトレベルBPEでの全文1語崩壊）](Transformers%20Whole%20Word%20Masking%EF%BC%88%E3%83%90%E3%82%A4%E3%83%88%E3%83%AC%E3%83%99%E3%83%ABBPE%E3%81%A7%E3%81%AE%E5%85%A8%E6%96%871%E8%AA%9E%E5%B4%A9%E5%A3%8A%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 33 | **`Critical`** | [Transformers create_causal_mask（is_causal=Falseでのposition_ids破棄と文書間リーク）](Transformers%20create_causal_mask%EF%BC%88is_causal%3DFalse%E3%81%A7%E3%81%AEposition_ids%E7%A0%B4%E6%A3%84%E3%81%A8%E6%96%87%E6%9B%B8%E9%96%93%E3%83%AA%E3%83%BC%E3%82%AF%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 34 | **`Critical`** | [Universal Speculative Decoding（LM Head置換とID空間混在）](Universal%20Speculative%20Decoding%EF%BC%88LM%20Head%E7%BD%AE%E6%8F%9B%E3%81%A8ID%E7%A9%BA%E9%96%93%E6%B7%B7%E5%9C%A8%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 35 | **`Critical`** | [bitsandbytes Triton 8-bit 最適化器（Lion・Adagradの減衰入れ替わり）](bitsandbytes%20Triton%208-bit%20%E6%9C%80%E9%81%A9%E5%8C%96%E5%99%A8%EF%BC%88Lion%E3%83%BBAdagrad%E3%81%AE%E6%B8%9B%E8%A1%B0%E5%85%A5%E3%82%8C%E6%9B%BF%E3%82%8F%E3%82%8A%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/BitsAndBytesOptID.lean) | — | `stdlib` | `unreported` |
| 36 | **`Critical`** | [verl（rollout_rs K1棄却サンプリングの境界反転）](verl%EF%BC%88rollout_rs%20K1%E6%A3%84%E5%8D%B4%E3%82%B5%E3%83%B3%E3%83%97%E3%83%AA%E3%83%B3%E3%82%B0%E3%81%AE%E5%A2%83%E7%95%8C%E5%8F%8D%E8%BB%A2%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/VerlK1Boundary.lean) | — | `stdlib` | `unreported` |
| 37 | `High` | [Auto-Encoding Variational Bayes](Auto-Encoding%20Variational%20Bayes/) | `math` | `counterexample-proven` | [Lean](formal/lean/VAEBernoulliEq.lean) | — | `stdlib` | `upstream-fixed` |
| 38 | `High` | [BIG-Bench Hard（lm-eval-harnessのbbh_cot_fewshot抽出切り詰め）](BIG-Bench%20Hard%EF%BC%88lm-eval-harness%E3%81%AEbbh_cot_fewshot%E6%8A%BD%E5%87%BA%E5%88%87%E3%82%8A%E8%A9%B0%E3%82%81%EF%BC%89/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/BBHTruncation.lean) | — | `stdlib` | `upstream-reported` |
| 39 | `High` | [DeepScaleR: Surpassing O1-Preview with a 1.5B Model by Scaling RL](DeepScaleR%EF%BC%9A%20Surpassing%20O1-Preview%20with%20a%201.5B%20Model%20by%20Scaling%20RL/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/DeepScaleR.lean) · [Rocq](formal/rocq/DeepScaleR.v) · [Z3](formal/z3/verify_all.py) | — | `root-stdlib` | `upstream-reported` |
| 40 | `High` | [DeepSeek-V4（圧縮AttentionとSDPA・パディング）](DeepSeek-V4%EF%BC%88%E5%9C%A7%E7%B8%AEAttention%E3%81%A8SDPA%E3%83%BB%E3%83%91%E3%83%87%E3%82%A3%E3%83%B3%E3%82%B0%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 41 | `High` | [Direct Preference Optimization: Your Language Model is Secretly a Reward Model](Direct%20Preference%20Optimization%EF%BC%9A%20Your%20Language%20Model%20is%20Secretly%20a%20Reward%20Model/) | `math` | `counterexample-proven` | [Lean](formal/lean/DPOAppendixGrad.lean) | — | `stdlib` | `upstream-reported` |
| 42 | `High` | [Distributed Representations of Words and Phrases and their Compositionality](Distributed%20Representations%20of%20Words%20and%20Phrases%20and%20their%20Compositionality/) | `math` | `counterexample-proven` | [Lean](formal/lean/Word2VecSubsample.lean) | — | `stdlib` | `known-limitation` |
| 43 | `High` | [Extending Context Window of Large Language Models via Position Interpolation](Extending%20Context%20Window%20of%20Large%20Language%20Models%20via%20Position%20Interpolation/) | `math` | `counterexample-proven` | [Lean](formal/lean/PositionInterpolation.lean) | — | `stdlib` | `mathematical-property` |
| 44 | `High` | [Flow Straight and Fast: Learning to Generate and Transfer Data with Rectified Flow](Flow%20Straight%20and%20Fast%EF%BC%9A%20Learning%20to%20Generate%20and%20Transfer%20Data%20with%20Rectified%20Flow/) | `math` | `counterexample-proven` | [Lean](formal/lean/RectifiedFlowIdentity.lean) | — | `stdlib` | `mathematical-property` |
| 45 | `High` | [GPQA： A Graduate-Level Google-Proof Q&A Benchmark](GPQA%EF%BC%9A%20A%20Graduate-Level%20Google-Proof%20Q%26A%20Benchmark/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/GPQATableMismatch.lean) | — | `stdlib` | `unreported` |
| 46 | `High` | [GPT-4 Technical Report](GPT-4%20Technical%20Report/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/GPT4Table10.lean) | — | `stdlib` | `upstream-reported` |
| 47 | `High` | [Gemma 3 Technical Report](Gemma%203%20Technical%20Report/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/Gemma3TableMismatch.lean) | — | `stdlib` | `unreported` |
| 48 | `High` | [Gemma 4（PLE逆引きとKV共有Prefill）](Gemma%204%EF%BC%88PLE%E9%80%86%E5%BC%95%E3%81%8D%E3%81%A8KV%E5%85%B1%E6%9C%89Prefill%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `upstream-reported` |
| 49 | `High` | [Graph Attention Networks](Graph%20Attention%20Networks/) | `math` | `counterexample-proven` | [Lean](formal/lean/GATStaticAttention.lean) | — | `stdlib` | `known-limitation` |
| 50 | `High` | [How Powerful are Graph Neural Networks?](How%20Powerful%20are%20Graph%20Neural%20Networks%EF%BC%9F/) | `math` | `counterexample-proven` | [Lean](formal/lean/GINLemma4.lean) | — | `stdlib` | `upstream-fixed` |
| 51 | `High` | [Instruction-Following Evaluation for Large Language Models](Instruction-Following%20Evaluation%20for%20Large%20Language%20Models/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/IFEvalFallback.lean) · [Rocq](formal/rocq/IFEvalFallback.v) | — | `external-data` | `upstream-reported` |
| 52 | `High` | [Liger-Kernel LUSPO（パディング混入と正規化不一致）](Liger-Kernel%20LUSPO%EF%BC%88%E3%83%91%E3%83%87%E3%82%A3%E3%83%B3%E3%82%B0%E6%B7%B7%E5%85%A5%E3%81%A8%E6%AD%A3%E8%A6%8F%E5%8C%96%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `torch-cpu` | `upstream-reported` |
| 53 | `High` | [LiveCodeBench（入力エコー除外による分母縮小・pass@k未ガード）](LiveCodeBench%EF%BC%88%E5%85%A5%E5%8A%9B%E3%82%A8%E3%82%B3%E3%83%BC%E9%99%A4%E5%A4%96%E3%81%AB%E3%82%88%E3%82%8B%E5%88%86%E6%AF%8D%E7%B8%AE%E5%B0%8F%E3%83%BBpass%40k%E6%9C%AA%E3%82%AC%E3%83%BC%E3%83%89%EF%BC%89/) | `benchmark` | `benchmark-bug-proven` | `empirical-only` | — | `external-data` | `upstream-reported` |
| 54 | `High` | [Llama 4（NoPE温度調整の位置ID無視）](Llama%204%EF%BC%88NoPE%E6%B8%A9%E5%BA%A6%E8%AA%BF%E6%95%B4%E3%81%AE%E4%BD%8D%E7%BD%AEID%E7%84%A1%E8%A6%96%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 55 | `High` | [LongBench: A Bilingual, Multitask Benchmark for Long Context Understanding](LongBench%EF%BC%9A%20A%20Bilingual%2C%20Multitask%20Benchmark%20for%20Long%20Context%20Understanding/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/LongBenchScoring.lean) · [Rocq](formal/rocq/LongBenchScoring.v) | — | `external-data` | `known-limitation` |
| 56 | `High` | [LongRoPE: Extending LLM Context Window Beyond 2 Million Tokens](LongRoPE%EF%BC%9A%20The%20Context%20Window%20Extension%20of%20LLMs/) | `math` | `counterexample-proven` | [Lean](formal/lean/LongRoPE.lean) | — | `stdlib` | `mathematical-property` |
| 57 | `High` | [MMLU-Pro: A More Robust and Challenging Multi-Task Language Understanding Benchmark](MMLU-Pro%EF%BC%9A%20A%20More%20Robust%20and%20Challenging%20Multi-Task%20Language%20Understanding%20Benchmark/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/MMLUProRetry.lean) · [Rocq](formal/rocq/MMLUProRetry.v) | — | `external-data` | `known-limitation` |
| 58 | `High` | [Mamba2・Nemotron-H・Zamba2（dt_limit不一致）](Mamba2%E3%83%BBNemotron-H%E3%83%BBZamba2%EF%BC%88dt_limit%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `upstream-reported` |
| 59 | `High` | [Mistral 7B](Mistral%207B/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/Mistral7BTable2.lean) | — | `stdlib` | `unreported` |
| 60 | `High` | [On the difficulty of training Recurrent Neural Networks](On%20the%20difficulty%20of%20training%20Recurrent%20Neural%20Networks/) | `numerics` | `numeric-boundary-proven` | [Lean](formal/lean/GradientClipping.lean) · [Z3](formal/z3/verify_all.py) | — | `torch-cpu` | `upstream-reported` |
| 61 | `High` | [PEFT DoRA（lora_dropout併用時のベース経路二重計算）](PEFT%20DoRA%EF%BC%88lora_dropout%E4%BD%B5%E7%94%A8%E6%99%82%E3%81%AE%E3%83%99%E3%83%BC%E3%82%B9%E7%B5%8C%E8%B7%AF%E4%BA%8C%E9%87%8D%E8%A8%88%E7%AE%97%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `torch-cpu` | `unreported` |
| 62 | `High` | [QLoRA: Efficient Finetuning of Quantized LLMs](QLoRA%EF%BC%9A%20Efficient%20Finetuning%20of%20Quantized%20LLMs/) | `math` | `counterexample-proven` | [Lean](formal/lean/QLoRANF4.lean) | — | `stdlib` | `known-limitation` |
| 63 | `High` | [Qwen Technical Report](Qwen%20Technical%20Report/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/QwenCache.lean) · [Z3](formal/z3/verify_all.py) | — | `external-data` | `upstream-reported` |
| 64 | `High` | [RULER: What's the Real Context Size of Your Long-Context Language Models?](RULER%EF%BC%9A%20What%27s%20the%20Real%20Context%20Size%20of%20Your%20Long-Context%20Language%20Models%EF%BC%9F/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/RULERPosition.lean) | — | `external-data` | `unreported` |
| 65 | `High` | [Representation Learning with Contrastive Predictive Coding](Representation%20Learning%20with%20Contrastive%20Predictive%20Coding/) | `math` | `counterexample-proven` | [Lean](formal/lean/CPCInfoNCE.lean) | — | `stdlib` | `upstream-fixed` |
| 66 | `High` | [Robust Speech Recognition via Large-Scale Weak Supervision](Robust%20Speech%20Recognition%20via%20Large-Scale%20Weak%20Supervision/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/WhisperMask.lean) · [Z3](formal/z3/verify_all.py) | — | `external-data` | `upstream-reported` |
| 67 | `High` | [SAELens JumpReLU（論文のReLU前活性化の欠落）](SAELens%20JumpReLU%EF%BC%88%E8%AB%96%E6%96%87%E3%81%AEReLU%E5%89%8D%E6%B4%BB%E6%80%A7%E5%8C%96%E3%81%AE%E6%AC%A0%E8%90%BD%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/SAELensJumpReLU.lean) | — | `torch-cpu` | `unreported` |
| 68 | `High` | [Score-Based Generative Modeling through Stochastic Differential Equations](Score-Based%20Generative%20Modeling%20through%20Stochastic%20Differential%20Equations/) | `math` | `counterexample-proven` | [Lean](formal/lean/ScoreSDESign.lean) | — | `stdlib` | `mathematical-property` |
| 69 | `High` | [Simple and Effective Masked Diffusion Language Models](Simple%20and%20Effective%20Masked%20Diffusion%20Language%20Models/) | `math` | `counterexample-proven` | [Lean](formal/lean/MDLMRateMatrix.lean) | — | `stdlib` | `upstream-fixed` |
| 70 | `High` | [Spectral Normalization for Generative Adversarial Networks](Spectral%20Normalization%20for%20Generative%20Adversarial%20Networks/) | `math` | `counterexample-proven` | [Lean](formal/lean/SpectralNormConv.lean) | — | `stdlib` | `known-limitation` |
| 71 | `High` | [Stay on topic with Classifier-Free Guidance](Stay%20on%20topic%20with%20Classifier-Free%20Guidance/) | `math` | `counterexample-proven` | [Lean](formal/lean/LLMCFG.lean) | — | `stdlib` | `mathematical-property` |
| 72 | `High` | [Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity](Switch%20Transformers%EF%BC%9A%20Scaling%20to%20Trillion%20Parameter%20Models%20with%20Simple%20and%20Efficient%20Sparsity/) | `math` | `counterexample-proven` | [Lean](formal/lean/SwitchTransformers.lean) · [Rocq](formal/rocq/SwitchTransformers.v) · [Z3](formal/z3/verify_all.py) | 1 reproduced | `stdlib` | `mathematical-property` |
| 73 | `High` | [SynthID Text Watermark（Assisted Decodingでの透かし崩壊）](SynthID%20Text%20Watermark%EF%BC%88Assisted%20Decoding%E3%81%A7%E3%81%AE%E9%80%8F%E3%81%8B%E3%81%97%E5%B4%A9%E5%A3%8A%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `upstream-reported` |
| 74 | `High` | [Top-H Decoding： Adapting the Creativity and Coherence with Bounded Entropy in Text Generation](Top-H%20Decoding%EF%BC%9A%20Adapting%20the%20Creativity%20and%20Coherence%20with%20Bounded%20Entropy%20in%20Text%20Generation/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `stdlib` | `unreported` |
| 75 | `High` | [Transformers Assisted Decoding（mm_token_type_ids未拡張）](Transformers%20Assisted%20Decoding%EF%BC%88mm_token_type_ids%E6%9C%AA%E6%8B%A1%E5%BC%B5%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 76 | `High` | [Transformers Assisted Decoding（stop_strings超過・Prompt Lookup候補禁止）](Transformers%20Assisted%20Decoding%EF%BC%88stop_strings%E8%B6%85%E9%81%8E%E3%83%BBPrompt%20Lookup%E5%80%99%E8%A3%9C%E7%A6%81%E6%AD%A2%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 77 | `High` | [Transformers SDPA Backend（s_aux Attention Sinkの無警告破棄）](Transformers%20SDPA%20Backend%EF%BC%88s_aux%20Attention%20Sink%E3%81%AE%E7%84%A1%E8%AD%A6%E5%91%8A%E7%A0%B4%E6%A3%84%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 78 | `High` | [Transformers StopStringCriteria（トークン内部分一致による早期停止誤爆）](Transformers%20StopStringCriteria%EF%BC%88%E3%83%88%E3%83%BC%E3%82%AF%E3%83%B3%E5%86%85%E9%83%A8%E5%88%86%E4%B8%80%E8%87%B4%E3%81%AB%E3%82%88%E3%82%8B%E6%97%A9%E6%9C%9F%E5%81%9C%E6%AD%A2%E8%AA%A4%E7%88%86%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 79 | `High` | [Tree of Thoughts: Deliberate Problem Solving with Large Language Models](Tree%20of%20Thoughts%EF%BC%9A%20Deliberate%20Problem%20Solving%20with%20Large%20Language%20Models/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/ToTCrosswordsGRIM.lean) | — | `stdlib` | `unreported` |
| 80 | `High` | [Understanding R1-Zero-Like Training： A Critical Perspective](Understanding%20R1-Zero-Like%20Training%EF%BC%9A%20A%20Critical%20Perspective/) | `math` | `counterexample-proven` | [Lean](formal/lean/DrGRPOBias.lean) | — | `stdlib` | `known-limitation` |
| 81 | `High` | [WizardLM： Empowering Large Pre-Trained Language Models to Follow Complex Instructions](WizardLM%EF%BC%9A%20Empowering%20Large%20Pre-Trained%20Language%20Models%20to%20Follow%20Complex%20Instructions/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/WizardLMGRIM.lean) | — | `stdlib` | `unreported` |
| 82 | `Medium` | [AGIEval： A Human-Centric Benchmark for Evaluating Foundation Models](AGIEval%EF%BC%9A%20A%20Human-Centric%20Benchmark%20for%20Evaluating%20Foundation%20Models/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/AGIEvalTable2.lean) | — | `stdlib` | `unreported` |
| 83 | `Medium` | [Autoformer: Decomposition Transformers with Auto-Correlation for Long-Term Series Forecasting](Autoformer%EF%BC%9A%20Decomposition%20Transformers%20with%20Auto-Correlation%20for%20Long-Term%20Series%20Forecasting/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/Autoformer.lean) · [Rocq](formal/rocq/Autoformer.v) | — | `stdlib` | `known-limitation` |
| 84 | `Medium` | [Auxiliary-Loss-Free Load Balancing Strategy for Mixture-of-Experts](Auxiliary-Loss-Free%20Load%20Balancing%20Strategy%20for%20Mixture-of-Experts/) | `math` | `counterexample-proven` | [Lean](formal/lean/AuxLossFree.lean) · [Rocq](formal/rocq/AuxLossFree.v) · [Z3](formal/z3/verify_all.py) | — | `stdlib` | `mathematical-property` |
| 85 | `Medium` | [Contrastive Learning with Hard Negative Samples](Contrastive%20Learning%20with%20Hard%20Negative%20Samples/) | `math` | `counterexample-proven` | [Lean](formal/lean/HardNegLipschitz.lean) | — | `stdlib` | `mathematical-property` |
| 86 | `Medium` | [Decoupled Weight Decay Regularization](Decoupled%20Weight%20Decay%20Regularization/) | `numerics` | `numeric-boundary-proven` | [Lean](formal/lean/AdamWDecay.lean) · [Z3](formal/z3/verify_all.py) | — | `torch-cpu` | `upstream-reported` |
| 87 | `Medium` | [DeepSeek-V3 Technical Report](DeepSeek-V3%20Technical%20Report/) | `math` | `counterexample-proven` | [Lean](formal/lean/DeepSeekV3.lean) · [Rocq](formal/rocq/DeepSeekV3.v) · [Z3](formal/z3/verify_all.py) | — | `stdlib` | `mathematical-property` |
| 88 | `Medium` | [DeepSeek-V3.2（DSA Indexer Top-K同値タイブレーク）](DeepSeek-V3.2%EF%BC%88DSA%20Indexer%20Top-K%E5%90%8C%E5%80%A4%E3%82%BF%E3%82%A4%E3%83%96%E3%83%AC%E3%83%BC%E3%82%AF%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 89 | `Medium` | [Differential Transformer](Differential%20Transformer/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/DifferentialTransformer.lean) · [Rocq](formal/rocq/DifferentialTransformer.v) | — | `root-stdlib` | `known-limitation` |
| 90 | `Medium` | [Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer](Exploring%20the%20Limits%20of%20Transfer%20Learning%20with%20a%20Unified%20Text-to-Text%20Transformer/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/T5AllMasked.lean) · [Z3](formal/z3/verify_all.py) | — | `external-data` | `known-limitation` |
| 91 | `Medium` | [GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints](GQA%EF%BC%9A%20Training%20Generalized%20Multi-Query%20Transformer%20Models%20from%20Multi-Head%20Checkpoints/) | `math` | `counterexample-proven` | [Lean](formal/lean/GQA.lean) | — | `stdlib` | `mathematical-property` |
| 92 | `Medium` | [Gemini 1.5: Unlocking multimodal understanding across millions of tokens of context](Gemini%201.5%EF%BC%9A%20Unlocking%20multimodal%20understanding%20across%20millions%20of%20tokens%20of%20context/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/Gemini15TableGap.lean) | — | `stdlib` | `unreported` |
| 93 | `Medium` | [Gemma 2： Improving Open Language Models at a Practical Size](Gemma%202%EF%BC%9A%20Improving%20Open%20Language%20Models%20at%20a%20Practical%20Size/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/Gemma2TableAverage.lean) | — | `stdlib` | `unreported` |
| 94 | `Medium` | [HuggingFace's Transformers: State-of-the-art Natural Language Processing](HuggingFace%27s%20Transformers%EF%BC%9A%20State-of-the-art%20Natural%20Language%20Processing/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/HFLeftPad.lean) | — | `external-data` | `upstream-reported` |
| 95 | `Medium` | [InternLM2 Technical Report](InternLM2%20Technical%20Report/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/InternLM2Table4.lean) | — | `stdlib` | `unreported` |
| 96 | `Medium` | [Layer Normalization](Layer%20Normalization/) | `numerics` | `numeric-boundary-proven` | [Lean](formal/lean/LayerNormRounding.lean) · [Z3](formal/z3/verify_all.py) | 1 reproduced | `torch-cpu` | `upstream-reported` |
| 97 | `Medium` | [Llama 2： Open Foundation and Fine-Tuned Chat Models](Llama%202%EF%BC%9A%20Open%20Foundation%20and%20Fine-Tuned%20Chat%20Models/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/Llama2Table4.lean) | — | `stdlib` | `unreported` |
| 98 | `Medium` | [LoRA: Low-Rank Adaptation of Large Language Models](LoRA%EF%BC%9A%20Low-Rank%20Adaptation%20of%20Large%20Language%20Models/) | `math` | `counterexample-proven` | [Lean](formal/lean/LoRA.lean) | — | `stdlib` | `mathematical-property` |
| 99 | `Medium` | [Locally Typical Sampling](Locally%20Typical%20Sampling/) | `math` | `counterexample-proven` | [Lean](formal/lean/TypicalSampling.lean) | — | `stdlib` | `mathematical-property` |
| 100 | `Medium` | [Mamba・Mamba2（past_key_valuesの無警告無視）](Mamba%E3%83%BBMamba2%EF%BC%88past_key_values%E3%81%AE%E7%84%A1%E8%AD%A6%E5%91%8A%E7%84%A1%E8%A6%96%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 101 | `Medium` | [Mixtral of Experts](Mixtral%20of%20Experts/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/MixtralAuxTopK.lean) | — | `external-data` | `upstream-reported` |
| 102 | `Medium` | [Muon（微小勾配でのスケール不変性破綻）](Muon%EF%BC%88%E5%BE%AE%E5%B0%8F%E5%8B%BE%E9%85%8D%E3%81%A7%E3%81%AE%E3%82%B9%E3%82%B1%E3%83%BC%E3%83%AB%E4%B8%8D%E5%A4%89%E6%80%A7%E7%A0%B4%E7%B6%BB%EF%BC%89/) | `numerics` | `numeric-boundary-proven` | `empirical-only` | — | `torch-cpu` | `unreported` |
| 103 | `Medium` | [PEFT OFT・PSoft（Cayley-Neumann展開のoff-by-one）](PEFT%20OFT%E3%83%BBPSoft%EF%BC%88Cayley-Neumann%E5%B1%95%E9%96%8B%E3%81%AEoff-by-one%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/PEFTCayleyOffByOne.lean) | — | `torch-cpu` | `unreported` |
| 104 | `Medium` | [Phi-3 Technical Report： A Highly Capable Language Model Locally on Your Device](Phi-3%20Technical%20Report%EF%BC%9A%20A%20Highly%20Capable%20Language%20Model%20Locally%20on%20Your%20Device/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/Phi3TableAverage.lean) | — | `stdlib` | `unreported` |
| 105 | `Medium` | [Qwen2 Technical Report](Qwen2%20Technical%20Report/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/Qwen2Table13.lean) | — | `stdlib` | `unreported` |
| 106 | `Medium` | [Qwen2.5-Math Technical Report: Toward Mathematical Expert Model via Self-Improvement](Qwen2.5-Math%20Technical%20Report%EF%BC%9A%20Toward%20Mathematical%20Expert%20Model%20via%20Self-Improvement/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/Qwen25MathTableAvg.lean) | — | `stdlib` | `unreported` |
| 107 | `Medium` | [REINFORCE++： Stabilizing Critic-Free Policy Optimization with Global Advantage Normalization](REINFORCE%2B%2B%EF%BC%9A%20Stabilizing%20Critic-Free%20Policy%20Optimization%20with%20Global%20Advantage%20Normalization/) | `math` | `counterexample-proven` | [Lean](formal/lean/ReinforcePPProof.lean) | — | `stdlib` | `mathematical-property` |
| 108 | `Medium` | [RoFormer: Enhanced Transformer with Rotary Position Embedding](RoFormer%EF%BC%9A%20Enhanced%20Transformer%20with%20Rotary%20Position%20Embedding/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/RoFormerReload.lean) | — | `external-data` | `upstream-reported` |
| 109 | `Medium` | [Root Mean Square Layer Normalization](Root%20Mean%20Square%20Layer%20Normalization/) | `math` | `counterexample-proven` | [Lean](formal/lean/RMSNorm.lean) · [Rocq](formal/rocq/RMSNorm.v) · [Z3](formal/z3/verify_all.py) | — | `stdlib` | `mathematical-property` |
| 110 | `Medium` | [The Llama 3 Herd of Models](The%20Llama%203%20Herd%20of%20Models/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/Llama3Table5.lean) | — | `stdlib` | `upstream-reported` |
| 111 | `Medium` | [Training Compute-Optimal Large Language Models](Training%20Compute-Optimal%20Large%20Language%20Models/) | `benchmark` | `benchmark-bug-proven` | [Lean](formal/lean/ChinchillaTableA3.lean) | — | `stdlib` | `unreported` |
| 112 | `Medium` | [Transformers Beam Search（pad_token_id=0のfalsy誤判定）](Transformers%20Beam%20Search%EF%BC%88pad_token_id%3D0%E3%81%AEfalsy%E8%AA%A4%E5%88%A4%E5%AE%9A%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | [Lean](formal/lean/BeamPadFalsy.lean) | — | `external-data` | `upstream-reported` |
| 113 | `Medium` | [Transformers DynamicSlidingWindowLayer（sliding_window=1での無制限膨張）](Transformers%20DynamicSlidingWindowLayer%EF%BC%88sliding_window%3D1%E3%81%A7%E3%81%AE%E7%84%A1%E5%88%B6%E9%99%90%E8%86%A8%E5%BC%B5%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 114 | `Medium` | [Transformers RoPE（head_dim=Noneでのフォールバック欠落）](Transformers%20RoPE%EF%BC%88head_dim%3DNone%E3%81%A7%E3%81%AE%E3%83%95%E3%82%A9%E3%83%BC%E3%83%AB%E3%83%90%E3%83%83%E3%82%AF%E6%AC%A0%E8%90%BD%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 115 | `Medium` | [Transformers YaRN RoPE（ネストrope_parametersでのtruncate参照先誤り）](Transformers%20YaRN%20RoPE%EF%BC%88%E3%83%8D%E3%82%B9%E3%83%88rope_parameters%E3%81%A7%E3%81%AEtruncate%E5%8F%82%E7%85%A7%E5%85%88%E8%AA%A4%E3%82%8A%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 116 | `Medium` | [Transformers token_healing（BOS→PAD未復元）](Transformers%20token_healing%EF%BC%88BOS%E2%86%92PAD%E6%9C%AA%E5%BE%A9%E5%85%83%EF%BC%89/) | `implementation` | `impl-mismatch-proven` | `empirical-only` | — | `external-data` | `unreported` |
| 117 | `Low` | [Attention Is All You Need](Attention%20Is%20All%20You%20Need/) | `math` | `counterexample-proven` | [Lean](formal/lean/AttentionPEWavelength.lean) | — | `stdlib` | `mathematical-property` |
| 118 | `Low` | [Batch Normalization: Accelerating Deep Network Training by Reducing Internal Covariate Shift](Batch%20Normalization%EF%BC%9A%20Accelerating%20Deep%20Network%20Training%20by%20Reducing%20Internal%20Covariate%20Shift/) | `math` | `counterexample-proven` | [Lean](formal/lean/BatchNormIdentity.lean) | — | `stdlib` | `mathematical-property` |
| 119 | `Low` | [Muon： An optimizer for hidden layers in neural networks](Muon%EF%BC%9A%20An%20optimizer%20for%20hidden%20layers%20in%20neural%20networks/) | `math` | `counterexample-proven` | `empirical-only` | — | `torch-cpu` | `unreported` |

</details>
<!-- AUTO-CATALOG:END -->

## お読みになる前に・検証スコープ

- **AI 作成・人手チェック未実施（重要）:** 各ケースの調査・執筆・再現コード・形式化・重要度分類はすべて AI によって行われており、**人間によるレビューや事実確認は入っていません**。自動テストや形式証明が通っていても、原典の文脈や前提の取り違えがあり得ます。
- **収録しているもの:** 全件に `case.json`（判定・根拠）、実測値または厳密有理計算から描いた `verification.svg`、対照条件、SHA-256 によるデータ整合性チェックを収録しています。
- **自動検証の範囲:** `--check-visuals` は初期 24 件の SVG 生成一致（全件の SVG 安全性・埋め込みは常時検査）、`--audit-claims` は全145出力ファイルの SHA-256・初期 24 件の深層数値アサーション・全フォルダの不変条件を検査します。`external-data` 対象はモデル重みや著作権付きデータセットを同梱できない規約（1 MB 上限・ライセンス制約）のため、保存済み出力の SHA-256 検証と固定版手順の公開で担保しています。
- **主張しないこと:** 探索的な検証記録であり、個々の事例から研究不正、実運用での発生頻度、公開ベンチマーク順位への影響は判断しません。

<!-- AUTO-SECTIONS:START -->
## 1. 論文そのものの誤り・反例（57）

> _注: 以下の各ケースの要約・反例解釈・重要度ランクはすべて AI が作成したもので、人間によるチェックは行っていません。必ず各リンク先の再現スクリプトと原典をご確認ください。_

### 数式・定理・証明の反例（32）

- **`[Critical]`** [Adam: A Method for Stochastic Optimization](Adam%EF%BC%9A%20A%20Method%20for%20Stochastic%20Optimization/)（Lean 4 · 既知制約） — Theorem 4.1／系（有界勾配下での平均リグレット消失）と Lemma 10.4（Kingma-Ba 上界）はともに反例により偽である。
- **`[Critical]`** [Lightning Attention-2： A Free Lunch for Handling Unlimited Sequence Lengths in LLMs](Lightning%20Attention-2%EF%BC%9A%20A%20Free%20Lunch%20for%20Handling%20Unlimited%20Sequence%20Lengths%20in%20LLMs/)（Lean 4 · 数理的性質） — Eq.(9) の `Λ = diag{1, ..., λ^{B−1}}` は Algorithm 1 の `diag{λ, ..., λ^B}` と矛盾し、印刷どおりでは順伝播出力が `[1, 3/2, 5/2, 9/4]` と Eq.(3) の `[1, 3/2, 7/4, 15/8]` からずれ（位置 3 で `5/2` vs `7/4`）、逆伝播 Eq.(16)/(18) の指数 `λ^{tB+r−s}` は `9/8` と自分の第 1 行 `15/8` にも矛盾する。
- **`[Critical]`** [Native Sparse Attention： Hardware-Aligned and Natively Trainable Sparse Attention](Native%20Sparse%20Attention%EF%BC%9A%20Hardware-Aligned%20and%20Natively%20Trainable%20Sparse%20Attention/)（Lean 4 · 数理的性質） — v1 の Eq.(7)（`1 ≤ i` による最初の `d` トークン欠落）は `arXiv:2502.11089v2` で `0 ≤ i` に修正された一方、Eq.(9)（`p^cmp` の範囲外参照とウィンドウ重複加算）は v2 の `-m-n` 修正後も破綻したままであり、`j = 0` で負の添字を参照し `j = 1` でも非重複ウィンドウを 3 重計上する。
- **`[Critical]`** [Provably Robust DPO（rDPO損失の非有界性）](Provably%20Robust%20DPO%EF%BC%88rDPO%E6%90%8D%E5%A4%B1%E3%81%AE%E9%9D%9E%E6%9C%89%E7%95%8C%E6%80%A7%EF%BC%89/)（Lean 4 · 数理的性質） — 不偏推定量として定義された損失が有限標本で下に非有界になる。
- **`[Critical]`** [SimPER: A Minimalist Approach to Preference Alignment without Hyperparameters](SimPER%EF%BC%9A%20A%20Minimalist%20Approach%20to%20Preference%20Alignment%20without%20Hyperparameters/)（Lean 4 · 数理的性質） — SimPER損失の最小化がTV距離の「近似的最小化（approximately minimizing）」を主張するTheorem 3.1は、損失が線形であるがゆえに反例を持つ。
- `[High]` [Auto-Encoding Variational Bayes](Auto-Encoding%20Variational%20Bayes/)（Lean 4 · 修正済） — arXiv:1312.6114v1 のベルヌーイ・デコーダの式は二重に壊れていた: `y = exp(...)` は確率の範囲外（`log(1-y)` が未定義）、かつ `-(1-x_i)log(1-y_i)` の符号反転により「対数尤度」が正になり得る（x=0, y=1/4 で +0.2877 = log(4/3)）。
- `[High]` [Direct Preference Optimization: Your Language Model is Secretly a Reward Model](Direct%20Preference%20Optimization%EF%BC%9A%20Your%20Language%20Model%20is%20Secretly%20a%20Reward%20Model/)（Lean 4 · 既報） — 付録A.4はEq.(7)の損失を好み方向を反転させて微分し、最終的な勾配の重みも主本文Eq.(8)と互补の関係にある。
- `[High]` [Distributed Representations of Words and Phrases and their Compositionality](Distributed%20Representations%20of%20Words%20and%20Phrases%20and%20their%20Compositionality/)（Lean 4 · 既知制約） — word2vecのサブサンプリング式 Eq.(5) は、閾値未満の全語彙に対して負の「確率」を返す。
- `[High]` [Extending Context Window of Large Language Models via Position Interpolation](Extending%20Context%20Window%20of%20Large%20Language%20Models%20via%20Position%20Interpolation/)（Lean 4 · 数理的性質） — Theorem 2.1（補間誤差上界）の証明は Appendix A の逆向き不等式 `c^x ≤ 1 + x ln c` に依存しており、LLaMA-7B 設定の中点 `s=0.5` で上界違反が生じる。
- `[High]` [Flow Straight and Fast: Learning to Generate and Transfer Data with Rectified Flow](Flow%20Straight%20and%20Fast%EF%BC%9A%20Learning%20to%20Generate%20and%20Transfer%20Data%20with%20Rectified%20Flow/)（Lean 4 · 数理的性質） — Theorem 3.4 証明中の式 `diff` は左辺の2乗が脱落しており、`E‖X_1 - X_0‖ - E‖Z_1 - Z_0‖ = S(Z) + V((X_0, X_1))` は成り立たない。
- `[High]` [Graph Attention Networks](Graph%20Attention%20Networks/)（Lean 4 · 既知制約） — GAT の Eq. (1)-(2) は key スコアについて単調なので、キー順位は全クエリ節点で同一（スタティック・アテンション）。クエリ毎の動的ランキングは原理的に不可能。
- `[High]` [How Powerful are Graph Neural Networks?](How%20Powerful%20are%20Graph%20Neural%20Networks%EF%BC%9F/)（Lean 4 · 修正済） — GIN v1 の Lemma 4 は「有限なら一様なサイズ境界 |X| < N が存在する」という偽の前提に基づき、構成 f(x) = N^{-Z(x)} は全ての固定 N で非単射（Z=1 の N 個と Z=0 の 1 個が共に和 1）。v2 で bounded size に黙って弱められた。
- `[High]` [LongRoPE: Extending LLM Context Window Beyond 2 Million Tokens](LongRoPE%EF%BC%9A%20The%20Context%20Window%20Extension%20of%20LLMs/)（Lean 4 · 数理的性質） — §3.1 の NTK-aware 補間の定式化 `λ = s^i` は本来の指数 `s^{2i/(d-2)}` と異なり指数爆発を起こし、論文自身の探索空間上限 `1.25·s` とも桁違いに矛盾する。
- `[High]` [QLoRA: Efficient Finetuning of Quantized LLMs](QLoRA%EF%BC%9A%20Efficient%20Finetuning%20of%20Quantized%20LLMs/)（Lean 4 · 既知制約） — §3 の NF4 定義式は `i=0` で `Q_X(0) = -∞` となり、さらに印刷された NF4 表では等占有ビン性（6.20 倍差）と情報理論的（MSE）最適性も成り立たない。
- `[High]` [Representation Learning with Contrastive Predictive Coding](Representation%20Learning%20with%20Contrastive%20Predictive%20Coding/)（Lean 4 · 修正済） — v1付録A.1の根拠文「p(x_{t+k}|c_t) >= p(x_{t+k})（x_{t+k} と c_t を同時分布からサンプルするとき）」は点毎に偽であり、正の確率の事象で反例が生じる。
- `[High]` [Score-Based Generative Modeling through Stochastic Differential Equations](Score-Based%20Generative%20Modeling%20through%20Stochastic%20Differential%20Equations/)（Lean 4 · 数理的性質） — Appendix F「Ancestral sampling for SMLD models」は `s_θ(x_i, i)` が `+z / σ_i` を推定すると記述しているが、直前の自身の損失関数と真の事後平均が要求する符号は `-z / σ_i` である。
- `[High]` [Simple and Effective Masked Diffusion Language Models](Simple%20and%20Effective%20Masked%20Diffusion%20Language%20Models/)（Lean 4 · 修正済） — MDLM v1 の §6 CTMC レート行列 `R_t = α'_t (1 m^T - I)` は非対角要素が負で正規化因子 `1/α_t` も欠落しており、Eq. (2) の順過程と一致しない。
- `[High]` [Spectral Normalization for Generative Adversarial Networks](Spectral%20Normalization%20for%20Generative%20Adversarial%20Networks/)（Lean 4 · 既知制約） — 2D行列へのリシェイプによるスペクトル正規化 `σ(reshape W)` は畳み込み作用素の真のスペクトルノルム `σ(T)` を過小評価し、1-Lipschitz上界も「定数 `K` 倍」の主張も破綻する。
- `[High]` [Stay on topic with Classifier-Free Guidance](Stay%20on%20topic%20with%20Classifier-Free%20Guidance/)（Lean 4 · 数理的性質） — 連続出力用のCFG恒等式をトークン列に拡張したEq.(6)は、逐次正規化定数が前置に依存するため成り立たない。
- `[High]` [Switch Transformers](Switch%20Transformers%EF%BC%9A%20Scaling%20to%20Trillion%20Parameter%20Models%20with%20Simple%20and%20Efficient%20Sparsity/)（Lean 4 · Rocq · Z3 · 数理的性質） — 均等配分より小さい損失。
- `[High]` [Understanding R1-Zero-Like Training： A Critical Perspective](Understanding%20R1-Zero-Like%20Training%EF%BC%9A%20A%20Critical%20Perspective/)（Lean 4 · 既知制約） — グループ平均ベースラインは自分自身の報酬 `R_i` を含むため、Appendix A Eq.(6) の方策勾配推定量の期待値は `∇J` ではなく `(1 − 1/G)·∇J` になる。
- `[Medium]` [Auxiliary-Loss-Free Load Balancing](Auxiliary-Loss-Free%20Load%20Balancing%20Strategy%20for%20Mixture-of-Experts/)（Lean 4 · Rocq · Z3 · 数理的性質） — 平均が均等でも各回は偏る。
- `[Medium]` [Contrastive Learning with Hard Negative Samples](Contrastive%20Learning%20with%20Hard%20Negative%20Samples/)（Lean 4 · 数理的性質） — 「Analysis of Hard Sampling」の証明で使われた対数の定義域制限 `(Q+1)e^{-1/t}` とリプシッツ定数 `e^{1/t}/(Q+1)` は、2行後の自分の bound `|f(x)^T f(x^-)| <= 1/t^2` と矛盾する。
- `[Medium]` [DeepSeek-V3](DeepSeek-V3%20Technical%20Report/)（Lean 4 · Rocq · Z3 · 数理的性質） — 同じ入力に二つの割り当て。
- `[Medium]` [GQA](GQA%EF%BC%9A%20Training%20Generalized%20Multi-Query%20Transformer%20Models%20from%20Multi-Head%20Checkpoints/)（Lean 4 · 数理的性質） — 機能が同じ2つのモデルでも、鍵の平均化後に出力が変わる。
- `[Medium]` [LoRA](LoRA%EF%BC%9A%20Low-Rank%20Adaptation%20of%20Large%20Language%20Models/)（Lean 4 · 数理的性質） — 初期出力が同一でも最初の更新は初期行列の向きに依存する。
- `[Medium]` [Locally Typical Sampling](Locally%20Typical%20Sampling/)（Lean 4 · 数理的性質） — タイピカル性の補集合の確率が「1 − ε に収束する」と本来の主張の補を取る形で書かれている。
- `[Medium]` [REINFORCE++： Stabilizing Critic-Free Policy Optimization with Global Advantage Normalization](REINFORCE%2B%2B%EF%BC%9A%20Stabilizing%20Critic-Free%20Policy%20Optimization%20with%20Global%20Advantage%20Normalization/)（Lean 4 · 数理的性質） — Appendix A Step 3 の証明ステップ誤り（定理の結論自体は真）: 表示された 2 つの等式は偽で、N=2 で Step 3 の「0」と主張された項は −∞ に発散し（N=3 では −0.4055）、導出された恒等式の右辺も発散する一方、真の `E[A_i|ε_i] = 2Φ(1)−1 ≈ 0.6827` は有界。
- `[Medium]` [RMSNorm](Root%20Mean%20Square%20Layer%20Normalization/)（Lean 4 · Rocq · Z3 · 数理的性質） — 固定のεがあると小振幅入力でスケール不変性が崩れる。
- `[Low]` [Attention Is All You Need](Attention%20Is%20All%20You%20Need/)（Lean 4 · 数理的性質） — §3.5 が主張する正弦波位置エンコーディングの波長範囲 `2π`〜`10000 · 2π` は有限の `d_model` では絶対に到達できない。
- `[Low]` [Batch Normalization: Accelerating Deep Network Training by Reducing Internal Covariate Shift](Batch%20Normalization%EF%BC%9A%20Accelerating%20Deep%20Network%20Training%20by%20Reducing%20Internal%20Covariate%20Shift/)（Lean 4 · 数理的性質） — Algorithm 1 が分母に `ε > 0` を加えるため、§3.1 の `γ = √Var[x], β = E[x]` では恒等写像を復元できない。
- `[Low]` [Muon： An optimizer for hidden layers in neural networks](Muon%EF%BC%9A%20An%20optimizer%20for%20hidden%20layers%20in%20neural%20networks/)（未報告） — docstringの特異値範囲 `Uniform(0.5, 1.5)` が自身の5ステップ反復で不成立。

### 公開論文の掲載表・数値矛盾（16）

- `[High]` [GPQA： A Graduate-Level Google-Proof Q&A Benchmark](GPQA%EF%BC%9A%20A%20Graduate-Level%20Google-Proof%20Q%26A%20Benchmark/)（Lean 4 · 未報告） — 同じ検証者（expert／non-expert）の精度が、Table 2 と Table 5 で6セルすべて食い違う。Table 3 のドメイン別内訳（件数合計 546）は Table 2 側を許容し、Table 5 側を排除する。
- `[High]` [GPT-4 Technical Report](GPT-4%20Technical%20Report/)（Lean 4 · 既報） — Table 10（App. C.1）の USA Biolympiad 行は、いかなる正の汚染率でも両立し得ない数値を並べている（汚染率 3.00% は150問では 4.5 問、全体スコア 58.17% は非汚染スコアの桁毎のコピー）。
- `[High]` [Gemma 3 Technical Report](Gemma%203%20Technical%20Report/)（Lean 4 · 未報告） — Table 6（p.5）と Table 18（p.22）は同じ4モデルの LiveCodeBench と HiddenMath で全モデル分の数値が食い違い、MATH と GMMLU-Lite だけが桁毎に一致する。
- `[High]` [Mistral 7B](Mistral%207B/)（Lean 4 · 未報告） — Table 2 キャプションの「全指標で勝利」が同表 NQ 列（28.8 vs 29.0）と矛盾。
- `[High]` [Tree of Thoughts: Deliberate Problem Solving with Large Language Models](Tree%20of%20Thoughts%EF%BC%9A%20Deliberate%20Problem%20Solving%20with%20Large%20Language%20Models/)（Lean 4 · 未報告） — Table `table:results_crosswords` の18セルのうち3セル（IO letter 38.7%、CoT word 15.6%、CoT game 1%）は、論文自身の分母（500 letters / 200 words / 20 games）の下で整数の成功数として到達不可能（GRIM不可能）。
- `[High]` [WizardLM： Empowering Large Pre-Trained Language Models to Follow Complex Instructions](WizardLM%EF%BC%9A%20Empowering%20Large%20Pre-Trained%20Language%20Models%20to%20Follow%20Complex%20Instructions/)（Lean 4 · 未報告） — greedy 指定下で小数第2位の GSM8K 30値中 24値が `k/1319` で表現不能。
- `[Medium]` [AGIEval： A Human-Centric Benchmark for Evaluating Foundation Models](AGIEval%EF%BC%9A%20A%20Human-Centric%20Benchmark%20for%20Evaluating%20Foundation%20Models/)（Lean 4 · 未報告） — Table 2（zero-shot / zero-shot CoT）の `Average` 行のうち、zero-shot TD-003 の `38.1` だけが記載21行の平均 `37.6667` から到達できない。表キャプションは「20 tasks」だが、印刷されているタスク行は21行である。
- `[Medium]` [Gemini 1.5: Unlocking multimodal understanding across millions of tokens of context](Gemini%201.5%EF%BC%9A%20Unlocking%20multimodal%20understanding%20across%20millions%20of%20tokens%20of%20context/)（Lean 4 · 未報告） — Table `tab:coco_bias2`（Dollar Street）で Gemini 1.5 Flash と Pro の地域（region）Acc. Gap セルが相互に転置されている: `55.6-46.6=9.0` が `11.6` と、`58.7-47.1=11.6` が `9.0` と印刷され、入れ替えると両恒等式が厳密に成立する。
- `[Medium]` [Gemma 2： Improving Open Language Models at a Practical Size](Gemma%202%EF%BC%9A%20Improving%20Open%20Language%20Models%20at%20a%20Practical%20Size/)（Lean 4 · 未報告） — Gemma-2 2B の `Average (8)` 記載値 `50.0` が表示8値の平均 `50.125` と不一致。
- `[Medium]` [InternLM2 Technical Report](InternLM2%20Technical%20Report/)（Lean 4 · 未報告） — Table 4 の `Ratio(%)` 列は `65 + 8 + 26 = 99` で、同じ表の `Total` が印刷する `100` に届かない。`2.17 / 24.40 = 8.893%` は `9` に丸められるため、原因は 2.17B 行の `8` 一箇所である。
- `[Medium]` [Llama 2： Open Foundation and Fine-Tuned Chat Models](Llama%202%EF%BC%9A%20Open%20Foundation%20and%20Fine-Tuned%20Chat%20Models/)（Lean 4 · 未報告） — Table 4 の `Math` 列に7B・13Bのみ GSM8K 単体値（14.6 / 28.7）が入る。
- `[Medium]` [Phi-3 Technical Report： A Highly Capable Language Model Locally on Your Device](Phi-3%20Technical%20Report%EF%BC%9A%20A%20Highly%20Capable%20Language%20Model%20Locally%20on%20Your%20Device/)（Lean 4 · 未報告） — 6ページのベンチマーク表の `Average` 行で、GPT-3.5 version 1106 の `72.8` と Phi-3-medium 14b の `76.7` が、同じ列に並ぶ20行の平均（`73.776` と `77.19`）から到達できない。
- `[Medium]` [Qwen2 Technical Report](Qwen2%20Technical%20Report/)（Lean 4 · 未報告） — Table 13 の多言語人手評価で、GPT-3.5-Turbo-1106 の `Average` 記載値 `3.16` は、同列の10言語スコアの平均 `3.263` から到達できない。
- `[Medium]` [Qwen2.5-Math Technical Report: Toward Mathematical Expert Model via Self-Improvement](Qwen2.5-Math%20Technical%20Report%EF%BC%9A%20Toward%20Mathematical%20Expert%20Model%20via%20Self-Improvement/)（Lean 4 · 未報告） — Table `instruct_en_main_results`（EN）の Qwen2.5-Math-7B-Instruct CoT 行は Avg. = 62.9 と印刷されているが、7 ベンチマークの厳密平均は 443/7 = 63.2857（偏差 +0.3857、丸め誤差の界の 3.86 倍）。アブストラクトの TIR MATH 85.3 も表の 85.2 と不一致。
- `[Medium]` [The Llama 3 Herd of Models](The%20Llama%203%20Herd%20of%20Models/)（Lean 4 · 既報） — Table 5（§3.3.4）の Faulty GPU 行は `148/419 = 35.322%` を `30.1%` と誤印刷し、%列の合計を `94.9%` に、本文の GPU占有率を真の `63.962%` ではなく `58.7%` にしている。
- `[Medium]` [Training Compute-Optimal Large Language Models](Training%20Compute-Optimal%20Large%20Language%20Models/)（Lean 4 · 未報告） — Table A3（付録D.3）の Approach 3 ブロックにある 175B 行の FLOPs `1.26e+24` は、同じ行の 12.0 Trillion トークンが要求する `6ND = 1.26e+25` の 10 分の 1 であり、しかもモデルサイズに対する FLOPs 列の単調増加を破っている。

### 数値計算の境界破綻（9）

- **`[Critical]`** [Cross Entropy（実装資料）](Cross%20Entropy%20Loss/)（Lean 4 · 既報） — 同じ確率分布の勾配が共通シフトで逆転する。
- **`[Critical]`** [PyTorch `F.cosine_similarity`（FP16 既定 `eps` アンダーフロー）](PyTorch%20F.cosine_similarity%EF%BC%88FP16%E6%97%A2%E5%AE%9Aeps%E3%82%A2%E3%83%B3%E3%83%80%E3%83%BC%E3%83%95%E3%83%AD%E3%83%BC%E3%81%AB%E3%82%88%E3%82%8BNaN%E5%B4%A9%E5%A3%8A%EF%BC%89/)（未報告） — 既定 `eps=1e-8` が FP16 で `0.0` に丸まり、ゼロベクトル入力で順伝播・逆伝播ともに `NaN` になる。
- **`[Critical]`** [PyTorch RMSNorm（二乗和オーバーフロー）](PyTorch%20RMSNorm%EF%BC%88%E4%BA%8C%E4%B9%97%E5%92%8C%E3%82%AA%E3%83%BC%E3%83%90%E3%83%BC%E3%83%95%E3%83%AD%E3%83%BC%EF%BC%89/)（未報告） — FP32・BF16の二乗和オーバーフローで出力と勾配が警告なしにゼロになる。
- **`[Critical]`** [SciPy `orthogonal_procrustes`（整数行列での回転反転）](SciPy%20orthogonal_procrustes%EF%BC%88%E6%95%B4%E6%95%B0%E8%A1%8C%E5%88%97%E3%81%A7%E3%81%AE%E5%9B%9E%E8%BB%A2%E5%8F%8D%E8%BB%A2%E3%83%BB%E3%82%B9%E3%82%B1%E3%83%BC%E3%83%AB%E5%B4%A9%E5%A3%8A%EF%BC%89/)（未報告） — `B.T @ A` を整数型のまま乗算して桁溢れし、`int8` 同一行列 `M` の整列で単位行列 `+I` ではなく反転行列 `-I` と誤スケールを返す。
- **`[Critical]`** [SciPy `quadratic_assignment`（整数行列での桁溢れ誤割当）](SciPy%20quadratic_assignment%EF%BC%88%E6%95%B4%E6%95%B0%E8%A1%8C%E5%88%97%E3%81%A7%E3%81%AE%E6%A1%81%E6%BA%A2%E3%82%8C%E3%81%AB%E3%82%88%E3%82%8B%E8%AA%A4%E5%89%B2%E5%BD%93%EF%BC%89/)（未報告） — 目的関数 `A * B[perm][:, perm]` を整数型のまま積算して桁溢れし、3×3 `uint8` で最適値 `5000` に対し誤割当・誤コスト `1216` を返す（7×7ランダム200問中200問で劣化）。
- `[High]` [Gradient Clipping（勾配クリッピング）](On%20the%20difficulty%20of%20training%20Recurrent%20Neural%20Networks/)（Lean 4 · Z3 · 既報） — 同じ勾配が分割方法によって全消失する。
- `[Medium]` [AdamW](Decoupled%20Weight%20Decay%20Regularization/)（Lean 4 · Z3 · 既報） — 低精度で重み減衰が丸め落ちる。
- `[Medium]` [Layer Normalization](Layer%20Normalization/)（Lean 4 · Z3 · 既報） — 出力和はゼロでも、BF16の逆伝播で勾配が残る。
- `[Medium]` [Muon（微小勾配でのスケール不変性破綻）](Muon%EF%BC%88%E5%BE%AE%E5%B0%8F%E5%8B%BE%E9%85%8D%E3%81%A7%E3%81%AE%E3%82%B9%E3%82%B1%E3%83%BC%E3%83%AB%E4%B8%8D%E5%A4%89%E6%80%A7%E7%A0%B4%E7%B6%BB%EF%BC%89/)（未報告） — BF16の `X / (X.norm() + 1e-7)` により、微小勾配で `Ortho(cG) = Ortho(G)` が崩れる。

## 2. 公開実装・評価ハーネスのバグ・仕様不一致（62）

> _注: 以下の実装・評価ハーネス検証および重要度ランクもすべて AI が作成したもので、人間によるチェックは行っていません。対象バージョンと再現コードをご自身でご確認ください。_

### 正規化・損失・最適化（6）

- **`[Critical]`** [BitNet（weight_scale逆量子化方向の反転）](BitNet%EF%BC%88weight_scale%E9%80%86%E9%87%8F%E5%AD%90%E5%8C%96%E6%96%B9%E5%90%91%E3%81%AE%E5%8F%8D%E8%BB%A2%EF%BC%89/)（未報告） — HF `transformers` の既定 `BitLinear` と `microsoft/BitNet` の GGUF F16/F32 変換器が、`weight_scale` を乗算ではなく除算している。
- **`[Critical]`** [Liger-Kernel FusedLinearCrossEntropy（凍結入力での勾配消失）](Liger-Kernel%20FusedLinearCrossEntropy%EF%BC%88%E5%87%8D%E7%B5%90%E5%85%A5%E5%8A%9B%E3%81%A7%E3%81%AE%E5%8B%BE%E9%85%8D%E6%B6%88%E5%A4%B1%EF%BC%89/)（既報） — `grad_weight` / `grad_bias` が `_input.requires_grad` でゲートされ、凍結特徴上のヘッド学習で勾配が `None` になる（#1644）。
- **`[Critical]`** [PyTorch CPU Fused Adam・AdamW（非連続テンソル）](PyTorch%20CPU%20Fused%20Adam%E3%83%BBAdamW%EF%BC%88%E9%9D%9E%E9%80%A3%E7%B6%9A%E3%83%86%E3%83%B3%E3%82%BD%E3%83%AB%EF%BC%89/)（既報） — CPUの `fused=True` で非連続ビューを渡すと親バッファを無警告破壊（#205497）。
- **`[Critical]`** [PyTorch `Wishart.rsample`（特異性フラグ反転・逆伝播クラッシュ）](PyTorch%20Wishart%20rsample%EF%BC%88%E7%89%B9%E7%95%B0%E6%80%A7%E3%83%95%E3%83%A9%E3%82%B0%E5%8F%8D%E8%BB%A2%E3%81%A8%E9%80%86%E4%BC%9D%E6%92%AD%E3%82%AF%E3%83%A9%E3%83%83%E3%82%B7%E3%83%A5%EF%BC%89/)（未報告） — `is_singular = self.support.check(sample)` の真偽反転により正常サンプルを再抽選し、`has_rsample=True` なのに逆伝播が常時 `RuntimeError` でクラッシュする。
- **`[Critical]`** [PyTorch `clip_grad_norm_`（共有勾配の√2水増し・二重縮小）](PyTorch%20clip_grad_norm_%EF%BC%88%E5%85%B1%E6%9C%89%E5%8B%BE%E9%85%8D%E3%81%AE%E2%88%9A2%E6%B0%B4%E5%A2%97%E3%81%97%E3%81%A8%E4%BA%8C%E9%87%8D%E7%B8%AE%E5%B0%8F%EF%BC%89/)（未報告） — 共有 `.grad` を含むリストで総ノルムが √2 倍に水増しされ、CPU ではクリップ係数が2回掛かる（二乗縮小）。
- **`[Critical]`** [bitsandbytes Triton 8-bit 最適化器（Lion・Adagradの減衰入れ替わり）](bitsandbytes%20Triton%208-bit%20%E6%9C%80%E9%81%A9%E5%8C%96%E5%99%A8%EF%BC%88Lion%E3%83%BBAdagrad%E3%81%AE%E6%B8%9B%E8%A1%B0%E5%85%A5%E3%82%8C%E6%9B%BF%E3%82%8F%E3%82%8A%EF%BC%89/)（Lean 4 · 未報告） — `OPTIMIZER_ID == 2` の誤記でLionとAdagradの重み減衰が入れ替わる。

### Attention・位置表現・適応・拡散・SAE（16）

- **`[Critical]`** [AFMoE・GPT-OSS（パック系列の文書間リーク）](AFMoE%E3%83%BBGPT-OSS%EF%BC%88%E3%83%91%E3%83%83%E3%82%AF%E7%B3%BB%E5%88%97%E3%81%AE%E6%96%87%E6%9B%B8%E9%96%93%E3%83%AA%E3%83%BC%E3%82%AF%EF%BC%89/)（既報） — `position_ids` 未渡しによりパック系列で文書境界を越えて注意が漏れる（関連 #51072）。
- **`[Critical]`** [BitNet GPU（wqkv weight_scaleの3等分インデックス誤り）](BitNet%20GPU%EF%BC%88wqkv%20weight_scale%E3%81%AE3%E7%AD%89%E5%88%86%E3%82%A4%E3%83%B3%E3%83%87%E3%83%83%E3%82%AF%E3%82%B9%E8%AA%A4%E3%82%8A%EF%BC%89/)（Lean 4 · 未報告） — CUDAカーネルが `wqkv`（2560/640/640行）を1280行ずつ3等分してスケールを参照し、1920/3840行で誤ったスケールを掛ける。
- **`[Critical]`** [Diffusers FlowMatchEuler（per_token_timestepsのdt符号反転）](Diffusers%20FlowMatchEuler%EF%BC%88per_token_timesteps%E3%81%AEdt%E7%AC%A6%E5%8F%B7%E5%8F%8D%E8%BB%A2%EF%BC%89/)（Lean 4 · 未報告） — `per_token_timesteps` 分岐だけが `dt = current_sigma - next_sigma`（正）を計算しており、Euler 更新の符号が反転する。
- **`[Critical]`** [Min-SNR Diffusion（_predict_xstart_from_vのt.shape誤ブロードキャスト）](Min-SNR%20Diffusion%EF%BC%88_predict_xstart_from_v%E3%81%AEt.shape%E8%AA%A4%E3%83%96%E3%83%AD%E3%83%BC%E3%83%89%E3%82%AD%E3%83%A3%E3%82%B9%E3%83%88%EF%BC%89/)（未報告） — `_predict_xstart_from_v` が `x_t.shape` ではなく `t.shape` でブロードキャストし、`B != W` でクラッシュ、`B == W` でサイレント誤計算を起こす。
- **`[Critical]`** [PyTorch MultiheadAttention（need_weightsによるNaN・0反転）](PyTorch%20MultiheadAttention%EF%BC%88need_weights%E3%81%AB%E3%82%88%E3%82%8BNaN%E3%83%BB0%E5%8F%8D%E8%BB%A2%EF%BC%89/)（未報告） — `need_weights` の切り替えで全マスク行の出力が `NaN` と `0.0` に反転する。
- `[High]` [DeepSeek-V4（圧縮AttentionとSDPA・パディング）](DeepSeek-V4%EF%BC%88%E5%9C%A7%E7%B8%AEAttention%E3%81%A8SDPA%E3%83%BB%E3%83%91%E3%83%87%E3%82%A3%E3%83%B3%E3%82%B0%EF%BC%89/)（未報告） — SDPAで圧縮Attentionが無効化され、圧縮器はパディングと位置オフセットを無視する。
- `[High]` [Llama 4（NoPE温度調整の位置ID無視）](Llama%204%EF%BC%88NoPE%E6%B8%A9%E5%BA%A6%E8%AA%BF%E6%95%B4%E3%81%AE%E4%BD%8D%E7%BD%AEID%E7%84%A1%E8%A6%96%EF%BC%89/)（未報告） — `attn_temperature_tuning` が左パディングと `position_ids` を無視する。
- `[High]` [PEFT DoRA（lora_dropout併用時のベース経路二重計算）](PEFT%20DoRA%EF%BC%88lora_dropout%E4%BD%B5%E7%94%A8%E6%99%82%E3%81%AE%E3%83%99%E3%83%BC%E3%82%B9%E7%B5%8C%E8%B7%AF%E4%BA%8C%E9%87%8D%E8%A8%88%E7%AE%97%EF%BC%89/)（未報告） — 訓練時に `lora_dropout > 0` を指定すると、DoRA が `base_layer(x_drop)` を再計算しつつ未ドロップの `base_layer(x)` を加算する。
- `[High]` [SAELens JumpReLU（論文のReLU前活性化の欠落）](SAELens%20JumpReLU%EF%BC%88%E8%AB%96%E6%96%87%E3%81%AEReLU%E5%89%8D%E6%B4%BB%E6%80%A7%E5%8C%96%E3%81%AE%E6%AC%A0%E8%90%BD%EF%BC%89/)（Lean 4 · 未報告） — `JumpReLU` / `Step` の前に論文 Appendix J の `relu(...)` がなく、負の前活性化で閾値勾配がゼロになる。
- `[High]` [Transformers SDPA Backend（s_aux Attention Sinkの無警告破棄）](Transformers%20SDPA%20Backend%EF%BC%88s_aux%20Attention%20Sink%E3%81%AE%E7%84%A1%E8%AD%A6%E5%91%8A%E7%A0%B4%E6%A3%84%EF%BC%89/)（未報告） — `s_aux` がSDPA経路で警告なしに破棄される。
- `[Medium]` [Autoformer](Autoformer%EF%BC%9A%20Decomposition%20Transformers%20with%20Auto-Correlation%20for%20Long-Term%20Series%20Forecasting/)（Lean 4 · Rocq · 既知制約） — 訓練中の遅延選択は同じバッチの他の系列に依存する。
- `[Medium]` [DeepSeek-V3.2（DSA Indexer Top-K同値タイブレーク）](DeepSeek-V3.2%EF%BC%88DSA%20Indexer%20Top-K%E5%90%8C%E5%80%A4%E3%82%BF%E3%82%A4%E3%83%96%E3%83%AC%E3%83%BC%E3%82%AF%EF%BC%89/)（未報告） — ゼロ多発と `topk` タイブレークでキャッシュ・チャンク分割時の出力が変わる。
- `[Medium]` [PEFT OFT・PSoft（Cayley-Neumann展開のoff-by-one）](PEFT%20OFT%E3%83%BBPSoft%EF%BC%88Cayley-Neumann%E5%B1%95%E9%96%8B%E3%81%AEoff-by-one%EF%BC%89/)（Lean 4 · 未報告） — `range(3, num_neumann_terms - 1)` の off-by-one により、`t=5` が4次多項式になり直交性誤差が正しい5項積の約27倍になる。
- `[Medium]` [RoFormer / RoPE](RoFormer%EF%BC%9A%20Enhanced%20Transformer%20with%20Rotary%20Position%20Embedding/)（Lean 4 · 既報） — 保存重みが一致しても再読込で回転周波数が変わる。
- `[Medium]` [Transformers RoPE（`head_dim=None` フォールバック欠落）](Transformers%20RoPE%EF%BC%88head_dim%3DNone%E3%81%A7%E3%81%AE%E3%83%95%E3%82%A9%E3%83%BC%E3%83%AB%E3%83%90%E3%83%83%E3%82%AF%E6%AC%A0%E8%90%BD%EF%BC%89/)（未報告） — `dynamic`/`yarn`/`longrope` が `getattr(config, 'head_dim', ...)` で `None` をそのまま受け取り `TypeError` でクラッシュする（`linear`/`llama3` と不一致）。
- `[Medium]` [Transformers YaRN RoPE（ネスト `rope_parameters` の `truncate` 誤参照）](Transformers%20YaRN%20RoPE%EF%BC%88%E3%83%8D%E3%82%B9%E3%83%88rope_parameters%E3%81%A7%E3%81%AEtruncate%E5%8F%82%E7%85%A7%E5%85%88%E8%AA%A4%E3%82%8A%EF%BC%89/)（未報告） — 層別ネスト `rope_parameters` で親辞書から `truncate` を読んでしまい、層ごとの `truncate=False` が無警告無視され逆周波数が最大40.6%ズレる。

### マルチモーダル・音声（5）

- **`[Critical]`** [GLM-4V・GLM-46V（ビーム拡張時の動画特徴ドロップ）](GLM-4V%E3%83%BBGLM-46V%EF%BC%88%E3%83%93%E3%83%BC%E3%83%A0%E6%8B%A1%E5%BC%B5%E6%99%82%E3%81%AE%E5%8B%95%E7%94%BB%E7%89%B9%E5%BE%B4%E3%83%89%E3%83%AD%E3%83%83%E3%83%97%EF%BC%89/)（既報） — `video_token_id` 参照不整合でビーム拡張時に動画特徴が全脱落（#49274）。
- **`[Critical]`** [Gemma 4 Unified（forwardとgenerateの画像マスク不一致）](Gemma%204%20Unified%EF%BC%88forward%E3%81%A8generate%E3%81%AE%E7%94%BB%E5%83%8F%E3%83%9E%E3%82%B9%E3%82%AF%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/)（未報告） — 汎用マスク生成関数の誤用で未来トークン参照と窓逸脱が起きる。
- **`[Critical]`** [Nemotron ASR Streaming（チャンク0有効フレーム欠落・マスク反転）](Nemotron%20ASR%20Streaming%EF%BC%88%E3%83%81%E3%83%A3%E3%83%B3%E3%82%AF0%E6%9C%89%E5%8A%B9%E3%83%95%E3%83%AC%E3%83%BC%E3%83%A0%E6%AC%A0%E8%90%BD%E3%83%BB%E3%83%9E%E3%82%B9%E3%82%AF%E5%8F%8D%E8%BB%A2%EF%BC%89/)（未報告） — チャンク0の有効フレーム欠落と、eager経路のマスク反転による全NaN（PR #48817）。
- **`[Critical]`** [Phi-4-multimodal（音声エンコーダのマスク破棄）](Phi-4-multimodal%EF%BC%88%E9%9F%B3%E5%A3%B0%E3%82%A8%E3%83%B3%E3%82%B3%E3%83%BC%E3%83%80%E3%81%AE%E3%83%9E%E3%82%B9%E3%82%AF%E7%A0%B4%E6%A3%84%EF%BC%89/)（未報告） — bool マスクを `masked_fill` せず加算し、注意質量の半分超が禁止キーへ漏れる。
- `[High]` [Gemma 4（PLE逆引きとKV共有Prefill）](Gemma%204%EF%BC%88PLE%E9%80%86%E5%BC%95%E3%81%8D%E3%81%A8KV%E5%85%B1%E6%9C%89Prefill%EF%BC%89/)（既報） — 非スケール pad 行参照と `NoneType` 添字で例外終了（#51857・#51578）。

### キャッシュ・マスク・SSM・生成（19）

- **`[Critical]`** [Bamba（キャッシュ時position_idsの0リセット）](Bamba%EF%BC%88%E3%82%AD%E3%83%A3%E3%83%83%E3%82%B7%E3%83%A5%E6%99%82position_ids%E3%81%AE0%E3%83%AA%E3%82%BB%E3%83%83%E3%83%88%EF%BC%89/)（既報） — 毎ステップの RoPE 位置が 0 に戻る（#52145）。
- **`[Critical]`** [Mamba・Jamba（複数トークン時の再帰状態破棄）](Mamba%E3%83%BBJamba%EF%BC%88%E8%A4%87%E6%95%B0%E3%83%88%E3%83%BC%E3%82%AF%E3%83%B3%E6%99%82%E3%81%AE%E5%86%8D%E5%B8%B0%E7%8A%B6%E6%85%8B%E7%A0%B4%E6%A3%84%EF%BC%89/)（既報） — キャッシュありの複数トークン投入で再帰状態がゼロ初期化される（#50195）。
- **`[Critical]`** [StaticSlidingWindowLayer（crop後のKVキャッシュ破損）](StaticSlidingWindowLayer%EF%BC%88crop%E5%BE%8C%E3%81%AEKV%E3%82%AD%E3%83%A3%E3%83%83%E3%82%B7%E3%83%A5%E7%A0%B4%E6%90%8D%EF%BC%89/)（未報告） — 満杯後の `crop()` でテンソル版 `cumulative_length` が古いまま残る。
- **`[Critical]`** [Transformers `create_causal_mask`（`is_causal=False` での文書間リーク）](Transformers%20create_causal_mask%EF%BC%88is_causal%3DFalse%E3%81%A7%E3%81%AEposition_ids%E7%A0%B4%E6%A3%84%E3%81%A8%E6%96%87%E6%9B%B8%E9%96%93%E3%83%AA%E3%83%BC%E3%82%AF%EF%BC%89/)（未報告） — `is_causal=False` 分岐が `position_ids` 等を `**kwargs` へ無警告破棄し、パック系列で文書境界を越えた注意リークが発生する。
- **`[Critical]`** [Universal Speculative Decoding（LM Head置換とID空間混在）](Universal%20Speculative%20Decoding%EF%BC%88LM%20Head%E7%BD%AE%E6%8F%9B%E3%81%A8ID%E7%A9%BA%E9%96%93%E6%B7%B7%E5%9C%A8%EF%BC%89/)（未報告） — 剪定済み LM head の置換と `_MapInputEmbedding` のID空間混在で無損失性が崩れる。
- `[High]` [Mamba2・Nemotron-H・Zamba2（dt_limit不一致）](Mamba2%E3%83%BBNemotron-H%E3%83%BBZamba2%EF%BC%88dt_limit%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/)（既報） — `dt_limit` がチャンク経路のみに適用される（#49465・#50187）。
- `[High]` [Qwen](Qwen%20Technical%20Report/)（Lean 4 · Z3 · 既報） — キャッシュに2トークン追加すると後の値が前の出力に混ざる。
- `[High]` [Whisper](Robust%20Speech%20Recognition%20via%20Large-Scale%20Weak%20Supervision/)（Lean 4 · Z3 · 既報） — キャッシュ追加時に参照する三角マスクの位置がずれる。
- `[High]` [SynthID Text Watermark（Assisted Decodingでの透かし崩壊）](SynthID%20Text%20Watermark%EF%BC%88Assisted%20Decoding%E3%81%A7%E3%81%AE%E9%80%8F%E3%81%8B%E3%81%97%E5%B4%A9%E5%A3%8A%EF%BC%89/)（既報） — 棄却ドラフトが透かし履歴を汚染する（#50051）。
- `[High]` [Top-H Decoding： Adapting the Creativity and Coherence with Bounded Entropy in Text Generation](Top-H%20Decoding%EF%BC%9A%20Adapting%20the%20Creativity%20and%20Coherence%20with%20Bounded%20Entropy%20in%20Text%20Generation/)（未報告） — 論文・公式コード・HF が3通りに不一致（約4.8倍の質量差・OOBクラッシュ）。
- `[High]` [Transformers Assisted Decoding（mm_token_type_ids未拡張）](Transformers%20Assisted%20Decoding%EF%BC%88mm_token_type_ids%E6%9C%AA%E6%8B%A1%E5%BC%B5%EF%BC%89/)（未報告） — assisted decoding で `mm_token_type_ids` が未拡張のまま渡され形状不一致になる。
- `[High]` [Transformers Assisted Decoding（stop_strings超過・Prompt Lookup候補禁止）](Transformers%20Assisted%20Decoding%EF%BC%88stop_strings%E8%B6%85%E9%81%8E%E3%83%BBPrompt%20Lookup%E5%80%99%E8%A3%9C%E7%A6%81%E6%AD%A2%EF%BC%89/)（未報告） — Prompt Lookupの偽ロジットによる候補禁止（未報告）と、ブロック途中の `stop_strings` 無視（#48039）。
- `[High]` [Transformers `StopStringCriteria`（トークン内部分一致による早期停止誤爆）](Transformers%20StopStringCriteria%EF%BC%88%E3%83%88%E3%83%BC%E3%82%AF%E3%83%B3%E5%86%85%E9%83%A8%E5%88%86%E4%B8%80%E8%87%B4%E3%81%AB%E3%82%88%E3%82%8B%E6%97%A9%E6%9C%9F%E5%81%9C%E6%AD%A2%E8%AA%A4%E7%88%86%EF%BC%89/)（未報告） — 末尾一致だけでなく最新トークン内部に停止文字列が含まれるだけで即時停止する（`'Unavailable'`＋`['b']` 等で偽陽性停止）。
- `[Medium]` [T5](Exploring%20the%20Limits%20of%20Transfer%20Learning%20with%20a%20Unified%20Text-to-Text%20Transformer/)（Lean 4 · Z3 · 既知制約） — 全位置を隠した行でマスク対象の値が出力に影響する。
- `[Medium]` [Transformers](HuggingFace%27s%20Transformers%EF%BC%9A%20State-of-the-art%20Natural%20Language%20Processing/)（Lean 4 · 既報） — 左パディングが生成制約でEOS禁止として働く。
- `[Medium]` [Mamba・Mamba2（past_key_valuesの無警告無視）](Mamba%E3%83%BBMamba2%EF%BC%88past_key_values%E3%81%AE%E7%84%A1%E8%AD%A6%E5%91%8A%E7%84%A1%E8%A6%96%EF%BC%89/)（未報告） — 旧引数名 `past_key_values=` を警告ゼロで無視する。
- `[Medium]` [Transformers Beam Search（pad_token_id=0のfalsy誤判定）](Transformers%20Beam%20Search%EF%BC%88pad_token_id%3D0%E3%81%AEfalsy%E8%AA%A4%E5%88%A4%E5%AE%9A%EF%BC%89/)（Lean 4 · 既報） — `pad_token_id=0` が falsy 判定され終了済み系列が EOS で埋まる（#50857）。
- `[Medium]` [Transformers `DynamicSlidingWindowLayer`（`sliding_window=1` 無制限膨張）](Transformers%20DynamicSlidingWindowLayer%EF%BC%88sliding_window%3D1%E3%81%A7%E3%81%AE%E7%84%A1%E5%88%B6%E9%99%90%E8%86%A8%E5%BC%B5%EF%BC%89/)（未報告） — `[-self.sliding_window + 1 :]` が `[0:]` となり切り詰めが一切効かず、キャッシュが `1→2→3→4` と膨張してマスク長 `1` と食い違う。
- `[Medium]` [Transformers token_healing（BOS→PAD未復元）](Transformers%20token_healing%EF%BC%88BOS%E2%86%92PAD%E6%9C%AA%E5%BE%A9%E5%85%83%EF%BC%89/)（未報告） — BOS を PAD に置換したまま復元せず空白も削除する。

### MoE・学習処理・RL（8）

- **`[Critical]`** [Liger-Kernel VESPO（vLLM token_maskのlog(0)による勾配消失）](Liger-Kernel%20VESPO%EF%BC%88vLLM%20token_mask%E3%81%AElog%280%29%E3%81%AB%E3%82%88%E3%82%8B%E5%8B%BE%E9%85%8D%E6%B6%88%E5%A4%B1%EF%BC%89/)（既報） — `vllm_is_ratio == 0` のトークンをマスクせず `log()` に通すため、系列全体の `phi_seq` と損失がゼロに崩壊する（#1783）。
- **`[Critical]`** [ORPO](ORPO%EF%BC%9A%20Monolithic%20Preference%20Optimization%20without%20Reference%20Model/)（Lean 4 · Rocq · Z3 · 既報） — 右端にPADを足すだけで選好の順序が逆転する。
- **`[Critical]`** [Transformers `Whole Word Masking`（バイトレベルBPEでの全文1語崩壊）](Transformers%20Whole%20Word%20Masking%EF%BC%88%E3%83%90%E3%82%A4%E3%83%88%E3%83%AC%E3%83%99%E3%83%ABBPE%E3%81%A7%E3%81%AE%E5%85%A8%E6%96%871%E8%AA%9E%E5%B4%A9%E5%A3%8A%EF%BC%89/)（未報告） — オフセット隙間のみで単語境界を判定するため、空白を先頭に吸収するバイトレベルBPEでは文全体が1語扱いになり「全マスクか0マスク」に崩壊する。
- **`[Critical]`** [verl（rollout_rs K1棄却サンプリングの境界反転）](verl%EF%BC%88rollout_rs%20K1%E6%A3%84%E5%8D%B4%E3%82%B5%E3%83%B3%E3%83%97%E3%83%AA%E3%83%B3%E3%82%B0%E3%81%AE%E5%A2%83%E7%95%8C%E5%8F%8D%E8%BB%A2%EF%BC%89/)（Lean 4 · 未報告） — `token_k1 = -log_ratio` を `[log(lower), log(upper)]` と直接比較するため、非対称な比の閾値が逆数側へ反転する。
- `[High]` [DeepScaleR / verl](DeepScaleR%EF%BC%9A%20Surpassing%20O1-Preview%20with%20a%201.5B%20Model%20by%20Scaling%20RL/)（Lean 4 · Rocq · Z3 · 既報） — 分割に依存する勾配。
- `[High]` [Liger-Kernel LUSPO（パディング混入と正規化不一致）](Liger-Kernel%20LUSPO%EF%BC%88%E3%83%91%E3%83%87%E3%82%A3%E3%83%B3%E3%82%B0%E6%B7%B7%E5%85%A5%E3%81%A8%E6%AD%A3%E8%A6%8F%E5%8C%96%E4%B8%8D%E4%B8%80%E8%87%B4%EF%BC%89/)（既報） — `loss_type="luspo"` が `per_token_loss` に `attention_mask` を掛けず、`token` レベルや `beta != 0` でパディングが混入する（#1710）。
- `[Medium]` [Differential Transformer](Differential%20Transformer/)（Lean 4 · Rocq · 既知制約） — 鍵の複製順で差分の相手が変わる。
- `[Medium]` [Mixtral of Experts](Mixtral%20of%20Experts/)（Lean 4 · 既報） — ルーターと補助損失が異なる専門家を選ぶ。

### ベンチマーク・採点（8）

- **`[Critical]`** [EvalPlus（Mbpp 164・295の恒真式パス）](EvalPlus%EF%BC%88Mbpp%20164%E3%83%BB295%E3%81%AE%E6%81%92%E7%9C%9F%E5%BC%8F%E3%83%91%E3%82%B9%EF%BC%89/)（Lean 4 · 未報告） — `exact_match or True` により `Mbpp/164` が常に通過し、`Mbpp/295` は定数 `0` で通過する。
- **`[Critical]`** [SimpleQA（openai simple-evalsの判定反転）](SimpleQA%EF%BC%88openai%20simple-evals%E3%81%AE%E5%88%A4%E5%AE%9A%E5%8F%8D%E8%BB%A2%EF%BC%89/)（Lean 4 · 未報告） — 文字正規表現が単語応答に誤一致し `CORRECT` と `NOT_ATTEMPTED` が反転する。
- `[High]` [BIG-Bench Hard（lm-eval-harnessのbbh_cot_fewshot抽出切り詰め）](BIG-Bench%20Hard%EF%BC%88lm-eval-harness%E3%81%AEbbh_cot_fewshot%E6%8A%BD%E5%87%BA%E5%88%87%E3%82%8A%E8%A9%B0%E3%82%81%EF%BC%89/)（Lean 4 · 既報） — 末尾1文字要求の正規表現で `123` が `12` に切れて 0 点になる（関連 #4720）。
- `[High]` [IFEval](Instruction-Following%20Evaluation%20for%20Large%20Language%20Models/)（Lean 4 · Rocq · 既報） — 言語を判定できない出力が言語指定の検査を通る。
- `[High]` [LiveCodeBench（入力エコー除外による分母縮小・pass@k未ガード）](LiveCodeBench%EF%BC%88%E5%85%A5%E5%8A%9B%E3%82%A8%E3%82%B3%E3%83%BC%E9%99%A4%E5%A4%96%E3%81%AB%E3%82%88%E3%82%8B%E5%88%86%E6%AF%8D%E7%B8%AE%E5%B0%8F%E3%83%BBpass%40k%E6%9C%AA%E3%82%AC%E3%83%BC%E3%83%89%EF%BC%89/)（既報） — 部分文字列除外で分母が縮小し pass@1 が水増し、`k > n` で `1.0` を返す（#158・#187）。
- `[High]` [LongBench](LongBench%EF%BC%9A%20A%20Bilingual%2C%20Multitask%20Benchmark%20for%20Long%20Context%20Understanding/)（Lean 4 · Rocq · 既知制約） — 正解そのものを渡してもコード採点がゼロになる。
- `[High]` [MMLU-Pro](MMLU-Pro%EF%BC%9A%20A%20More%20Robust%20and%20Challenging%20Multi-Task%20Language%20Understanding%20Benchmark/)（Lean 4 · Rocq · 既知制約） — 誤答のみ再試行するオプションは正解ラベルを参照する。
- `[High]` [RULER](RULER%EF%BC%9A%20What%27s%20the%20Real%20Context%20Size%20of%20Your%20Long-Context%20Language%20Models%EF%BC%9F/)（Lean 4 · 未報告） — 一部の頻度課題は単語を数えずに位置だけで解ける。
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

`--run-torch` には PyTorch、`check_formal_axioms.py` / `verify_all.py` にはそれぞれ Lean 4 / Rocq / Z3 が必要です。各事例の対象バージョンと外部ファイル手順は [REPRODUCE.md](REPRODUCE.md) を参照してください。

> [!CAUTION]
> **再掲（AI 生成・人手未確認）:** 本文書および収録ケースの記述・重要度ランクは AI が作成したもので、人手による確認は行っていません。結論をそのまま鵜呑みにせず、上の検証コマンドや各フォルダの原典リンクからご自身で裏取りしてください。誤りを見つけた場合は Issue や PR でお知らせください。

## ライセンス

[MIT](LICENSE)。参照している外部論文・コード・データの権利は各提供元の条件に従う。
