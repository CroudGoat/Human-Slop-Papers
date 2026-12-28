# Example Paper or Operator Title

**One-sentence summary of the verified counterexample or boundary condition.**

[Source reference](https://arxiv.org/abs/0000.00000) · [Index (EN)](../../README.en.md) · [Index (JA)](../../README.md)

## Claim / Expected Property

State the exact equation, algorithm step, or API invariant from the pinned reference.

## Minimal Counterexample

Describe the minimal input and the exact discrepancy observed.

## Matched Control

Describe the control condition (e.g. exact arithmetic, FP64 reference, or fixed code) that isolates the cause.

## Scope and Limitations

State clearly what this check does **not** claim (e.g. production incidence, published model rankings, or author intent).

## Verification Artifacts

[case.json](case.json) · [reproduce.py](reproduce.py) · [expected.txt](expected.txt)

Run `python3 reproduce.py` (or `python3 scripts/validate.py --case "<your-folder>"` from the repository root).
