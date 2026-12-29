# Differential Transformer

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**鍵の複製順で差分の相手が変わる。**

[原資料の参照元](https://arxiv.org/abs/2410.05258) · [一覧](../README.md)

[論文の式(1)](https://arxiv.org/pdf/2410.05258)は、二組のクエリと鍵でそれぞれ注意分布を作り、片方からもう片方の定数倍を引く。GQAでは複数のクエリヘッドが同じ鍵を共有する。

鍵のペアを(a,b)、複製数を2とする。

- [通常版の83〜112行](https://github.com/microsoft/unilm/blob/94f48d23a0ee53210c4f81f82432418f21724cc8/Diff-Transformer/multihead_diffattn.py#L83-L112)は、平坦化した鍵を個別に複製する。[複製関数](https://github.com/microsoft/unilm/blob/94f48d23a0ee53210c4f81f82432418f21724cc8/Diff-Transformer/multihead_diffattn.py#L15-L24)の結果は(a,a,b,b)。隣同士を組に戻すと(a,a)と(b,b)になる。
- [FlashDiff2の94〜103行](https://github.com/microsoft/unilm/blob/94f48d23a0ee53210c4f81f82432418f21724cc8/Diff-Transformer/multihead_flashdiff_2.py#L94-L103)は、先に枝を分離する。各枝で鍵を共有するので、組は(a,b)と(a,b)になる。

同じ重みでも、少なくとも一方の枝で異なる鍵を使いうる。複製数1では差は消える。クエリは枝ごとに異なるので、同じ鍵を使うだけで差分がゼロになるとは限らない。移植時には鍵のペアを保って複製し、枝ごとの対応を比較すると切り分けられる。

[検算コード](../verify.py) · [出力](../expected.txt)

## CPUによる照合

リンク先の同じコミットから multihead_diffattn.py、multihead_flashdiff_1.py、multihead_flashdiff_2.py の拡張子を .txt に変えて配置し、[check.py](check.py)を実行。CPUのSDPAでFlashAttentionを代用した。8クエリヘッド、KVヘッド8・4・2・1、3シード。[各出力と鍵勾配の最大絶対差](results.jsonl)は、FlashDiff2を基準に通常版、ペア単位に修正した通常版、FlashDiff1の順。KVヘッド8では差が小さく、複製時だけ通常版が外れた。GPUカーネルの比較ではない。

## 検証画像・データ整合性

![Verification plot](verification.svg)

- **数値検証:** Upstream flat key repeat deviates from FlashDiff2 by up to 0.7697 (output, seed 0, kv=1) and 15.4061 (key grad, seed 1, kv=1) across 3 seeds (seed 0: 10.1716, seed 2: 9.6809).
- **対照条件:** At kv=8 (repeat=1) and with paired-repeat fix across all kv in {8,4,2,1}, max output diff stays <=4.8e-7.
- **データ整合性:** results.jsonl records 12 distinct (seed, kv) runs with non-identical floating-point deltas matching upstream vs paired layouts.
- **再生成:** `python3 scripts/generate_visuals.py`

## 形式検証・判定（Verdict）

- **判定:** `impl-mismatch-proven`
- **誤り／不一致の命題:** Flat key repetition (a,a,b,b) always equals paired key repetition (a,b,a,b).
- **修正版の正の定理:** Both repetition orders coincide when repeat factor is 1 (kv_heads == q_heads).
- **検証コード:** [Lean 4](../formal/lean/DifferentialTransformer.lean) · [Rocq](../formal/rocq/DifferentialTransformer.v)
