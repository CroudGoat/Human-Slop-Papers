# Human-Slop-Papers

[![Verify](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/verify.yml/badge.svg)](https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/workflows/verify.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

日本語 | [English](README.en.md) · [貢献ガイド / Contributing](CONTRIBUTING.md) · [検算手順 / Reproduce](REPRODUCE.md) · [AI / Agent Guide](AGENTS.md) · [catalog.json](catalog.json) · [llms.txt](llms.txt)

AI論文の式、公開実装、評価器を小さな反例で調べる。各フォルダは論文・技術報告の題名に対応する。ファイル名ではコロンと疑問符を全角にした。交差エントロピーは特定の論文に帰属しないため、演算名で独立させた。

> Minimal reproducible counterexamples for AI papers, reference implementations, numerical kernels, and evaluation harnesses. Worldwide Issue and PR contributions are welcome — see [README.en.md](README.en.md) and [CONTRIBUTING.md](CONTRIBUTING.md).

**数値計算の検証**　[LayerNorm](Layer%20Normalization/) · [RMSNorm](Root%20Mean%20Square%20Layer%20Normalization/) · [Gradient Clipping](On%20the%20difficulty%20of%20training%20Recurrent%20Neural%20Networks/) · [Cross Entropy](Cross%20Entropy%20Loss/) · [AdamW](Decoupled%20Weight%20Decay%20Regularization/)

[検算手順と対象バージョン](REPRODUCE.md) · `python3 scripts/validate.py --check-catalog --check-visuals --audit-claims` でリポジトリ全体・検証画像・SHA-256改ざん検知・全24件の数値主張アサーション・標準ライブラリ検算を一括検証できる。全24件に数値検証・対照条件・実データ駆動の `verification.svg`・データ整合性チェック（`evidence` フィールド）を収録しており、論理や前提のみの指摘は受理しない。探索的な検証記録。後年のライブラリに生じる現象、既報、論文の仮定に関する反例を含む。個々の事例から研究不正、実運用での頻度、論文の性能値への影響は判断しない。

## 正規化・損失・最適化

- [Layer Normalization](Layer%20Normalization/) — 出力和はゼロでも、BF16の逆伝播で勾配が残る。
- [RMSNorm](Root%20Mean%20Square%20Layer%20Normalization/) — 固定のεがあると小振幅入力でスケール不変性が崩れる。
- [Cross Entropy（実装資料）](Cross%20Entropy%20Loss/) — 同じ確率分布の勾配が共通シフトで逆転する。
- [AdamW](Decoupled%20Weight%20Decay%20Regularization/) — 低精度で重み減衰が丸め落ちる。
- [Gradient Clipping（勾配クリッピング）](On%20the%20difficulty%20of%20training%20Recurrent%20Neural%20Networks/) — 同じ勾配が分割方法によって全消失する。

## Attention・位置表現・適応

- [GQA](GQA%EF%BC%9A%20Training%20Generalized%20Multi-Query%20Transformer%20Models%20from%20Multi-Head%20Checkpoints/) — 機能が同じ2つのモデルでも、鍵の平均化後に出力が変わる。
- [LoRA](LoRA%EF%BC%9A%20Low-Rank%20Adaptation%20of%20Large%20Language%20Models/) — 初期出力が同一でも最初の更新は初期行列の向きに依存する。
- [RoFormer / RoPE](RoFormer%EF%BC%9A%20Enhanced%20Transformer%20with%20Rotary%20Position%20Embedding/) — 保存重みが一致しても再読込で回転周波数が変わる。
- [Autoformer](Autoformer%EF%BC%9A%20Decomposition%20Transformers%20with%20Auto-Correlation%20for%20Long-Term%20Series%20Forecasting/) — 訓練中の遅延選択は同じバッチの他の系列に依存する。

## キャッシュ・マスク・生成

- [Qwen](Qwen%20Technical%20Report/) — キャッシュに2トークン追加すると後の値が前の出力に混ざる。
- [Whisper](Robust%20Speech%20Recognition%20via%20Large-Scale%20Weak%20Supervision/) — キャッシュ追加時に参照する三角マスクの位置がずれる。
- [T5](Exploring%20the%20Limits%20of%20Transfer%20Learning%20with%20a%20Unified%20Text-to-Text%20Transformer/) — 全位置を隠した行でマスク対象の値が出力に影響する。
- [Transformers](HuggingFace%27s%20Transformers%EF%BC%9A%20State-of-the-art%20Natural%20Language%20Processing/) — 左パディングが生成制約でEOS禁止として働く。

## MoE・学習処理

- [Mixtral of Experts](Mixtral%20of%20Experts/) — ルーターと補助損失が異なる専門家を選ぶ。
- [Switch Transformers](Switch%20Transformers%EF%BC%9A%20Scaling%20to%20Trillion%20Parameter%20Models%20with%20Simple%20and%20Efficient%20Sparsity/) — 均等配分より小さい損失。
- [Auxiliary-Loss-Free Load Balancing](Auxiliary-Loss-Free%20Load%20Balancing%20Strategy%20for%20Mixture-of-Experts/) — 平均が均等でも各回は偏る。
- [DeepSeek-V3](DeepSeek-V3%20Technical%20Report/) — 同じ入力に二つの割り当て。
- [Differential Transformer](Differential%20Transformer/) — 鍵の複製順で差分の相手が変わる。
- [ORPO](ORPO%EF%BC%9A%20Monolithic%20Preference%20Optimization%20without%20Reference%20Model/) — 右端にPADを足すだけで選好の順序が逆転する。
- [DeepScaleR / verl](DeepScaleR%EF%BC%9A%20Surpassing%20O1-Preview%20with%20a%201.5B%20Model%20by%20Scaling%20RL/) — 分割に依存する勾配。

## ベンチマーク・採点

- [LongBench](LongBench%EF%BC%9A%20A%20Bilingual%2C%20Multitask%20Benchmark%20for%20Long%20Context%20Understanding/) — 正解そのものを渡してもコード採点がゼロになる。
- [RULER](RULER%EF%BC%9A%20What%27s%20the%20Real%20Context%20Size%20of%20Your%20Long-Context%20Language%20Models%EF%BC%9F/) — 一部の頻度課題は単語を数えずに位置だけで解ける。
- [IFEval](Instruction-Following%20Evaluation%20for%20Large%20Language%20Models/) — 言語を判定できない出力が言語指定の検査を通る。
- [MMLU-Pro](MMLU-Pro%EF%BC%9A%20A%20More%20Robust%20and%20Challenging%20Multi-Task%20Language%20Understanding%20Benchmark/) — 誤答のみ再試行するオプションは正解ラベルを参照する。
