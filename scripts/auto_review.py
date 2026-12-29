#!/usr/bin/env python3
"""Automated pull request and Issue Form reviewer."""

from __future__ import annotations

import argparse
import ast
import difflib
import json
import re
import shlex
import subprocess
import sys
import unicodedata
from dataclasses import asdict, dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import validate  # noqa: E402

REVIEW_MARKER = "<!-- human-slop-papers-auto-review -->"
OWN_REPO = "king-of-jimoto/human-slop-papers"
# GitHub rejects comment bodies over 65536 characters.
MAX_COMMENT = 60_000

PLACEHOLDERS = (
    "Replace with",
    "template placeholder",
    "arXiv:0000.00000",
    "One-sentence summary of the verified counterexample",
    "assert 1 + 1 == 2",
)
TODO_RE = re.compile(r"\b(?:TODO|TBD)\b")
UNPINNED_URL_RE = re.compile(
    r"https://github\.com/([\w.-]+)/([\w.-]+)/(?:blob|tree)/(?:main|master)(?![\w-]|\.\w)"
)
VAGUE_REFS = frozenset({"main", "master", "latest", "head", "template-v1"})
HTML_COMMENT_RE = re.compile(r"<!--.*?(?:-->|\Z)", re.DOTALL)
CHECKED_ITEM_RE = re.compile(r"^\s*[-*+]\s+\[[xX]\]", re.MULTILINE)
VERDICT_TOKEN_RE = re.compile(
    r"(?<![\w-])(?:" + "|".join(sorted(validate.VALID_VERDICT_RESULTS)) + r")(?![\w-])"
)
SCANNED_EXTENSIONS = validate.TEXT_EXTENSIONS | {".svg", ".lean", ".v"}

H_VERDICT = "Verdict (is the claim true or false?)"
H_CATEGORY = "Category"
H_REFERENCE = "Pinned reference"
H_CLAIM = "False statement vs corrected statement"
H_FORMAL = "Formal verification (Lean 4 / Rocq / Z3)"
H_REPRODUCER = "Minimal reproducer"
H_CONTROL = "Matched control condition"
H_OUTPUT = "Numeric verification output (observed vs control)"
H_VISUAL = "Visual evidence (SVG/PNG plot or screenshot)"
H_INTEGRITY = "Data integrity & anomaly check"
H_ENTRY = "Affected folder or entry"
H_UPDATE_TYPE = "Type of update"
H_PROPOSED = "Proposed verdict after update"
H_DETAILS = "Numeric details and evidence"
H_DISPUTE_VISUAL = "Visual or data-integrity evidence"
H_DISPUTE_ENV = "Environment, commit, and version"
H_CASE = "Target case folder (対象ケース名)"
H_OUTCOME = "Replication outcome (追試結果)"
H_REP_ENV = "Environment (OS / Python / Package versions / Hardware)"
H_COMMAND = "Command executed (実行コマンド)"
H_OBSERVED = "Observed output (実測出力・主要数値)"

# Only form labels split sections, so user-written subheadings stay inside their field.
FORM_HEADINGS = {
    name.casefold(): name
    for name in (
        H_VERDICT, H_CATEGORY, H_REFERENCE, H_CLAIM, H_FORMAL, H_REPRODUCER, H_CONTROL,
        H_OUTPUT, H_VISUAL, H_INTEGRITY, H_ENTRY, H_UPDATE_TYPE, H_PROPOSED, H_DETAILS,
        H_DISPUTE_VISUAL, H_DISPUTE_ENV, H_CASE, H_OUTCOME, H_REP_ENV, H_COMMAND, H_OBSERVED,
        "Target paper, library, or benchmark", "Environment", "Prior art and upstream links",
        "Scope and verification", "Notes / screenshots / upstream links (補足・スクショ・関連リンク)",
        "Confirmation",
    )
}

FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
VISUAL_RE = re.compile(
    r"!\[[^\]]*\]\([^)\s]|<img\b|<svg\b|https?://[^\s)\"'>]+\.(?:png|svg|jpe?g|webp)\b"
    r"|github\.com/user-attachments/assets/",
    re.IGNORECASE,
)
PINNED_ID_RE = re.compile(
    r"\d{4}\.\d{4,5}|(?<![0-9a-fA-F])[0-9a-fA-F]{40}(?![0-9a-fA-F])|==\d|v?\d+\.\d+"
)


@dataclass
class Finding:
    severity: str  # "block", "warn", "pass"
    scope: str
    check: str
    message: str
    fix: str = ""


