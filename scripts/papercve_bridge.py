#!/usr/bin/env python3
"""Bridge Human-Slop-Papers case.json manifests with PaperCVE records and upstream checks."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_SKILL_SCRIPTS = str(ROOT / ".agents/skills/papercve/scripts")
_SCRIPTS = str(ROOT / "scripts")
for _p in (_SKILL_SCRIPTS, _SCRIPTS):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import record  # noqa: E402

PAPERCVE_ID_RE = re.compile(r"^PaperCVE-[1-9][0-9]*$")
FINDING_FILE_RE = re.compile(r"^findings/[1-9][0-9]*\.json$")
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
SHA40_RE = re.compile(r"(?<![0-9a-fA-F])([0-9a-f]{40})(?![0-9a-fA-F])")
REPO_AT_SHA_RE = re.compile(r"\b([\w.-]+/[\w.-]+)@([0-9a-f]{40})\b")
PKG_PIN_RE = re.compile(r"\b([A-Za-z][A-Za-z0-9._-]*)==([0-9][0-9A-Za-z._-]*)(?:\+[0-9A-Za-z._-]+)?")
GITHUB_REPO_RE = re.compile(r"^(https://github\.com/[\w.-]+/[\w.-]+)(?:/.*)?$")
PYPI_VER_RE = re.compile(r"(?:==|v)([0-9][\w.+-]*)")
MAX_ARCHIVE_BYTES = 1_000_000
ARCHIVE_TOP_KEYS = frozenset({
    "schema_version",
    "id",
    "issue_id",
    "issue",
    "snapshot_id",
    "reporter",
    "revision",
    "finding",
    "verifications",
    "review",
})
REVIEW_KEYS = frozenset({"action", "key", "comment", "reviewer", "created", "reason", "verification"})


def _extract_arxiv_from_ref(ref: str) -> str | None:
    m = re.search(r"(\d{4}\.\d{4,5})v([1-9]\d*)", ref)
    return f"https://arxiv.org/abs/{m.group(1)}v{m.group(2)}" if m else None


def normalize_pinned_source(source_url: str, pinned_ref: str) -> tuple[str, str | None]:
    """Resolve a case source_url and pinned_ref into a PaperCVE-compatible source and optional paper URL."""
    url = source_url.strip()
    ref = pinned_ref.strip()
    paper_from_ref = _extract_arxiv_from_ref(ref)
    if record.PIN.fullmatch(url) and ".." not in url:
        if paper_from_ref and paper_from_ref != url and not url.startswith("https://arxiv.org/"):
            return url, paper_from_ref
        return url, None

    # Resolve explicit owner/repo@<40-char-sha> pins (GitHub or Hugging Face).
    repo_pin = REPO_AT_SHA_RE.search(ref)
    if repo_pin:
        slug, sha = repo_pin.group(1), repo_pin.group(2)
        if url.startswith("https://huggingface.co/") and slug.lower() in url.lower():
            return f"https://huggingface.co/{slug}/tree/{sha}", paper_from_ref
        return f"https://github.com/{slug}/commit/{sha}", paper_from_ref

    arxiv_url_match = re.match(r"^https://arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})(?:v([1-9]\d*))?(?:\.pdf)?$", url)
    if arxiv_url_match:
        aid, url_ver = arxiv_url_match.group(1), arxiv_url_match.group(2)
        ver = url_ver
        if not ver:
            ref_match = re.search(rf"{re.escape(aid)}v([1-9]\d*)", ref) or re.search(r"\bv([1-9]\d*)\b", ref)
            if ref_match:
                ver = ref_match.group(1)
        if ver:
            return f"https://arxiv.org/abs/{aid}v{ver}", None
        pkg_pin = PKG_PIN_RE.search(ref)
        if pkg_pin:
            return f"https://pypi.org/project/{pkg_pin.group(1)}/{pkg_pin.group(2)}/", None
        raise ValueError(f"arXiv source requires an explicit version (vN): {url} ({ref})")

    gh_match = GITHUB_REPO_RE.match(url)
    if gh_match:
        repo_base = gh_match.group(1).removesuffix(".git")
        sha_match = SHA40_RE.search(ref)
        if sha_match:
            return f"{repo_base}/commit/{sha_match.group(1)}", paper_from_ref
        pkg_pin = PKG_PIN_RE.search(ref)
        if pkg_pin:
            return f"https://pypi.org/project/{pkg_pin.group(1)}/{pkg_pin.group(2)}/", paper_from_ref
        raise ValueError(f"GitHub source requires a 40-character commit SHA: {url} ({ref})")

    if url.startswith("https://pypi.org/project/"):
        pkg = url.rstrip("/").split("/")[-1]
        ver_match = PYPI_VER_RE.search(ref)
        if ver_match:
            ver = ver_match.group(1).split("+", 1)[0]
            return f"https://pypi.org/project/{pkg}/{ver}/", paper_from_ref
        raise ValueError(f"PyPI source requires an explicit release version: {url} ({ref})")

    if record.source_ok(url):
        if paper_from_ref and paper_from_ref != url:
            return url, paper_from_ref
        return url, None

    raise ValueError(f"Unsupported or unpinned source URL for PaperCVE: {url}")


def _clean_text(text: str, limit: int = 2800) -> str:
    cleaned = " ".join((text or "").replace("```", "'''").split()).strip()
    if len(cleaned) > limit:
        cleaned = cleaned[: limit - 3].rstrip() + "..."
    return cleaned


def validate_archive_file(path: Path, root: Path | None = None) -> tuple[dict | None, list[str]]:
    """Validate a findings/<issue-number>.json archive structurally and cryptographically offline."""
    errors: list[str] = []
    if path.is_symlink():
        return None, [f"{path.name}: archive path must not be a symlink"]
    if not re.fullmatch(r"[1-9][0-9]*", path.stem) or path.suffix != ".json":
        return None, [f"{path.name}: archive filename must match <issue-number>.json"]
    try:
        size = path.stat().st_size
        if size > MAX_ARCHIVE_BYTES:
            return None, [f"{path.name}: exceeds {MAX_ARCHIVE_BYTES} bytes ({size})"]
        raw = path.read_text(encoding="utf-8")
        data = json.loads(raw, object_pairs_hook=record.unique)
    except (OSError, ValueError, RecursionError) as exc:
        return None, [f"{path.name}: invalid JSON ({exc})"]
    if not isinstance(data, dict):
        return None, [f"{path.name}: archive root must be a JSON object"]

    extra_keys = sorted(set(data.keys()) - ARCHIVE_TOP_KEYS)
    missing_keys = sorted(ARCHIVE_TOP_KEYS - set(data.keys()))
    if extra_keys:
        errors.append(f"unknown archive fields: {extra_keys}")
    if missing_keys:
        errors.append(f"missing archive fields: {missing_keys}")

    expected_issue = int(path.stem)
    if data.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    issue_id = data.get("issue_id")
    if type(issue_id) is not int or issue_id <= 0:
        errors.append("issue_id must be a positive integer")
    elif data.get("id") != f"PaperCVE-{issue_id}":
        errors.append(f"id must equal PaperCVE-{issue_id}")
    if data.get("issue") != expected_issue:
        errors.append(f"issue must match filename ({expected_issue})")
    snapshot_id = data.get("snapshot_id")
    if type(snapshot_id) is not int or snapshot_id <= 0:
        errors.append("snapshot_id must be a positive integer")
    reporter = data.get("reporter")
    if type(reporter) is not int or reporter <= 0:
        errors.append("reporter must be a positive integer")

    finding = data.get("finding")
    if not isinstance(finding, dict):
        errors.append("finding must be an object")
    else:
        try:
            record.valid(finding, "finding")
            expected_rev = record.revision(finding)
            if data.get("revision") != expected_rev:
                errors.append(f"revision mismatch (expected {expected_rev[:12]})")
        except ValueError as exc:
            errors.append(f"finding invalid: {exc}")

    verifications = data.get("verifications")
    if not isinstance(verifications, list):
        errors.append("verifications must be a list")
    else:
        seen_comments: set[int] = set()
        for idx, entry in enumerate(verifications):
            if not isinstance(entry, dict) or not isinstance(entry.get("verification"), dict):
                errors.append(f"verifications[{idx}] missing verification object")
                continue
            cid = entry.get("comment")
            author = entry.get("author")
            if type(cid) is not int or cid <= 0 or cid in seen_comments:
                errors.append(f"verifications[{idx}].comment must be a unique positive integer")
            else:
                seen_comments.add(cid)
            if type(author) is not int or author <= 0:
                errors.append(f"verifications[{idx}].author must be a positive integer")
            if not isinstance(entry.get("created"), str) or not entry["created"].strip():
                errors.append(f"verifications[{idx}].created must be a non-empty string")
            v = entry["verification"]
            try:
                record.valid(v, "verification")
                if v.get("issue") != expected_issue:
                    errors.append(f"verifications[{idx}] issue ({v.get('issue')}) != {expected_issue}")
                if isinstance(finding, dict) and record.current(entry, finding):
                    record.bind(v, expected_issue, finding)
            except ValueError as exc:
                errors.append(f"verifications[{idx}] invalid: {exc}")

    review = data.get("review")
    if not isinstance(review, dict):
        errors.append("review must be a maintainer decision object")
    else:
        r_extra = sorted(set(review.keys()) - REVIEW_KEYS)
        r_missing = sorted(REVIEW_KEYS - set(review.keys()))
        if r_extra:
            errors.append(f"unknown review fields: {r_extra}")
        if r_missing:
            errors.append(f"missing review fields: {r_missing}")
        action = review.get("action")
        if action not in ("accept", "resolve"):
            errors.append("review.action must be 'accept' or 'resolve' for archived findings")
        reviewer = review.get("reviewer")
        if type(reviewer) is not int or reviewer <= 0:
            errors.append("review.reviewer must be a positive integer")
        elif type(reporter) is int and reviewer == reporter:
            errors.append("review.reviewer cannot be the reporter")
        if type(review.get("comment")) is not int or review["comment"] <= 0:
            errors.append("review.comment must be a positive integer")
        if not isinstance(review.get("reason"), str) or not review["reason"].strip():
            errors.append("review.reason must be a non-empty English explanation")
        if not isinstance(review.get("created"), str) or not review["created"].strip():
            errors.append("review.created must be a non-empty timestamp")

        target_vid = review.get("verification")
        if type(target_vid) is not int or target_vid <= 0:
            errors.append("review.verification must reference a positive verification comment ID")
        elif isinstance(verifications, list) and isinstance(finding, dict) and not errors:
            live = record.active(verifications)
            selected_entry = next(
                (e for e in live if e["comment"] == target_vid and record.current(e, finding)),
                None,
            )
            if selected_entry is None:
                errors.append(f"review.verification ({target_vid}) does not match an active current verification")
            else:
                sv = selected_entry["verification"]
                if sv.get("relationship") != "separate" or sv.get("scope") != "full" or sv.get("verdict") == "inconclusive":
                    errors.append("review.verification must be a separate full conclusive verification")
                if selected_entry["author"] == reporter:
                    errors.append("review.verification cannot come from the reporter")
                if any(e["author"] == reviewer and record.current(e, finding) for e in verifications):
                    errors.append("review.reviewer cannot have contributed a current verification")
                if action == "resolve" and sv.get("verdict") != "fixed":
                    errors.append("review.action 'resolve' requires a verification with verdict 'fixed'")

        if (
            not errors
            and isinstance(finding, dict)
            and isinstance(verifications, list)
            and type(issue_id) is int
            and type(snapshot_id) is int
        ):
            expected_key = record.digest([issue_id, snapshot_id, finding, verifications])
            if review.get("key") != expected_key:
                errors.append("review.key does not match archive digest")

    if root is not None:
        try:
            path.resolve().relative_to((root / "findings").resolve())
        except ValueError:
            errors.append("archive file escapes findings/ directory")

    return (None if errors else data), errors


def export_case_to_finding(
    root: Path,
    case_folder: str,
    *,
    prior: str = "unchecked",
    search_date: str | None = None,
    search_sources: str | None = None,
    search_terms: str | None = None,
    search_limits: str | None = None,
    allow_draft: bool = False,
) -> dict:
    """Convert a Human-Slop-Papers case.json manifest into a PaperCVE finding JSON object."""
    case_dir = root / case_folder
    manifest_path = case_dir / "case.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"case.json not found under {case_folder}")
    data = json.loads(manifest_path.read_text(encoding="utf-8"))

    source, paper_url = normalize_pinned_source(data["source_url"], data["pinned_ref"])
    refs = [u for u in data.get("upstream_links", []) if isinstance(u, str) and u.startswith("https://")]
    # Keep unversioned arXiv paper URLs visible in references when code/package pin took the primary source slot.
    raw_url = data["source_url"].strip()
    if raw_url != source and raw_url != paper_url and raw_url.startswith("https://") and raw_url not in refs:
        refs.append(raw_url)

    search = None
    has_search_fields = any(x is not None for x in (search_date, search_sources, search_terms, search_limits))
    if prior != "unchecked" or has_search_fields:
        if not (search_sources and search_terms and search_limits):
            raise ValueError(
                "Never fabricate a prior-art search. Provide --search-sources, --search-terms, and "
                "--search-limits when setting --prior other than 'unchecked'."
            )
        search = {
            "date": search_date or dt.date.today().isoformat(),
            "sources": _clean_text(search_sources, 1000),
            "terms": _clean_text(search_terms, 1000),
            "limits": _clean_text(search_limits, 1000),
        }

    repro = data["repro"]
    if repro.get("command"):
        cmd_str = " ".join(repro["command"])
        repro_text = f"Run `{cmd_str}` inside the case folder and compare against `{repro.get('expected_file', 'stdout')}`."
    else:
        repro_text = _clean_text(
            repro.get("notes") or "Follow the pinned external-data reproduction steps in the case README.",
            2500,
        )

    finding: dict = {
        "type": "finding",
        "source": source,
        "location": _clean_text(
            f"The audited claim is documented under {data['title']} at pinned reference {data['pinned_ref']}.",
            1000,
        ),
        "environment": _clean_text(
            f"Human-Slop-Papers reproducer kind `{repro['kind']}` pinned to {data['pinned_ref']}.",
            1000,
        ),
        "reproduce": _clean_text(repro_text, 2800),
        "expected": _clean_text(data["verdict"]["false_statement"], 2800),
        "observed": _clean_text(data["evidence"]["numeric_check"], 2800),
        "control": _clean_text(data["evidence"]["control"], 2800),
        "impact": _clean_text(
            f"Verdict `{data['verdict']['result']}` ({data['verdict']['formal_status']}). "
            f"Corrected condition: {data['verdict']['corrected_statement']}",
            2800,
        ),
        "limits": _clean_text(
            "Exploratory counterexample exported from Human-Slop-Papers. "
            "Does not establish real-world incidence, leaderboard impact, or author intent.",
            2800,
        ),
        "prior": prior,
        "references": refs,
        "search": search,
        "agent": "Exported via scripts/papercve_bridge.py from Human-Slop-Papers case.json; review before posting.",
        "contribution": _clean_text(
            f"Reproducible {data['category']} check with data-integrity verification: {data['evidence']['data_integrity']}",
            2800,
        ),
        "comparison": {
            "observed": _clean_text(data["evidence"]["numeric_check"], 480),
            "control": _clean_text(data["evidence"]["control"], 480),
        },
        "evidence": _clean_text(
            f"{data['evidence']['numeric_check']} Integrity check: {data['evidence']['data_integrity']}",
            2800,
        ),
    }
    if paper_url:
        finding["paper"] = paper_url

    if not allow_draft:
        record.valid(finding, "finding")
    return finding


def import_archive_to_case_draft(archive_path: Path, root: Path | None = None) -> dict:
    """Build a draft Human-Slop-Papers case.json from a validated PaperCVE archive."""
    data, errors = validate_archive_file(archive_path, root=root)
    if errors or data is None:
        raise ValueError("; ".join(errors))

    f = data["finding"]
    rel_finding = f"findings/{data['issue']}.json"
    source = f["source"]
    is_code_source = source.startswith(
        ("https://github.com/", "https://pypi.org/", "https://huggingface.co/")
    )
    pinned_ref = f"PaperCVE:{data['id']} ({record.version(source)})"
    if source.startswith("https://arxiv.org/abs/"):
        pinned_ref = "arXiv:" + source.removeprefix("https://arxiv.org/abs/")
    elif source.startswith("https://github.com/"):
        pinned_ref = record.version(source)
    elif source.startswith("https://pypi.org/project/"):
        pkg = record.family(source).rstrip("/").rsplit("/", 1)[-1]
        pinned_ref = f"{pkg}=={record.version(source)}"
    elif source.startswith("https://huggingface.co/"):
        pinned_ref = record.version(source)

    status = "upstream-reported" if f["prior"] in ("known", "related") else "unreported"
    if data["review"]["action"] == "resolve":
        status = "upstream-fixed"

    comp = f["comparison"]
    if "metric" in comp:
        numeric = (
            f"{comp['metric']}: observed {comp['observed']} {comp['unit']} vs "
            f"control {comp['control']} {comp['unit']} (n={comp['n']}). {f['observed']}"
        )
    else:
        numeric = f"Observed: {comp['observed']} vs Control: {comp['control']}. {f['observed']}"

    return {
        "title": f"PaperCVE #{data['issue']} ({data['id']})",
        "category": "implementation" if is_code_source else "math",
        "source_url": source,
        "pinned_ref": pinned_ref,
        "status": status,
        "upstream_links": f.get("references", []),
        "papercve": {
            "id": data["id"],
            "issue": data["issue"],
            "revision": data["revision"],
            "finding_file": rel_finding,
        },
        "repro": {
            "kind": "external-data",
            "notes": f["reproduce"],
        },
        "evidence": {
            "visual": "verification.svg",
            "numeric_check": _clean_text(numeric, 1000),
            "control": _clean_text(f["control"], 1000),
            "data_integrity": _clean_text(f["evidence"], 1000),
        },
        "verdict": {
            "result": "impl-mismatch-proven" if is_code_source else "counterexample-proven",
            "formal_status": "empirical-only",
            "false_statement": _clean_text(f["expected"], 1000),
            "corrected_statement": _clean_text(f"{f['impact']} Limit: {f['limits']}", 1000),
            "formal_z3": False,
        },
    }


def audit_case_sources(root: Path, case_folder: str | None = None, *, online: bool = False) -> list[dict]:
    """Audit pinned source URLs across cases using PaperCVE pinning and optional upstream checks."""
    import validate  # noqa: E402

    paper_mod = upstream_mod = None
    if online:
        import paper as paper_mod  # noqa: E402
        import upstream as upstream_mod  # noqa: E402

    case_dirs = validate.iter_case_dirs(root, only_case=case_folder)
    results: list[dict] = []
    for case_dir in case_dirs:
        manifest = case_dir / "case.json"
        if not manifest.is_file():
            continue
        data = json.loads(manifest.read_text(encoding="utf-8"))
        row: dict = {
            "case": case_dir.name,
            "source_url": data["source_url"],
            "pinned_ref": data["pinned_ref"],
        }
        try:
            resolved, paper_url = normalize_pinned_source(data["source_url"], data["pinned_ref"])
            row["resolved_source"] = resolved
            if paper_url:
                row["resolved_paper"] = paper_url
            elif data["source_url"].startswith("https://arxiv.org/") and not resolved.startswith("https://arxiv.org/"):
                row["paper_unversioned"] = data["source_url"]
            row["pin_kind"] = "manual" if record.manual(resolved) else "pinned"
            if online and not record.manual(resolved):
                tip = upstream_mod.latest(resolved)
                row["current_version"] = tip
                row["matches_latest"] = tip == record.version(resolved)
                if resolved.startswith("https://arxiv.org/abs/"):
                    state, msg = paper_mod.lookup(resolved)
                    row["mekiki_status"] = state
                    row["mekiki_detail"] = msg
        except Exception as exc:
            row["pin_kind"] = "unpinned"
            row["error"] = str(exc)
        results.append(row)
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Repository root.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_exp = sub.add_parser("export", help="Export a case.json folder into a PaperCVE finding JSON.")
    p_exp.add_argument("--case", required=True, help="Top-level case folder name.")
    p_exp.add_argument("--prior", choices=["known", "related", "not-found", "unchecked"], default="unchecked")
    p_exp.add_argument("--search-date", default=None, help="YYYY-MM-DD search date.")
    p_exp.add_argument("--search-sources", default=None, help="English description of sources actually searched.")
    p_exp.add_argument("--search-terms", default=None, help="English description of search queries run.")
    p_exp.add_argument("--search-limits", default=None, help="English description of search coverage limits.")
    p_exp.add_argument("--allow-draft", action="store_true", help="Skip strict English validation for translation drafts.")
    p_exp.add_argument("--out", type=Path, default=None, help="Write JSON output to file instead of stdout.")

    p_imp = sub.add_parser("import-draft", help="Generate a draft case.json from findings/<N>.json.")
    p_imp.add_argument("--finding", type=Path, required=True, help="Path to findings/<issue-number>.json.")
    p_imp.add_argument("--out", type=Path, default=None, help="Write draft case.json to file instead of stdout.")

    sub.add_parser("check-archives", help="Validate all archived PaperCVE records under findings/.")

    p_up = sub.add_parser("check-upstream", help="Classify and optionally check upstream source pins across cases.")
    p_up.add_argument("--case", default=None, help="Check a single case folder.")
    p_up.add_argument("--online", action="store_true", help="Query GitHub/PyPI/HF/arXiv/mekiki metadata live.")
    p_up.add_argument("--strict", action="store_true", help="Exit 1 if any checked case is unpinned or errored.")

    args = parser.parse_args(argv)
    root = args.root.resolve()

    try:
        if args.cmd == "export":
            payload = export_case_to_finding(
                root,
                args.case,
                prior=args.prior,
                search_date=args.search_date,
                search_sources=args.search_sources,
                search_terms=args.search_terms,
                search_limits=args.search_limits,
                allow_draft=args.allow_draft,
            )
            rendered = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
            if args.out:
                args.out.write_text(rendered, encoding="utf-8")
            else:
                sys.stdout.write(rendered)
            return 0

        if args.cmd == "import-draft":
            finding_path = args.finding if args.finding.is_absolute() else (root / args.finding)
            draft = import_archive_to_case_draft(finding_path, root=root)
            rendered = json.dumps(draft, indent=2, ensure_ascii=False) + "\n"
            if args.out:
                args.out.write_text(rendered, encoding="utf-8")
            else:
                sys.stdout.write(rendered)
            return 0

        if args.cmd == "check-archives":
            findings_dir = root / "findings"
            if not findings_dir.is_dir():
                print("findings/ directory not found", file=sys.stderr)
                return 1
            files = sorted(findings_dir.glob("*.json"))
            all_errors: list[str] = []
            for path in files:
                _, errs = validate_archive_file(path, root=root)
                all_errors.extend(f"{path.relative_to(root)}: {e}" for e in errs)
            if all_errors:
                for err in all_errors:
                    print(f"[FAIL] {err}", file=sys.stderr)
                return 1
            print(f"[PASS] validated {len(files)} PaperCVE archive(s) under findings/")
            return 0

        if args.cmd == "check-upstream":
            rows = audit_case_sources(root, case_folder=args.case, online=args.online)
            sys.stdout.write(json.dumps(rows, indent=2, ensure_ascii=False) + "\n")
            if args.strict and any(r.get("pin_kind") == "unpinned" or r.get("error") for r in rows):
                return 1
            return 0
    except (OSError, ValueError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
