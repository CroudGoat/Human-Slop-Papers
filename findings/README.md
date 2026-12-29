# PaperCVE Evidence Archive

English · [日本語](README.ja.md)

Each `<issue-number>.json` preserves a maintainer-reviewed PaperCVE finding and its verification history. Inclusion records a review of the evidence; a claim can remain disputed or unfixed after archival.

Archived findings can also be linked from top-level case folders via the optional `papercve` block in `case.json` or converted to a draft manifest using `python3 scripts/papercve_bridge.py import-draft --finding findings/<issue-number>.json`.

## Maintainer Setup (One-Time Bootstrap)

1. **Create the orphan `records` branch** on GitHub so `papercve-intake.yml` can mirror recorded evidence JSON files without touching `main`:
   ```sh
   git switch --orphan records
   git commit --allow-empty -m "Initialize PaperCVE records branch"
   git push -u origin records
   git switch main
   ```
2. **Initialize the bot-owned index Issue:** run the `PaperCVE Evidence Intake` workflow via `workflow_dispatch` with `init_index=true` (the index Issue must be authored by `github-actions[bot]`; human-authored Issues are rejected fail-closed). Optionally pin its number in repository variable `PAPERCVE_INDEX_ISSUE`.
3. **Require the live receipt check in branch protection:** `scripts/validate.py` and `scripts/papercve_bridge.py check-archives` verify archive schema and internal digest consistency offline, while the `PaperCVE Evidence Intake` (`pull-request` job) verifies archives against live GitHub bot receipts and Git blob SHAs.

[Contributing](../CONTRIBUTING.md) · [PaperCVE skill](../.agents/skills/papercve/SKILL.md) · [Record formats](../.agents/skills/papercve/references/records.md)