def redact(text: str) -> str:
    """Masks local filesystem paths so reviews never republish them."""
    return validate.LEAKED_PATH_RE.sub("<redacted-path>/", text)


class Findings(list):
    def add(self, severity: str, scope: str, check: str, message: str, fix: str = "") -> None:
        self.append(Finding(severity, redact(scope), check, redact(message), redact(fix)))

    def count(self, severity: str) -> int:  # type: ignore[override]
        return sum(1 for f in self if f.severity == severity)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def md_safe(text: str, limit: int = 700) -> str:
    """Neutralizes mentions, HTML, and links in untrusted text."""
    flat = " ".join(text.split())
    if len(flat) > limit:
        flat = flat[:limit] + "..."
    return flat.replace("<", "&lt;").replace("@", "@\u200b").replace("](", "]\u200b(")


def render_markdown(title: str, verdict: str, findings: Findings, extra: str = "") -> str:
    lines = [
        REVIEW_MARKER,
        f"## {title}",
        "",
        f"**Verdict:** `{verdict}` — blocking: {findings.count('block')}, "
        f"warnings: {findings.count('warn')}, passed: {findings.count('pass')}",
    ]
    for severity, heading in (("block", "Blocking"), ("warn", "Warnings"), ("pass", "Passed")):
        selected = [f for f in findings if f.severity == severity]
        if not selected:
            continue
        lines += ["", f"### {heading}", ""]
        for f in selected:
            entry = f"- **{f.check}** ({md_safe(f.scope, 200)}): {md_safe(f.message)}"
            if f.fix:
                entry += f" — Fix: {md_safe(f.fix, 400)}"
            lines.append(entry)
    text = "\n".join(lines)
    tail = f"\n\n{extra}" if extra else ""
    if len(text) + len(tail) > MAX_COMMENT:
        note = "\n\n_Truncated; see the JSON report for all findings._"
        text = text[:MAX_COMMENT - len(tail) - len(note)].rsplit("\n", 1)[0] + note
    return text + tail + "\n"


def build_result(mode: str, verdict: str, findings: Findings, markdown: str, **extra: object) -> dict:
    return {
        "mode": mode,
        **extra,
        "verdict": verdict,
        "blocking_count": findings.count("block"),
        "warning_count": findings.count("warn"),
        "pass_count": findings.count("pass"),
        "findings": [asdict(f) for f in findings],
        "markdown": markdown,
    }


# --- pull request review ---------------------------------------------------


def unquote_git_path(line: str) -> str:
    """Decodes git's C-style quoting of non-ASCII paths."""
    if len(line) < 2 or not (line.startswith('"') and line.endswith('"')):
        return line
    try:
        raw = line[1:-1].encode("utf-8").decode("unicode_escape")
        return raw.encode("latin-1").decode("utf-8")
    except UnicodeError:
        return line


def git_paths(root: Path, *args: str) -> list[str]:
    proc = subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.decode("utf-8", "replace").strip() or "git failed")
    return [p for p in proc.stdout.decode("utf-8", "replace").split("\0") if p]


def changed_files(root: Path, base: str | None, head: str, listing: Path | None) -> list[str]:
    """Returns repo-relative changed paths; without `base`, diffs the worktree."""
    if listing is not None:
        paths = [unquote_git_path(line.strip()) for line in read_text(listing).splitlines()]
    else:
        if head.startswith("-") or (base or "").startswith("-"):
            raise RuntimeError("git refs must not start with '-'")
        diff = ["diff", "--name-only", "--no-renames", "--relative", "-z"]
        if base:
            paths = git_paths(root, *diff, f"{base}...{head}", "--")
        else:
            paths = git_paths(root, *diff, head, "--")
            if head == "HEAD":
                paths += git_paths(root, "ls-files", "--others", "--exclude-standard", "-z")
    clean: set[str] = set()
    for raw in paths:
        path = Path(raw)
        if raw and not path.is_absolute() and ".." not in path.parts:
            clean.add(path.as_posix())
    return sorted(clean)


def strip_formal_comments(text: str, opener: str, closer: str, line_comment: str = "") -> str:
    """Drops nested block comments, line comments, and string literals."""
    nested = re.compile(f"{re.escape(opener)}|{re.escape(closer)}")
    tokens = [re.escape(opener), r"""'"'""", r'"(?:\\.|[^"\\])*"']
    if line_comment:
        tokens.append(re.escape(line_comment) + r"[^\n]*")
    code = re.compile("|".join(tokens))
    out: list[str] = []
    pos = depth = 0
    while True:
        match = (nested if depth else code).search(text, pos)
        if not match:
            break
        if depth:
            depth += 1 if match.group() == opener else -1
        else:
            out.append(text[pos:match.start()])
            depth = 1 if match.group() == opener else 0
        pos = match.end()
    if not depth:
        out.append(text[pos:])
    return " ".join(out)


