# GLM-4V・GLM-46V（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**動画プレースホルダーに `image_token_id` を使う一方、ビーム拡張は `video_token_id` を数えるため特徴が全脱落する。**

[既報 #49274](https://github.com/huggingface/transformers/issues/49274) · [関連 PR #52199](https://github.com/huggingface/transformers/pull/52199) · [一覧](../README.md)

Transformers 5.24.1 の `glm4v` / `glm46v`（および同系 `glm4v_moe` / `glm_ocr`）は動画プレースホルダーを `image_token_id` として展開する一方、ビーム拡張処理は `video_token_id` の出現数を参照する。`expand_size=2` の最小検証では `glm46v`・`glm4v` とも画像特徴は 2 グループ得られるが、動画特徴は **0 グループ** になる。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
