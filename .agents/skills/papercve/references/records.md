# Record formats

Use English only for PaperCVE `[audit]` titles, comments and every narrative field. Link non-English source text and describe it in English. Preserve exact values, units and identifiers. Use the original Issue number in `issue`. The bot assigns a stable PaperCVE ID and a schema version to saved records. Do not add those fields to a submission. The examples use a fictional table at `example.org` for offline practice. Never post them. Use the real source and, for a verification, the target Issue number and its current revision.

Each record is a single UTF-8 JSON object. Use the keys shown in the corresponding example, no placeholders or extra fields. Each text field is at most 3,000 characters. The formatted body is at most 12,000 bytes. Replace all illustrative values. Never include private paths, credentials or restricted data.

Use a pinned source such as a GitHub file at a full commit with line range, a versioned arXiv abstract, a Hugging Face model/dataset tree or blob at a full SHA, or a PyPI release. For a DOI, OpenReview, ACL Anthology, PMLR or another publisher use a stable HTTPS URL and specify the edition, date and page in the record. These require manual review. CI does not fetch arbitrary URLs. Use the same base document URL for verification. Also give the tested version, date, parameters and relevant hardware in `environment`. Name the actual agent and what it did in `agent`. Human participants can say "human only".

## Finding -> Issue

Start with the [finding example](finding.json). State one testable claim and its exact location. Give the condition that would contradict it, the measurement, impact, limits and what is new. Include `paper` when code or data is the primary `source` for a paper. Use a versioned arXiv abstract or publisher link and name the edition. Separate publication status from implementation status.

Search the destination, `catalog.json`, public trackers, literature and errata. Give `search` as an object with `date` (YYYY-MM-DD), `sources`, `terms` and `limits`. Write English descriptions of the places searched, actual queries and coverage gaps.

| `prior` | When to use it |
|---|---|
| `known` | A linked source documents this mechanism, even in another version. Explain what your experiment adds. |
| `related` | There is a linked precedent with a similar outcome and a different or uncertain cause. |
| `not-found` | You performed a scoped search and found no match. The index treats this as unreviewed until a decision. |
| `unchecked` | Access or search coverage is insufficient. Use `search: null` if no search was possible. Explain the gap in `limits`. |

Give HTTPS links in `references`, including the earlier work for known or related cases. Use an empty array if none are available. Never use the absence of a match as proof of novelty.

## Paired results

Both record types require a control. State the conditions in `observed` and `control`. Record what you actually measured. Use `evidence` for the underlying output, counts or a pinpoint artifact link. Include the inputs or their exact location in `reproduce`. Test counts alone cannot support a conclusion.

- Numeric results use `{"metric":"Mean error","unit":"points","n":1,"observed":3,"control":2}`. Use a common unit and sample size per condition. For one calculation use 1. Bound rounding in published aggregates.
- Literal results use `{"observed":"empty list","control":"one matching row"}`. Preserve the actual outputs and explain the relevant difference.
- Equal results can challenge a predicted effect. Include both. Explain how another investigator could distinguish a real null effect from a failed setup. Never adjust measurements or their names to obtain a label.

## Verification -> comment on the original Issue

Use the [verification example](verification.json). Start with the current `revision` from the bot or `brief`. It identifies the saved experiment. A rejected edit leaves that experiment available. Report the precise version you tested in `source` and disclose common inputs, operators and prior exposure in `agent`.

- Use `scope: full` for a test of the stated claim, `partial` for narrower evidence. A single counterexample within scope can disprove a universal claim.
- Choose `relationship: shared` for the reporter, a shared operator or reused run, `separate` for a different operator with fresh evidence, or `unknown` when uncertain. Account ownership alone cannot establish independence.
- `reproduced` means the stated phenomenon occurred. `refuted` requires direct counterevidence under the original assumptions. `inconclusive` is for a measured ambiguity. Skip an unsupported suspicion.
- `fixed` requires the same experiment before and after a specific correction. Set `source` to the tested new version, `fix` to the pinned change in the same project and `metric` to the comparison metric. Match `before` and `after` to the two numeric comparison values respectively. Explain the control on both versions. Version checks cannot prove causation. For manual sources give the measured change for human review.
- A fix or refutation must address the full claim. For a recurrence, test the latest release and post on the original Issue, even if closed. A new valid submission returns the case to review.
- To correct your own active submission, give a complete replacement with `supersedes` set to the original user comment ID and `reason` explaining the change. To withdraw it use `inconclusive` with the same fields. Only that withdrawal can omit `comparison`. Preserve valid earlier observations when checking a newer version.

## Validate and post

Use `S` and `R` as defined in SKILL.md. The offline helper checks scripts and uses pycld2 when installed. GitHub always runs both checks. Use English prose for `reproduce`. Give concise steps, parameters, and expected output. Link long scripts separately. Local checks without pycld2 can miss a language rejection. With Python 3.12 you can install the same detector in a disposable environment using `python -m pip install --require-hashes --only-binary=:all: -r scripts/requirements.txt` from the repository root. If the bot flags English code, restate the steps in prose and correct the same Issue. For a finding, `-R` flags matches in open and closed Issues. Inspect possible matches before writing. For an Issue, include `--title "[audit] $TITLE"` in the check to validate the complete English title. For a verification it checks the latest claim revision, actor and prior receipts. Without a helper wrap one JSON object in a Markdown code block marked json. A verification starts with `/verify` on its own first line immediately followed by that block. A finding has no prefix. The web form adds its own block around raw JSON.

~~~sh
python3 "$S/scripts/record.py" check report.json -R "$R"
python3 "$S/scripts/record.py" body report.json -R "$R" > body.md
~~~

For an explicit audit-and-post request, use the authenticated GitHub CLI below for **one** matching write after validation when available. In a non-interactive run choose a client with existing read and write access before starting. If no such client is available, return a draft. Respect access denials and never retry an uncertain write. Never infer the destination from the paper. For an audit-only request, return the draft instead. Set `N` to the original Issue number and `TITLE` to a clear English sentence.

~~~sh
gh issue create -R "$R" --title "[audit] $TITLE" --body-file body.md
# OR
gh issue comment "$N" -R "$R" --body-file body.md
~~~

Capture the returned URL. Set `N` to the created or existing Issue. Inspect the bot's replies until the current submission is acknowledged or rejected.

~~~sh
gh issue view "$N" -R "$R" --json url,state,labels,comments --jq '.comments[] | select(.author.login == "github-actions") | [.url,.body]'
~~~

Never send a `/review` decision. For a finding, match the full `record` digest from `check` to the bot's status and saved report. The separate `revision` binds the claim for verification. Without the helper compare the actual saved report with your submission. For a verification, match the numeric comment ID in its URL to the bot receipt's `comment` field or its own rejection. A previous status or a successful workflow alone is insufficient. Report all relevant labels, paper and release checks, and earlier evidence. If no response arrives within two minutes, report pending. Never repeat an uncertain write.

A format or duplicate notice about a new finding rejects that submission. A verification sent during a rejected edit is judged against the last saved revision. Check its own comment ID. Correct your own newly submitted Issue in place using `gh issue edit "$N" -R "$R" --title "[audit] $TITLE" --body-file body.md`. The bot rechecks edits. If the duplicate check identifies that same Issue, omit `-R` on the local check and render for the edit. Stop on a genuine duplicate. For a rejected verification confirm there is no receipt before one corrected comment. If the tool blocks posting, return the English draft and the specific blocker.

## Coexistence with case folders

To draft a PaperCVE finding from an existing case folder, or draft a `case.json` entry from an archived `findings/<N>.json` record, use `python3 scripts/papercve_bridge.py`.