def check_formal(root: Path, paths: list[str], findings: Findings) -> None:
    for rel in paths:
        path = root / rel
        if not path.is_file():
            continue
        if rel.startswith("formal/lean/"):
            code = strip_formal_comments(read_text(path), "/-", "-/", "--")
            pattern = r"\bsorry\b|\baxiom\s|\bnative_decide\b"
        else:
            code = strip_formal_comments(read_text(path), "(*", "*)")
            pattern = r"\b(?:Admitted|Axioms?|Parameters?|Conjecture)\b"
        hits = sorted({m.group().strip() for m in re.finditer(pattern, code)})
        if hits:
            findings.add(
                "block", rel, "formal-static",
                f"forbidden construct(s): {', '.join(hits)}",
                "Complete every proof without unproven assumptions.",
            )
        else:
            findings.add("pass", rel, "formal-static", "no unproven constructs found")


def check_placeholders(rel: str, text: str, findings: Findings) -> bool:
    hits = [token for token in PLACEHOLDERS if token in text]
    hits += sorted(set(TODO_RE.findall(text)))
    if hits:
        findings.add(
            "block", rel, "placeholder",
            f"template placeholder(s) remain: {', '.join(repr(h) for h in hits)}",
            "Replace scaffold text with real content and measured values.",
        )
    return bool(hits)


def check_unpinned_urls(rel: str, text: str, findings: Findings) -> None:
    urls = sorted({
        m.group(0) for m in UNPINNED_URL_RE.finditer(text)
        if f"{m.group(1)}/{m.group(2)}".lower() != OWN_REPO
    })
    if urls:
        findings.add(
            "block", rel, "unpinned-url",
            f"branch link(s) drift over time: {', '.join(urls[:5])}",
            "Use a permalink with a 40-character commit SHA.",
        )


def repro_script(repro: object) -> str:
    """Returns the in-case script run by `repro.command`, else reproduce.py."""
    command = repro.get("command") if isinstance(repro, dict) else None
    for arg in reversed(command if isinstance(command, list) else []):
        path = Path(str(arg))
        if path.suffix == ".py" and not path.is_absolute() and ".." not in path.parts:
            return path.as_posix()
    return "reproduce.py"


def check_rigor(case_dir: Path, repro: dict, findings: Findings) -> None:
    name = repro_script(repro)
    script = case_dir / name
    scope = f"{case_dir.name}/{name}"
    if not script.is_file():
        findings.add("warn", scope, "reproducer-rigor", "reproducer script not found")
        return
    try:
        tree = ast.parse(read_text(script))
    except (SyntaxError, ValueError) as exc:
        findings.add("block", scope, "reproducer-rigor", f"cannot parse: {exc}")
        return
    if any(isinstance(node, (ast.Assert, ast.Raise)) for node in ast.walk(tree)):
        findings.add("pass", scope, "reproducer-rigor", "contains assert/raise checks")
    else:
        # An expected-output diff can still fail a script without assertions.
        findings.add(
            "warn" if repro.get("expected_file") else "block", scope, "reproducer-rigor",
            "no `assert` or `raise` statement in the script",
            "Assert both the counterexample and the matched control.",
        )


