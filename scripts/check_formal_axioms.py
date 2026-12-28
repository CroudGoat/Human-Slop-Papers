#!/usr/bin/env python3
"""Check proof declarations and reported assumptions in Lean 4 and Rocq."""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
FORBIDDEN_LEAN_RE = re.compile(
    r"\b(?:sorry|sorryAx|admit|native_decide|implemented_by|extern|axiom)\b"
    r"|\bdecide\s*\+\s*native\b|\bset_option\s+[^\n]*?\b(?:warn\.sorry\b|debug\.)"
)
LEAN_NAME = r"(?:«[^»]+»|[\w'!?]+)(?:\.(?:«[^»]+»|[\w'!?]+))*"
LEAN_COMMAND = re.compile(
    rf"\bnamespace\s+({LEAN_NAME})|\b(section|end)\b|\b(?:theorem|lemma)\s+({LEAN_NAME})"
)
LEAN_RESULT = re.compile(
    r"^'(.+)' (?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])\s*$",
    re.MULTILINE,
)
FORBIDDEN_ROCQ_RE = re.compile(
    r"\b(?:Admitted|Axioms?|Parameters?|Conjectures?|Variables?|Hypothes(?:is|es))\b"
    r"|\bUnset\s+[^.]*Checking\b|\bRequire\s+(?:(?!\.(?:\s|$))[\s\S])*?Classical"
)


def source_code(text: str, *, lean: bool) -> str:
    """Ignore strings and nested comments when scanning proof commands."""
    start, end = ("/-", "-/") if lean else ("(*", "*)")
    tokens = re.compile(r'--[^\n]*|"(?:\\.|[^"\\])*"|/-' if lean else r'"(?:""|[^"])*"|\(\*')
    result = []
    pos = 0
    while match := tokens.search(text, pos):
        result.extend((text[pos:match.start()], " "))
        pos = match.end()
        if match.group() == start:
            depth = 1
            while depth and pos < len(text):
                if text.startswith(start, pos):
                    depth += 1
                    pos += 2
                elif text.startswith(end, pos):
                    depth -= 1
                    pos += 2
                else:
                    pos += 1
    return "".join(result) + text[pos:]


def lean_declarations(code: str) -> set[str]:
    names = set()
    scopes: list[str] = []
    for namespace, scope, name in LEAN_COMMAND.findall(code):
        if namespace or scope == "section":
            scopes.append(namespace)
        elif scope == "end":
            if scopes:
                scopes.pop()
        elif name.startswith("_root_."):
            names.add(name.removeprefix("_root_."))
        else:
            names.add(".".join(filter(None, [*scopes, name])))
    return names


def check_lean(root: Path) -> tuple[int, list[str]]:
    files = sorted((root / "formal" / "lean").rglob("*.lean"))
    errors: list[str] = []
    if not files:
        return 0, ["no .lean files found under formal/lean/"]
    for path in files:
        rel = path.relative_to(root)
        code = source_code(path.read_text(encoding="utf-8"), lean=True)
        if match := FORBIDDEN_LEAN_RE.search(code):
            errors.append(f"{rel}: forbidden Lean construct {match.group()}")
            continue
        proc = subprocess.run(["lean", str(path)], capture_output=True, text=True, check=False)
        out = proc.stdout + "\n" + proc.stderr
        if proc.returncode:
            tail = " | ".join(out.strip().splitlines()[:4])
            errors.append(f"{rel}: lean failed (exit {proc.returncode}): {tail}")
            continue
        if "warning:" in out.lower():
            errors.append(f"{rel}: unexpected warning in lean output")
        results = LEAN_RESULT.findall(out)
        if len(results) != out.count("depends on axioms:") + out.count("does not depend on any axioms"):
            errors.append(f"{rel}: unrecognized #print axioms output")
        printed = set()
        for name, dependencies in results:
            # Private declarations include a module and index in Lean's output.
            printed.add(re.sub(r"^_private\..+?\.\d+\.", "", name))
            if dependencies:
                unexpected = {a.strip() for a in dependencies.split(",")} - ALLOWED_AXIOMS
                if unexpected:
                    errors.append(f"{rel}: {name} uses forbidden axioms: {sorted(unexpected)}")
        requests = set(re.findall(rf"#print\s+axioms\s+({LEAN_NAME})", code))
        for name in sorted(lean_declarations(code)):
            if name not in printed or not any(name == req or name.endswith("." + req) for req in requests):
                errors.append(f"{rel}: missing #print axioms output for {name}")
    return len(files), errors


def check_rocq(root: Path) -> tuple[int, list[str]]:
    rocq_dir = root / "formal" / "rocq"
    files = sorted(rocq_dir.rglob("*.v"))
    errors: list[str] = []
    if not files:
        return 0, ["no .v files found under formal/rocq/"]
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "rocq"
        shutil.copytree(rocq_dir, work)
        for path in files:
            rel = path.relative_to(root)
            code = source_code(path.read_text(encoding="utf-8"), lean=False)
            if match := FORBIDDEN_ROCQ_RE.search(code):
                errors.append(f"{rel}: forbidden Rocq construct {match.group()}")
                continue
            declarations = re.findall(r"\b(?:Theorem|Lemma|Corollary|Proposition|Fact|Remark|Example)\s+([\w']+)", code)
            prints = re.findall(r"\bPrint\s+Assumptions\s+(?:[\w']+\.)*([\w']+)\s*\.", code)
            if Counter(declarations) != Counter(prints):
                errors.append(f"{rel}: require one Print Assumptions per declaration")
            proc = subprocess.run(
                ["coqc", "-q", str(path.relative_to(rocq_dir))],
                cwd=work, capture_output=True, text=True, check=False,
            )
            out = proc.stdout + "\n" + proc.stderr
            if proc.returncode:
                tail = " | ".join(out.strip().splitlines()[:4])
                errors.append(f"{rel}: coqc failed (exit {proc.returncode}): {tail}")
                continue
            closed = sum(line.strip() == "Closed under the global context" for line in out.splitlines())
            if not closed or closed != len(declarations):
                errors.append(f"{rel}: expected {len(declarations)} closed proofs, found {closed}")
            if re.search(r"\bAxioms\s*:", out):
                errors.append(f"{rel}: non-empty axioms detected in Print Assumptions")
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
