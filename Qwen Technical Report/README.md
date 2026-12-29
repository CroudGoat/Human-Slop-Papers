# Qwen Technical Report

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**キャッシュに2トークン追加すると後の値が前の出力に混ざる。**

[実装の境界条件の参照元](https://arxiv.org/abs/2309.16609) · [一覧](../README.md)

初代QwenのSDPA経路で、QとKをゼロ、Vを1,2,3,4,5とした。先頭3個をキャッシュした後、4番目だけを追加すると平均2.5。末尾2個をまとめて追加すると4番目は3になり、5番目を105に変えると23になる。全列一括なら4番目は常に2.5。

[該当コード](https://huggingface.co/Qwen/Qwen-7B/blob/ef3c5c9c57b252f3149c1408daf4d649ec8b6c85/modeling_qwen.py#L501)はクエリ長と鍵長が異なると因果マスクを作らない。6配布先のファイルは同一ハッシュで、動作確認は代表1本。通常の1トークン生成では再現しない。[既報 #979](https://github.com/QwenLM/Qwen/issues/979)

リンク先の modeling_qwen.py を Qwen.txt として配置し、python3 qwen.py を実行する。

## 検証資料

[qwen.py](qwen.py) · [qwen.jsonl](qwen.jsonl) · [revisions.txt](revisions.txt) · [hashes.txt](hashes.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

## 検証画像・データ整合性

![Verification plot](verification.svg)

- **数値検証:** On 2-token cache append with V5=105, token-4 output jumps from 2.5 to 23.0 (identical for padding_mask false/true).
- **対照条件:** Single-token append and full-sequence evaluation keep token-4 output strictly at 2.5 regardless of V5 in {5, 105}.
- **データ整合性:** hashes.txt confirms all 6 pinned Qwen model repos share identical SHA-256 (7482892d...daac7) across distinct commit revisions in revisions.txt.
- **再生成:** `python3 scripts/generate_visuals.py`

## 形式検証・判定（Verdict）

- **判定:** `impl-mismatch-proven`
- **誤り／不一致の命題:** Multi-token cache append without explicit causal mask matches causal attention output.
- **修正版の正の定理:** Causal masking ignores future tokens; unmasked diff equals (v4' - v4)/5.
- **検証コード:** [Lean 4](../formal/lean/QwenCache.lean) · [Z3](../formal/z3/verify_all.py)