def check_case(root: Path, case_dir: Path, findings: Findings) -> None:
    name = case_dir.name
    before = findings.count("block")
    fix = f"python3 scripts/validate.py --case {shlex.quote(name)}"

    manifest = case_dir / "case.json"
    try:
        script = repro_script(json.loads(read_text(manifest)).get("repro"))
    except (OSError, ValueError, AttributeError):
        script = "reproduce.py"
    for filename in dict.fromkeys(("case.json", "README.md", "reproduce.py", script, "verification.svg")):
        path = case_dir / filename
        if not path.is_file():
            continue
        text = read_text(path)
        rel = f"{name}/{filename}"
        check_placeholders(rel, text, findings)
        if filename in {"case.json", "README.md"}:
            check_unpinned_urls(rel, text, findings)

    for svg in sorted(case_dir.rglob("*.svg")):
        if validate.UNSAFE_SVG_RE.search(read_text(svg)):
            findings.add(
                "block", svg.relative_to(root).as_posix(), "unsafe-svg",
                "script, event handler, or external href in SVG",
                "Ship a static, self-contained SVG.",
            )

    if not manifest.is_file():
        findings.add("block", name, "manifest", "missing case.json", "Scaffold with scripts/new_case.py.")
        return
    try:
        data, errors = validate.validate_case_manifest(manifest, root=root)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        data, errors = None, [f"unreadable manifest: {exc}"]
    if errors:
        findings.add("block", name, "manifest", "; ".join(errors), fix)

    if data is not None:
        pinned = data.get("pinned_ref")
        if isinstance(pinned, str) and pinned.strip().lower() in VAGUE_REFS:
            findings.add(
                "block", f"{name}/case.json", "pinned-ref",
                f"pinned_ref {pinned!r} does not identify a fixed revision",
                "Use a commit SHA, exact package version, or versioned arXiv ID.",
            )
        repro = data.get("repro")
        if isinstance(repro, dict) and repro.get("kind") == "stdlib":
            check_rigor(case_dir, repro, findings)

    try:
        report = validate.run_validation(root, only_case=name)
    except Exception as exc:  # contributor files must not crash the review
        findings.add("block", name, "case-validation", f"validator crashed: {exc}", fix)
        return
    for check in report.checks:
        if check.status == "fail":
            if errors and check.name == f"case:{name}":
                continue
            findings.add("block", name, "case-validation", f"{check.name}: {check.details}", fix)
        elif check.status == "warn":
            findings.add("warn", name, "case-validation", f"{check.name}: {check.details}", fix)

    if findings.count("block") == before:
        findings.add("pass", name, "case", "manifest, runner, and hygiene checks passed")


def check_pr_body(body: str, cases_touched: bool, findings: Findings) -> None:
    if not cases_touched:
        return
    visible = HTML_COMMENT_RE.sub("", body)
    if VERDICT_TOKEN_RE.search(visible):
        findings.add("pass", "PR body", "pr-verdict", "verdict token declared")
    else:
        findings.add(
            "block", "PR body", "pr-verdict", "no verdict stated for the case change",
            f"Set `Result:` to one of {', '.join(sorted(validate.VALID_VERDICT_RESULTS))}.",
        )
    checked = len(CHECKED_ITEM_RE.findall(visible))
    if checked < 5:
        findings.add(
            "warn", "PR body", "pr-checklist", f"only {checked} checklist item(s) checked (expected 5+)",
            "Complete the PR template checklist.",
        )
    else:
        findings.add("pass", "PR body", "pr-checklist", f"{checked} checklist items checked")


def repo_fix(check_name: str) -> str:
    fixes = {
        "catalog-sync": "python3 scripts/validate.py --write-catalog",
        "readme-sync": "python3 scripts/update_readme.py",
        "claims-audit": "python3 scripts/audit_claims.py --write-checksums (after confirming the data change)",
        "visuals-sync": "python3 scripts/generate_visuals.py",
    }
    if check_name in fixes:
        return fixes[check_name]
    if check_name.startswith("index-coverage"):
        return "Link the case in README.md and README.en.md, then run python3 scripts/update_readme.py"
    if check_name.startswith("case:"):
        return f"python3 scripts/validate.py --case {shlex.quote(check_name[5:])}"
    return "python3 scripts/validate.py --check-catalog --check-visuals --audit-claims --check-readme"


def check_repository(root: Path, findings: Findings) -> None:
    try:
        report = validate.run_validation(
            root, check_catalog=True, check_visuals=True, audit_claims=True, check_readme=True
        )
    except Exception as exc:  # contributor files must not crash the review
        findings.add("block", "repository", "repo-validation", f"validator crashed: {exc}", repo_fix(""))
        return
    reported = {f.scope for f in findings if f.severity == "block" and f.check in {"manifest", "case-validation"}}
    failed = False
    for check in report.checks:
        if check.status != "fail":
            continue
        failed = True
        if check.name.startswith("case:") and check.name[5:] in reported:
            continue
        findings.add("block", "repository", check.name, check.details, repo_fix(check.name))
    if not failed:
        findings.add("pass", "repository", "repo-validation", "repository-wide validation passed")


