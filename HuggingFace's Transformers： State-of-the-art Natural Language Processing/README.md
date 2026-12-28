# HuggingFace's Transformers: State-of-the-art Natural Language Processing

**左パディングが生成制約でEOS禁止として働く。**

[実装の境界条件の参照元](https://arxiv.org/abs/1910.03771) · [一覧](../README.md)

Transformers 5.24.1でEOSとPADをともに0に設定。encoder_no_repeat_ngram_size=1を使うと、[生成制約の処理](https://github.com/huggingface/transformers/blob/aeedfcfe01a2e3a893812e151563f03eac7d31de/src/transformers/generation/logits_process.py)が元の入力IDにある左PADまで禁止対象に含める。注意マスクを明示しても、単独入力では選べるEOSがパディング時に選べなくなった。

Llama、Qwen2、Mistralの小型ランダムモデル各3シード。constraints.pyではEOSバイアスとtop-pを使用、unbiased.pyでは両方を除いた。出力の3組は順に単独、パディングあり、パディングありで制約なし。末尾は加工前ロジットの最大差。禁止語指定も別に記録した。[関連PR](https://github.com/huggingface/transformers/pull/52033)。ライブラリの後年の実装に関する検証。

## 検証資料

[constraints.py](constraints.py) · [constraints.txt](constraints.txt) · [unbiased.py](unbiased.py) · [control.txt](control.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

## 検証画像・データ整合性

![Verification plot](verification.svg)

- **数値検証:** Across 9 (model, seed) runs (Llama/Qwen2/Mistral x 3), EOS(=0) is selected 9/9 unpadded (100%) vs 0/9 left-padded (0%) under encoder_no_repeat_ngram_size=1.
- **対照条件:** Removing the constraint on the same left-padded inputs restores EOS selection to 9/9 (100%); unbiased control logs raw logit max diffs <=4.5e-8.
- **データ整合性:** constraints.txt and control.txt cover 27 distinct (model, seed, constraint) rows each with verified version headers.
- **再生成:** `python3 scripts/generate_visuals.py`
