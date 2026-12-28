## Summary

<!-- What changes and why. -->

## Category and status

- Category: <!-- math / implementation / numerics / benchmark / other -->
- Status: <!-- unreported / upstream-reported / upstream-fixed / mathematical-property / known-limitation / n/a -->

## Pinned references

<!-- arXiv ID and equation/section, 40-char commit permalink, or exact package version. Include prior art. -->

## Verification output

<!-- Paste the output of `python3 scripts/validate.py --check-catalog --check-visuals --audit-claims` (add `--run-torch --strict-torch-diff` for PyTorch cases). -->

```text
```

## Visual & Data-Integrity Evidence

<!-- Embed or link the verification plot (`verification.svg` / PNG screenshot) generated from real outputs, and summarize the data-integrity check (distinct inputs, duplicate/label conflicts, cross-split/cross-date identical-value checks, or SHA-256 verification). -->

## Checklist

For changes that do not add or alter a case, mark inapplicable items "n/a".

- [ ] Backed by concrete numeric verification (not logic-only or premise-only criticism).
- [ ] A matched control is included in both `reproduce.py` and `case.json` (`evidence.control`).
- [ ] A visual verification artifact (`verification.svg` or `<=1 MB` raster image) is embedded in `README.md` and declared in `evidence.visual`.
- [ ] Data-integrity checks (hashes, duplicates, cross-split/date consistency, or exact arithmetic) are recorded in `evidence.data_integrity`.
- [ ] No PDFs, weights, large blobs, unsafe SVGs, or local paths are committed.
- [ ] Both `README.md` and `README.en.md` are updated, and `catalog.json` / `llms.txt` are synced.
- [ ] Scope and non-claims are stated neutrally.
- [ ] AI assistance is disclosed if used, and a human has verified the result.