def review_pr(
    root: Path,
    base: str | None = None,
    head: str = "HEAD",
    changed_list: Path | None = None,
    body: str | None = None,
    title: str = "",
) -> dict:
    """Reviews the checked-out tree, which must correspond to `head`."""
    findings = Findings()
    try:
        files = changed_files(root, base, head, changed_list)
    except (OSError, RuntimeError) as exc:
        files = []
        findings.add("block", "repository", "changed-files", f"cannot list changes: {exc}", "Fetch full history.")

    touched: set[str] = set()
    formal: list[str] = []
    replications: list[str] = []
    for rel in files:
        parts = Path(rel).parts
        if len(parts) > 1 and parts[0] not in validate.SYSTEM_DIRS and not parts[0].startswith("."):
            touched.add(parts[0])
        if len(parts) == 3 and parts[0] == "formal":
            if (parts[1], Path(rel).suffix) in {("lean", ".lean"), ("rocq", ".v")}:
                formal.append(rel)
        if len(parts) == 2 and parts[0] == "replications" and rel.endswith(".json"):
            replications.append(rel)

    existing = {p.name: p for p in validate.iter_case_dirs(root)}
    cases = [existing[name] for name in sorted(touched) if name in existing]
    for name in sorted(touched - set(existing)):
        findings.add("warn", name, "case-removed", "case folder was removed; confirm this is intended")
    findings.add(
        "pass", "repository", "changes",
        f"{len(files)} changed file(s): {len(cases)} case(s), {len(formal)} formal, "
        f"{len(replications)} replication",
    )

    for case_dir in cases:
        check_case(root, case_dir, findings)

    leaks: list[str] = []
    for rel in files:
        path = root / rel
        if Path(rel).parts[0] in {"scripts", "tests"} or path.suffix.lower() not in SCANNED_EXTENSIONS:
            continue
        if path.is_file() and validate.LEAKED_PATH_RE.search(read_text(path)):
            leaks.append(rel)
    if body is not None and validate.LEAKED_PATH_RE.search(body):
        leaks.append("PR body")
    if validate.LEAKED_PATH_RE.search(title):
        leaks.append("PR title")
    for rel in leaks:
        findings.add("block", rel, "privacy-leak", "local filesystem path detected", "Remove user and machine paths.")
    if not leaks:
        findings.add("pass", "repository", "privacy-leak", "no local paths detected")

    check_formal(root, formal, findings)
    if body is not None:
        check_pr_body(body, bool(cases), findings)
    check_repository(root, findings)

    verdict = "CHANGES_REQUESTED" if findings.count("block") else "APPROVE_CANDIDATE"
    heading = "Automated PR review"
    if title:
        heading += f": {md_safe(redact(title), 150)}"
    return build_result(
        "pr", verdict, findings, render_markdown(heading, verdict, findings),
        touched_cases=[c.name for c in cases],
    )


# --- issue review ----------------------------------------------------------


def parse_issue_form(body: str) -> dict[str, str]:
    """Splits an Issue Form body into its labelled fields, ignoring fenced headings."""
    lines = body.replace("\r\n", "\n").split("\n")
    sections: dict[str, list[str]] = {}
    current: list[str] | None = None
    index = 0
    while index < len(lines):
        line = lines[index]
        fence = FENCE_RE.match(line)
        if fence:
            mark = fence.group(1)
            closing = re.compile(rf"^\s{{0,3}}{mark[0]}{{{len(mark)},}}\s*$")
            end = next((i for i in range(index + 1, len(lines)) if closing.match(lines[i])), None)
            if end is not None:
                if current is not None:
                    current.extend(lines[index:end + 1])
                index = end + 1
                continue
        heading = re.match(r"^###\s+(.+?)\s*$", line)
        name = FORM_HEADINGS.get(heading.group(1).casefold()) if heading else None
        if name and name not in sections:
            current = sections[name] = []
        elif current is not None:
            current.append(line)
        index += 1

    values: dict[str, str] = {}
    for name, chunk in sections.items():
        value = HTML_COMMENT_RE.sub("", "\n".join(chunk)).strip()
        fenced = re.match(r"^(`{3,}|~{3,})[^\n]*\n(.*?)\n?\1$", value, re.DOTALL)
        if fenced:
            value = fenced.group(2).strip()
        if value and value != "_No response_":
            values[name] = value
    return values


def detect_issue_type(title: str, labels: list[str], fields: dict[str, str], body: str = "") -> str:
    lowered = title.strip().lower()
    if lowered.startswith("[audit]") or any(label.lower().startswith("audit:") for label in labels):
        return "papercve"
    raw_body = body.strip().replace("\r\n", "\n").removeprefix("### Report\n").strip()
    if raw_body.startswith("```json\n") and raw_body.endswith("\n```") and len(raw_body.encode("utf-8")) <= 12500:
        try:
            parsed = json.loads(raw_body[8:-4])
            if isinstance(parsed, dict) and parsed.get("type") == "finding":
                return "papercve"
        except (ValueError, RecursionError):
            pass
    for prefix, kind in (("[finding]", "finding"), ("[update]", "dispute"), ("[replication]", "replication")):
        if lowered.startswith(prefix):
            return kind
    for heading, kind in ((H_VERDICT, "finding"), (H_ENTRY, "dispute"), (H_CASE, "replication")):
        if heading in fields:
            return kind
    known = {label.lower() for label in labels}
    for label, kind in (("dispute / correction", "dispute"), ("replication", "replication")):
        if label in known:
            return kind
    return "generic"


