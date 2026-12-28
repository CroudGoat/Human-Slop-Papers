#!/usr/bin/env python3
"""Record an independent replication log under replications/ with optional auto-execution."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import platform
import re
import subprocess
import sys
from pathlib import Path

VALID_OUTCOMES = ("reproduced", "partial", "not-reproduced", "upstream-fixed")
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
    cmd = list(repro["command"])
    if cmd[0] in {"python", "python3"}:
        cmd[0] = sys.executable
    cwd = root if kind == "root-stdlib" else (root / case_name)
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=repro.get("timeout_sec", 60), check=False)
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout).strip()
        raise RuntimeError(f"reproducer exited {proc.returncode}: {err[:400]}")

    output_file = repro.get("output_file")
    actual = (cwd / output_file).read_text(encoding="utf-8") if output_file else proc.stdout
    expected_file = repro.get("expected_file")
    matches = False
    if expected_file:
        exp_path = (root if kind == "root-stdlib" else (root / case_name)) / expected_file
        if exp_path.is_file():
            matches = actual == exp_path.read_text(encoding="utf-8")
    display_cmd = " ".join(repro["command"])
    return actual.strip()[:1200], matches, display_cmd


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create a structured independent replication log under replications/.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--case", required=True, help="Exact top-level case folder name.")
    parser.add_argument("--verifier", required=True, help="GitHub handle (e.g. @alice) or verifier ID.")
    parser.add_argument("--outcome", default="reproduced", choices=VALID_OUTCOMES)
    parser.add_argument("--run", action="store_true", help="Execute the case reproducer automatically and capture output.")
    parser.add_argument("--command", default="", help="Command executed (auto-filled when --run is set).")
    parser.add_argument("--output", default="", help="Observed output snippet (auto-filled when --run is set).")
    parser.add_argument("--packages", default="", help="Package versions (auto-detected when omitted).")
    parser.add_argument("--hardware", default="CPU", help="Hardware summary (e.g. 'CPU x86_64', 'Apple M3', 'RTX 4090').")
    parser.add_argument("--matches-baseline", dest="matches_baseline", action="store_true", default=True)
    parser.add_argument("--differs-baseline", dest="matches_baseline", action="store_false")
    parser.add_argument("--ai-assisted", action="store_true", default=False)
    parser.add_argument("--notes", default="")
    parser.add_argument("--date", default=dt.date.today().isoformat(), help="Run date YYYY-MM-DD.")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    case_dir = root / args.case
    manifest_path = case_dir / "case.json"
    if not manifest_path.is_file():
        print(f"error: case folder not found or missing case.json: {args.case}", file=sys.stderr)
        return 1

    case_data = json.loads(manifest_path.read_text(encoding="utf-8"))
    observed = args.output.strip()
    command = args.command.strip()
    matches = args.matches_baseline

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
    if args.notes.strip():
        record["notes"] = args.notes.strip()

    rep_dir = root / "replications"
    rep_dir.mkdir(exist_ok=True)
    verifier_slug = slugify(args.verifier.lstrip("@"), limit=20)
    case_slug = slugify(case_data.get("title", args.case), limit=36)
    filename = f"{args.date}-{verifier_slug}-{case_slug}.json"
    out_path = rep_dir / filename
    out_path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Wrote replications/{filename}")
    print("Next steps:")
    print("  1. python3 scripts/update_readme.py")
    print("  2. python3 scripts/validate.py --check-catalog --check-visuals --audit-claims --check-readme")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
