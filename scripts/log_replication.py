#!/usr/bin/env python3
"""Record an independent replication log under replications/ with optional auto-execution."""

from __future__ import annotations

import argparse
import datetime as dt
import itertools
import json
import platform
import re
import subprocess
import sys
from pathlib import Path

if __package__:
    from . import validate
else:
    import validate

VALID_OUTCOMES = sorted(validate.VALID_REPLICATION_OUTCOMES)
SLUG_RE = re.compile(r"[^a-z0-9]+")


def slugify(text: str, limit: int = 36) -> str:
    slug = SLUG_RE.sub("-", text.lower()).strip("-")
    return (slug[:limit].rstrip("-")) or "case"


def detect_packages(case_data: dict) -> str:
    kind = case_data["repro"]["kind"]
    if kind in {"stdlib", "root-stdlib"}:
        return "stdlib-only"
    pkgs: list[str] = []
    for mod in ("torch", "transformers", "accelerate", "numpy"):
        try:
            m = __import__(mod)
            pkgs.append(f"{mod}=={getattr(m, '__version__', 'unknown')}")
        except Exception:
            continue
    return ", ".join(pkgs) if pkgs else "unknown"


def run_case(root: Path, case_name: str, case_data: dict) -> tuple[str, bool, str]:
    repro = case_data["repro"]
    kind = repro["kind"]
    if kind == "external-data":
        raise ValueError("--run is not supported for external-data cases; pass --output manually.")
    actual, expected = validate.execute_repro(
        root if kind == "root-stdlib" else root / case_name,
        repro["command"],
        repro.get("expected_file"),
        repro.get("output_file"),
        repro.get("timeout_sec", 60),
    )
    return observed_snippet(actual), actual == expected, " ".join(repro["command"])


def observed_snippet(output: str, limit: int = 8192) -> str:
    output = output.strip()
    if len(output) <= limit:
        return output
    marker = "... [truncated]"
    complete, _, _ = output[:limit - len(marker)].rpartition("\n")
    return f"{complete}\n{marker}" if complete else marker


def repo_commit(root: Path) -> str:
    return subprocess.check_output(["git", "rev-parse", "--verify", "HEAD"], cwd=root, text=True).strip()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create a structured independent replication log under replications/.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--case", required=True, help="Exact top-level case folder name.")
    parser.add_argument("--verifier", required=True, help="GitHub handle (e.g. @alice) or verifier ID.")
    parser.add_argument("--outcome", "--status", default="reproduced", choices=VALID_OUTCOMES)
    parser.add_argument("--run", action="store_true", help="Execute the case reproducer automatically and capture output.")
    parser.add_argument("--command", default="", help="Command executed (auto-filled when --run is set).")
    parser.add_argument("--output", default="", help="Observed output snippet (auto-filled when --run is set).")
    parser.add_argument("--packages", default="", help="Package versions (auto-detected when omitted).")
    parser.add_argument("--hardware", default="CPU", help="Hardware summary (e.g. 'CPU x86_64', 'Apple M3', 'RTX 4090').")
    baseline = parser.add_mutually_exclusive_group()
    baseline.add_argument("--matches-baseline", dest="matches_baseline", action="store_true")
    baseline.add_argument("--differs-baseline", dest="matches_baseline", action="store_false")
    parser.set_defaults(matches_baseline=None)
    parser.add_argument("--run-url", help="HTTPS link to the run or its public log.")
    parser.add_argument("--ai-assisted", action="store_true", default=False)
    parser.add_argument("--notes", default="")
    parser.add_argument("--date", default=dt.date.today().isoformat(), help="Run date YYYY-MM-DD.")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    if not validate.valid_date(args.date):
        print("error: --date must be a valid YYYY-MM-DD calendar date", file=sys.stderr)
        return 1
    if args.run_url is not None and not validate.RUN_URL_RE.fullmatch(args.run_url):
        print("error: --run-url must be an HTTPS URL", file=sys.stderr)
        return 1
    case_dir = root / args.case
    manifest_path = case_dir / "case.json"
    if case_dir.resolve().parent != root or args.case != case_dir.name or not manifest_path.is_file():
        print(f"error: case folder not found or missing case.json: {args.case}", file=sys.stderr)
        return 1

    case_data = json.loads(manifest_path.read_text(encoding="utf-8"))
    try:
        commit = repo_commit(root)
    except (OSError, subprocess.CalledProcessError):
        print("error: recording repo_commit requires a Git checkout with a commit", file=sys.stderr)
        return 1
    observed = observed_snippet(args.output)
    command = args.command.strip()
    matches = args.outcome == "reproduced" if args.matches_baseline is None else args.matches_baseline

    if args.run:
        try:
            observed, matches, auto_cmd = run_case(root, args.case, case_data)
        except Exception as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        if not command:
            command = auto_cmd

    if len(observed) < 10:
        print("error: --output must be at least 10 characters (or pass --run)", file=sys.stderr)
        return 1
    if len(command) < 2:
        print("error: --command is required (or pass --run)", file=sys.stderr)
        return 1

    os_str = f"{platform.system()} {platform.release().split('-')[0]} ({platform.machine()})"
    py_str = platform.python_version()
    pkgs = args.packages.strip() or detect_packages(case_data)

    record: dict = {
        "case": args.case,
        "date": args.date,
        "repo_commit": commit,
        "verifier": args.verifier,
        "outcome": args.outcome,
        "environment": {
            "os": os_str,
            "python": py_str,
            "packages": pkgs,
            "hardware": args.hardware,
        },
        "command": command,
        "observed_output": observed,
        "matches_baseline": matches,
        "ai_assisted": args.ai_assisted,
    }
    if args.run_url:
        record["run_url"] = args.run_url
    if args.notes.strip():
        record["notes"] = args.notes.strip()

    rep_dir = root / "replications"
    rep_dir.mkdir(exist_ok=True)
    verifier_slug = slugify(args.verifier.lstrip("@"), limit=20)
    case_slug = slugify(case_data.get("title", args.case), limit=36)
    stem = f"{args.date}-{verifier_slug}-{case_slug}"
    for number in itertools.count(1):
        filename = f"{stem}.json" if number == 1 else f"{stem}-{number}.json"
        try:
            with (rep_dir / filename).open("x", encoding="utf-8") as handle:
                json.dump(record, handle, indent=2, ensure_ascii=False)
                handle.write("\n")
            break
        except FileExistsError:
            continue

    print(f"Wrote replications/{filename}")
    print("Next steps:")
    print("  1. python3 scripts/audit_claims.py --write-checksums")
    print("  2. python3 scripts/update_readme.py")
    print("  3. python3 scripts/validate.py --check-catalog --check-visuals --audit-claims --check-readme")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