def is_placeholder(value: str) -> bool:
    return value.strip().strip("`*_. -").lower() in {"", "n/a", "na", "none", "tbd", "todo"}


def require(
    fields: dict[str, str], heading: str, check: str, findings: Findings, min_len: int = 1
) -> str | None:
    """Returns the field when present, long enough, and not a placeholder."""
    value = fields.get(heading)
    if value is None:
        problem = "missing"
    elif is_placeholder(value):
        problem = "only a placeholder"
    elif len(value) < min_len:
        problem = f"shorter than {min_len} characters"
    else:
        return value
    findings.add("block", heading, check, f"field is {problem}", f"Fill in '{heading}' with concrete details.")
    return None


def first_token(value: str | None) -> str:
    words = (value or "").split()
    return words[0].strip("`*.,:").lower() if words else ""


def review_finding(fields: dict[str, str], findings: Findings) -> tuple[str, str]:
    """Checks a finding report and returns its (verdict, category) tokens."""
    verdict = first_token(fields.get(H_VERDICT))
    if verdict == "hypothesis-only":
        findings.add("warn", H_VERDICT, "verdict", "hypothesis only; a numeric or formal proof is still needed")
    elif verdict in validate.VALID_VERDICT_RESULTS:
        findings.add("pass", H_VERDICT, "verdict", verdict)
    else:
        findings.add("block", H_VERDICT, "verdict", "no valid verdict selected", "Choose a verdict from the form.")

    category = first_token(fields.get(H_CATEGORY))
    if category not in validate.VALID_CATEGORIES:
        findings.add("warn", H_CATEGORY, "category", "category missing or unknown")
        category = ""

    reference = require(fields, H_REFERENCE, "pinned-reference", findings)
    if reference:
        problems = []
        if "https://" not in reference:
            problems.append("no https:// URL")
        if UNPINNED_URL_RE.search(reference):
            problems.append("unpinned main/master link")
        if not PINNED_ID_RE.search(reference):
            problems.append("no arXiv ID, 40-character SHA, or exact version")
        if problems:
            findings.add(
                "block", H_REFERENCE, "pinned-reference", "; ".join(problems),
                "Cite a commit permalink, versioned arXiv URL, or exact package version.",
            )
        else:
            findings.add("pass", H_REFERENCE, "pinned-reference", "reference is pinned")

    for heading, check, min_len in (
        (H_CLAIM, "claim", 30),
        (H_REPRODUCER, "reproducer", 25),
        (H_CONTROL, "control", 20),
        (H_INTEGRITY, "data-integrity", 20),
    ):
        if require(fields, heading, check, findings, min_len):
            findings.add("pass", heading, check, "provided")

    output = fields.get(H_OUTPUT)
    if output and re.search(r"\d", output):
        findings.add("pass", H_OUTPUT, "numeric-output", "numeric evidence provided")
    else:
        findings.add(
            "block", H_OUTPUT, "numeric-output", "no measured numbers; prose alone is not evidence",
            "Paste observed and control values from a real run.",
        )

    if VISUAL_RE.search(fields.get(H_VISUAL, "")):
        findings.add("pass", H_VISUAL, "visual-evidence", "image attached")
    else:
        findings.add(
            "block", H_VISUAL, "visual-evidence", "no image or SVG attached",
            "Attach a plot or screenshot generated from real outputs.",
        )

    formal = fields.get(H_FORMAL)
    if formal is None:
        findings.add("block", H_FORMAL, "formal", "field is missing", "Paste a proof or explain why n/a.")
    elif formal.lower().startswith("n/a") and len(formal[3:].strip(" \n.,:;-()—")) < 20:
        findings.add(
            "block", H_FORMAL, "formal", "n/a without an explanation",
            "Explain in 20+ characters why formalization is out of scope.",
        )
    else:
        findings.add("pass", H_FORMAL, "formal", "provided or scoped out with a reason")
    return verdict, category


def load_case_index(root: Path) -> list[tuple[str, str]]:
    """Returns (folder, title) pairs from catalog.json, else from case folders."""
    try:
        catalog = json.loads((root / "catalog.json").read_text(encoding="utf-8"))
        return [(str(e["folder"]), str(e["title"])) for e in catalog["cases"]]
    except (OSError, ValueError, KeyError, TypeError):
        return [(p.name, p.name) for p in validate.iter_case_dirs(root)]


