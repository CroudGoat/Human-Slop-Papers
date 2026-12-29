# Universal Speculative Decoding（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**剪定済み LM head の列順とロジットの書き込み順が不一致で、投機的デコードの無損失性が崩れる。さらに `_MapInputEmbedding` が ID 空間を混在させる。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/generation/candidate_generator.py#L724-L740) · [一覧](../README.md)

Transformers 5.24.1 の `candidate_generator.py` には次の2件がある。

1. **LM head ロジット置換（724〜740・824〜841行）**: 剪定後の列は補助トークナイザの `get_vocab()` 反復順に並ぶが、`get_target_logits` は補助ID昇順で目標側へ書き込む。両者が異なると確率が別トークンに割り当てられる。反復順を `<unk>, b, a, c` に固定した最小再現では、期待 `[3.0, 2.0, 4.0, -inf, 1.0]` に対し実測 `[1.0, 3.0, 2.0, -inf, 4.0]`、1ステップ分布差は **TV = `0.498577`**。ID昇順に固定した対照は期待と一致し TV = `0.0`。
2. **`_MapInputEmbedding` のID空間混在（668〜681行）**: `map=True` で複数トークンを渡すと末尾1トークンのみ返却（`(1,2) → (1,1,4)`）し、未マップIDがテーブル外なら `IndexError`。`map=False` では剪定インデックス `3` を元ID `3` として埋め込む（正: マップ先 `1`）。

順序を固定しない場合、高速トークナイザの `get_vocab()` 反復順はプロセスごとに変わる（`PYTHONHASHSEED` では固定できない）ため、TV も実行ごとに変わる。共有4トークンの全24順序では23通りが非ゼロで、範囲は `0.055086〜0.517038`。

調査時点で該当 issue は未確認。

![Verification plot](verification.svg)

## 検証資料

[repro_usd.py](repro_usd.py) · [usd.txt](usd.txt) · [repro_e2e.py](repro_e2e.py) · [e2e.txt](e2e.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
