# Example Paper or Operator Title

> [!WARNING]
> **AI-generated / not human-reviewed (not a definitive claim):** Treat this write-up, interpretation, and reproducer as a candidate lead to verify against the primary source.

**One-sentence summary of the candidate discrepancy or boundary condition.**

[Source reference](https://arxiv.org/abs/0000.00000) · [Index (EN)](../../README.en.md) · [Index (JA)](../../README.md)

## Claim / Expected Property

State the exact equation, algorithm step, or API invariant from the pinned reference.

## Minimal Counterexample

Describe the minimal input and the exact numeric discrepancy observed.

## Matched Control

Describe the control condition (e.g. exact arithmetic, FP64 reference, or fixed code) that isolates the cause.

## Visual & Data-Integrity Evidence

![Verification plot](verification.svg)

- **Numeric check:** exact observed vs expected numbers from `reproduce.py`.
- **Control:** matched baseline confirming the discrepancy disappears or differs as expected.
- **Data integrity:** verify distinct inputs, non-empty outputs, hashes, cross-split/cross-date consistency, and absence of unexpected identical values.

## Scope and Limitations

State clearly what this check does **not** claim (e.g. production incidence, published model rankings, or author intent).

## Verification Artifacts

[case.json](case.json) · [reproduce.py](reproduce.py) · [expected.txt](expected.txt) · [verification.svg](verification.svg)

Run `python3 reproduce.py` (or `python3 scripts/validate.py --case "<your-folder>"` from the repository root).