def normalize_name(value: str) -> str:
    return unicodedata.normalize("NFC", value).strip().strip("`*\"'/ ").casefold()


def match_case(value: str, index: list[tuple[str, str]]) -> str | None:
    wanted = normalize_name(value)
    for pick in (0, 1):
        for entry in index:
            if normalize_name(entry[pick]) == wanted:
                return entry[0]
    return None


def review_dispute(root: Path, fields: dict[str, str], findings: Findings) -> None:
    entry = require(fields, H_ENTRY, "entry", findings)
    if entry:
        folder = match_case(entry, load_case_index(root))
        if folder:
            findings.add("pass", H_ENTRY, "entry", f"matches case '{folder}'")
        else:
            findings.add("warn", H_ENTRY, "entry", "no case folder or title in catalog.json matches")

    if require(fields, H_PROPOSED, "proposed-verdict", findings):
        findings.add("pass", H_PROPOSED, "proposed-verdict", "provided")

    details = fields.get(H_DETAILS)
    if details and re.search(r"\d|https://", details):
        findings.add("pass", H_DETAILS, "numeric-details", "numbers or links provided")
    else:
        findings.add(
            "block", H_DETAILS, "numeric-details", "no numbers or URLs",
            "Include commands, observed vs control values, and pinned links.",
        )

    update_type = fields.get(H_UPDATE_TYPE, "")
    if not update_type:
        findings.add("warn", H_UPDATE_TYPE, "update-type", "type of update not stated")
    visual = fields.get(H_DISPUTE_VISUAL)
    prior_art_na = update_type.lower().startswith("prior art link") and visual and is_placeholder(visual)
    if prior_art_na or require(fields, H_DISPUTE_VISUAL, "visual-integrity", findings):
        findings.add("pass", H_DISPUTE_VISUAL, "visual-integrity", "provided or not required")

    if require(fields, H_DISPUTE_ENV, "environment", findings):
        findings.add("pass", H_DISPUTE_ENV, "environment", "provided")


def code_block(text: str, language: str) -> str:
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}{language}\n{text}\n{fence}"


def review_replication(root: Path, fields: dict[str, str], findings: Findings) -> str:
    """Checks a replication report and returns the logging snippet."""
    folder = None
    target = require(fields, H_CASE, "target-case", findings)
    if target:
        index = load_case_index(root)
        folder = match_case(target, index)
        if folder:
            findings.add("pass", H_CASE, "target-case", f"matches case '{folder}'")
        else:
            names = {normalize_name(n): entry[0] for entry in index for n in entry}
            close = difflib.get_close_matches(normalize_name(target), list(names), n=6, cutoff=0.3)
            suggestions = list(dict.fromkeys(names[c] for c in close))[:3]
            findings.add(
                "block", H_CASE, "target-case",
                f"unknown case; closest matches: {', '.join(suggestions) or 'none'}",
                "Use an exact folder name from catalog.json.",
            )

    outcome = first_token(fields.get(H_OUTCOME))
    if outcome in validate.VALID_REPLICATION_OUTCOMES:
        findings.add("pass", H_OUTCOME, "outcome", outcome)
    else:
        findings.add("block", H_OUTCOME, "outcome", "no valid outcome selected", "Choose an outcome from the form.")
        outcome = "<outcome>"

    values = {}
    for heading, check in ((H_REP_ENV, "environment"), (H_COMMAND, "command"), (H_OBSERVED, "observed-output")):
        values[check] = require(fields, heading, check, findings)
        if values[check]:
            findings.add("pass", heading, check, "provided")

    parts = [
        "python3 scripts/log_replication.py",
        f"--case {shlex.quote(folder or '<case folder>')}",
        "--verifier '@<handle>'",
        f"--outcome {shlex.quote(outcome)}",
        f"--command {shlex.quote(redact(values['command'] or '<command>'))}",
        f"--output {shlex.quote(redact(values['observed-output'] or '<observed output>')[:1200])}",
    ]
    if outcome in {"partial", "not-reproduced"}:
        parts.append("--differs-baseline")
    return "### Record this replication\n\n" + code_block(" \\\n  ".join(parts), "bash")


