#!/usr/bin/env python3
"""Verify formal proofs in Lean 4 and Rocq/Coq have zero sorry/Admitted and no unsafe axioms."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

FORBIDDEN_LEAN_TOKENS = (
    "sorryAx",
    "Lean.ofReduceBool",
    "Lean.trustCompiler",
    "native_decide",
)
FORBIDDEN_LEAN_DECL_RE = re.compile(r"^\s*axiom\s+", re.MULTILINE)
FORBIDDEN_ROCQ_RE = re.compile(r"\b(Admitted|Axiom|Axioms|Parameter|Parameters|Conjecture)\b")


def check_lean(root: Path) -> tuple[int, list[str]]:
    lean_dir = root / "formal" / "lean"
    files = sorted(lean_dir.glob("*.lean"))
    errors: list[str] = []
    if not files:
        return 0, ["no .lean files found under formal/lean/"]
    for path in files:
        text = path.read_text(encoding="utf-8")
        if FORBIDDEN_LEAN_DECL_RE.search(text):
            errors.append(f"{path.relative_to(root)}: custom axiom declaration forbidden")
        if "native_decide" in text:
            errors.append(f"{path.relative_to(root)}: native_decide forbidden")
        proc = subprocess.run(
            ["lean", str(path)],
            capture_output=True,
            text=True,
            check=False,
        )
        out = (proc.stdout or "") + (proc.stderr or "")
        if proc.returncode != 0:
            tail = " | ".join(out.strip().splitlines()[:4])
            errors.append(f"{path.relative_to(root)}: lean failed (exit {proc.returncode}): {tail}")
            continue
        for tok in FORBIDDEN_LEAN_TOKENS:
            if tok in out:
                errors.append(f"{path.relative_to(root)}: forbidden axiom token {tok} in output")
        if "warning:" in out.lower():
            errors.append(f"{path.relative_to(root)}: unexpected warning in lean output")
    return len(files), errors


def check_rocq(root: Path) -> tuple[int, list[str]]:
    rocq_dir = root / "formal" / "rocq"
    files = sorted(rocq_dir.glob("*.v"))
    errors: list[str] = []
    if not files:
        return 0, ["no .v files found under formal/rocq/"]
    for path in files:
        text = path.read_text(encoding="utf-8")
        match = FORBIDDEN_ROCQ_RE.search(text)
        if match:
            errors.append(f"{path.relative_to(root)}: forbidden Rocq keyword {match.group(1)}")
        proc = subprocess.run(
            ["coqc", "-q", str(path.name)],
            cwd=rocq_dir,
            capture_output=True,
            text=True,
            check=False,
        )
        out = (proc.stdout or "") + (proc.stderr or "")
        if proc.returncode != 0:
            tail = " | ".join(out.strip().splitlines()[:4])
            errors.append(f"{path.relative_to(root)}: coqc failed (exit {proc.returncode}): {tail}")
            continue
        if "Closed under the global context" not in out:
            errors.append(f"{path.relative_to(root)}: missing 'Closed under the global context' in Print Assumptions")
        if "Axioms:" in out:
            errors.append(f"{path.relative_to(root)}: non-empty axioms detected in Print Assumptions")
    # Clean generated .vo/.glob/.vok/.vos artifacts inside formal/rocq
    for ext in ("*.vo", "*.glob", "*.vok", "*.vos", ".*.aux"):
        for artifact in rocq_dir.glob(ext):
            artifact.unlink()
    return len(files), errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify Lean 4 and Rocq/Coq formal proofs.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--target", choices=("all", "lean", "rocq"), default="all")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    errors: list[str] = []
    summary: list[str] = []

    if args.target in ("all", "lean"):
        n, errs = check_lean(root)
        errors.extend(errs)
        summary.append(f"lean: {n} files checked ({len(errs)} errors)")
    if args.target in ("all", "rocq"):
        n, errs = check_rocq(root)
        errors.extend(errs)
        summary.append(f"rocq: {n} files checked ({len(errs)} errors)")

    for err in errors:
        print(f"[FAIL] {err}", file=sys.stderr)
    if errors:
        return 1
    print("[PASS] formal-axioms: " + ", ".join(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