def review_papercve_issue(root: Path, title: str, body: str, findings: Findings) -> None:
    """Validate a PaperCVE [audit] Issue body using the portable PaperCVE record rules."""
    skill_scripts = root / ".agents" / "skills" / "papercve" / "scripts"
    if not skill_scripts.is_dir():
        skill_scripts = Path(__file__).resolve().parent.parent / ".agents" / "skills" / "papercve" / "scripts"
    if str(skill_scripts) not in sys.path:
        sys.path.insert(0, str(skill_scripts))
    import record  # noqa: E402

    try:
        record.english(title, "Issue title", required=True)
        parsed = record.parse(body, "finding")
        findings.add(
            "pass",
            "papercve",
            "papercve-record",
            f"valid PaperCVE finding JSON (revision {record.revision(parsed)[:12]})",
        )
    except ValueError as exc:
        findings.add(
            "block",
            "papercve",
            "papercve-record",
            str(exc),
            "Fix the PaperCVE JSON payload and validate with .agents/skills/papercve/scripts/record.py check.",
        )


def review_issue(root: Path, title: str, body: str, labels: list[str]) -> dict:
    findings = Findings()
    fields = parse_issue_form(body)
    kind = detect_issue_type(title, labels, fields, body=body)
    add: list[str] = []
    remove: list[str] = []
    verdict_token = category = extra = ""

    if kind == "papercve":
        review_papercve_issue(root, title, body, findings)
    elif kind == "finding":
        verdict_token, category = review_finding(fields, findings)
    elif kind == "dispute":
        review_dispute(root, fields, findings)
    elif kind == "replication":
        extra = review_replication(root, fields, findings)
    else:
        findings.add(
            "warn", "issue", "template",
            "Thanks for the report. It does not follow an Issue Form, so it was not checked in detail.",
            "Please reopen it with the finding, update, or replication template.",
        )

    if validate.LEAKED_PATH_RE.search(f"{title}\n{body}"):
        findings.add("block", "issue", "privacy-leak", "local filesystem path detected", "Edit the issue to remove it.")
    else:
        findings.add("pass", "issue", "privacy-leak", "no local paths detected")

    blocked = findings.count("block") > 0
    if kind != "papercve":
        if blocked:
            add.append("status:needs-evidence")
            remove.append("review:auto-passed")
        elif kind != "generic" and verdict_token != "hypothesis-only":
            add.append("review:auto-passed")
            remove.append("status:needs-evidence")
        if verdict_token == "hypothesis-only":
            add.append("status:needs-repro")
            if not blocked:
                remove.append("review:auto-passed")
        if category:
            add.append(f"category:{category}")

    verdict = "NEEDS_EVIDENCE" if blocked else "TRIAGE_PASSED"
    markdown = render_markdown(f"Automated issue triage ({kind})", verdict, findings, extra)
    return build_result(
        "issue", verdict, findings, markdown,
        issue_type=kind, add_labels=add, remove_labels=remove,
    )


# --- CLI -------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    common.add_argument("--json-out", type=Path, default=None)
    common.add_argument("--markdown-out", type=Path, default=None)
    common.add_argument("--fail-on-block", action="store_true", help="Exit 1 when any blocking finding exists.")

    parser = argparse.ArgumentParser(description="Review a pull request or Issue Form submission.")
    sub = parser.add_subparsers(dest="mode", required=True)
    pr = sub.add_parser("pr", parents=[common], help="Review the checked-out pull request.")
    pr.add_argument("--base", default=None, help="Base git ref.")
    pr.add_argument("--head", default="HEAD", help="Head git ref.")
    pr.add_argument("--changed-files", type=Path, default=None, help="Newline-separated paths; overrides git diff.")
    pr.add_argument("--pr-body-file", type=Path, default=None)
    pr.add_argument("--pr-title", default="")
    issue = sub.add_parser("issue", parents=[common], help="Triage an Issue Form body.")
    issue.add_argument("--title", default="")
    issue.add_argument("--body-file", type=Path, required=True)
    issue.add_argument("--labels", default="", help="Comma-separated existing labels.")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    try:
        if args.mode == "pr":
            body = read_text(args.pr_body_file) if args.pr_body_file else None
            result = review_pr(root, args.base, args.head, args.changed_files, body, args.pr_title)
        else:
            labels = [label.strip() for label in args.labels.split(",") if label.strip()]
            result = review_issue(root, args.title, read_text(args.body_file), labels)
    except OSError as exc:
        print(f"error: {redact(str(exc))}", file=sys.stderr)
        return 2

    if args.json_out:
        args.json_out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.markdown_out:
        args.markdown_out.write_text(result["markdown"], encoding="utf-8")

    for f in result["findings"]:
        print(f"[{f['severity'].upper():5s}] {f['check']} ({f['scope']}): {f['message']}")
    print(
        f"Verdict: {result['verdict']} (block={result['blocking_count']}, "
        f"warn={result['warning_count']}, pass={result['pass_count']})"
    )
    return 1 if args.fail_on_block and result["blocking_count"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
