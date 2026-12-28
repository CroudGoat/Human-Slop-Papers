#!/usr/bin/env python3
"""Deterministically update auto-generated stats and verdict tables in README.md and README.en.md."""

from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path
from urllib.parse import quote

SYSTEM_DIRS = frozenset({
    ".git",
    ".github",
    "__pycache__",
    "formal",
    "notes",
    "schema",
    "scripts",
    "templates",
    "tests",
})

STATS_START = "<!-- AUTO-STATS:START -->"
STATS_END = "<!-- AUTO-STATS:END -->"
CATALOG_START = "<!-- AUTO-CATALOG:START -->"
CATALOG_END = "<!-- AUTO-CATALOG:END -->"


def encode_folder(name: str) -> str:
    return quote(name, safe="")


def load_cases(root: Path) -> list[dict]:
    cases: list[dict] = []
    for path in sorted(root.iterdir()):
        if not path.is_dir() or path.name in SYSTEM_DIRS or path.name.startswith("."):
            continue
        manifest = path / "case.json"
        if not manifest.is_file():
            continue
        data = json.loads(manifest.read_text(encoding="utf-8"))
        data["_folder"] = path.name
        cases.append(data)
    return cases


def compute_counts(root: Path, cases: list[dict]) -> dict:
    cats = collections.Counter(c["category"] for c in cases)
    statuses = collections.Counter(c["status"] for c in cases)
    repros = collections.Counter(c["repro"]["kind"] for c in cases)
    verdicts = collections.Counter(c["verdict"]["result"] for c in cases)
    formal_status = collections.Counter(c["verdict"].get("formal_status", "empirical-only") for c in cases)
    lean_files = sorted((root / "formal" / "lean").glob("*.lean")) if (root / "formal" / "lean").is_dir() else []
    rocq_files = sorted((root / "formal" / "rocq").glob("*.v")) if (root / "formal" / "rocq").is_dir() else []
    z3_cases = sum(1 for c in cases if c["verdict"].get("formal_z3"))
    linked_lean = sum(1 for c in cases if c["verdict"].get("formal_lean"))
    linked_rocq = sum(1 for c in cases if c["verdict"].get("formal_rocq"))
    return {
        "total": len(cases),
        "cats": cats,
        "statuses": statuses,
        "repros": repros,
        "verdicts": verdicts,
        "formal_status": formal_status,
        "lean_files": len(lean_files),
        "rocq_files": len(rocq_files),
        "linked_lean": linked_lean,
        "linked_rocq": linked_rocq,
        "z3_cases": z3_cases,
    }


def esc_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def render_stats_block(counts: dict, lang: str) -> str:
    c = counts
    if lang == "ja":
        lines = [
            "| 項目 | 件数・内訳 |",
            "|---|---|",
            f"| 総ケース数 | **{c['total']}**（`implementation`: {c['cats']['implementation']} / `benchmark`: {c['cats']['benchmark']} / `math`: {c['cats']['math']} / `numerics`: {c['cats']['numerics']}） |",
            f"| 判定内訳 (`verdict.result`) | `impl-mismatch-proven`: {c['verdicts']['impl-mismatch-proven']} / `benchmark-bug-proven`: {c['verdicts']['benchmark-bug-proven']} / `counterexample-proven`: {c['verdicts']['counterexample-proven']} / `numeric-boundary-proven`: {c['verdicts']['numeric-boundary-proven']} |",
            f"| 形式検証ステータス | `lean4-verified`: **{c['formal_status']['lean4-verified']}** / `empirical-only`: {c['formal_status']['empirical-only']} |",
            f"| 形式検証ファイル | Lean 4: **{c['lean_files']}** ファイル（ケース連携 {c['linked_lean']}） / Rocq・Coq: **{c['rocq_files']}** ファイル（ケース連携 {c['linked_rocq']}） / Z3 SMT 対象: **{c['z3_cases']}** ケース |",
            f"| 再現種別 (`repro.kind`) | `external-data`: {c['repros']['external-data']} / `stdlib`: {c['repros']['stdlib']} / `torch-cpu`: {c['repros']['torch-cpu']} / `root-stdlib`: {c['repros']['root-stdlib']} |",
            f"| 上流状況 (`status`) | `upstream-reported`: {c['statuses']['upstream-reported']} / `unreported`: {c['statuses']['unreported']} / `mathematical-property`: {c['statuses']['mathematical-property']} / `known-limitation`: {c['statuses']['known-limitation']} / `upstream-fixed`: {c['statuses']['upstream-fixed']} |",
        ]
    else:
        lines = [
            "| Metric | Count / Breakdown |",
            "|---|---|",
            f"| Total cases | **{c['total']}** (`implementation`: {c['cats']['implementation']} / `benchmark`: {c['cats']['benchmark']} / `math`: {c['cats']['math']} / `numerics`: {c['cats']['numerics']}) |",
            f"| Verdicts (`verdict.result`) | `impl-mismatch-proven`: {c['verdicts']['impl-mismatch-proven']} / `benchmark-bug-proven`: {c['verdicts']['benchmark-bug-proven']} / `counterexample-proven`: {c['verdicts']['counterexample-proven']} / `numeric-boundary-proven`: {c['verdicts']['numeric-boundary-proven']} |",
            f"| Formal verification status | `lean4-verified`: **{c['formal_status']['lean4-verified']}** / `empirical-only`: {c['formal_status']['empirical-only']} |",
            f"| Formal proof files | Lean 4: **{c['lean_files']}** files ({c['linked_lean']} linked) / Rocq/Coq: **{c['rocq_files']}** files ({c['linked_rocq']} linked) / Z3 SMT: **{c['z3_cases']}** cases |",
            f"| Reproducer kind (`repro.kind`) | `external-data`: {c['repros']['external-data']} / `stdlib`: {c['repros']['stdlib']} / `torch-cpu`: {c['repros']['torch-cpu']} / `root-stdlib`: {c['repros']['root-stdlib']} |",
            f"| Upstream status (`status`) | `upstream-reported`: {c['statuses']['upstream-reported']} / `unreported`: {c['statuses']['unreported']} / `mathematical-property`: {c['statuses']['mathematical-property']} / `known-limitation`: {c['statuses']['known-limitation']} / `upstream-fixed`: {c['statuses']['upstream-fixed']} |",
        ]
    return "\n".join([STATS_START, *lines, STATS_END])


def render_catalog_block(cases: list[dict], lang: str) -> str:
    if lang == "ja":
        summary = f"全 {len(cases)} ケースの判定・形式検証一覧（自動生成）"
        header = "| # | ケース | カテゴリ | 判定 | 形式検証 | 再現種別 | 状態 |"
    else:
        summary = f"Full verdict and formal-verification table ({len(cases)} cases, auto-generated)"
        header = "| # | Case | Category | Verdict | Formal | Repro | Status |"

    rows = [
        CATALOG_START,
        "<details>",
        f"<summary>{summary}</summary>",
        "",
        header,
        "|---:|---|---|---|---|---|---|",
    ]
    for idx, c in enumerate(cases, 1):
        folder_url = encode_folder(c["_folder"])
        title = esc_cell(c["title"])
        v = c["verdict"]
        formal_links: list[str] = []
        if v.get("formal_lean"):
            formal_links.append(f"[Lean]({v['formal_lean']})")
        if v.get("formal_rocq"):
            formal_links.append(f"[Rocq]({v['formal_rocq']})")
        if v.get("formal_z3"):
            formal_links.append("[Z3](formal/z3/verify_all.py)")
        formal_cell = " · ".join(formal_links) if formal_links else "`empirical-only`"
        rows.append(
            f"| {idx} | [{title}]({folder_url}/) | `{c['category']}` | `{v['result']}` | {formal_cell} | `{c['repro']['kind']}` | `{c['status']}` |"
        )
    rows.extend(["", "</details>", CATALOG_END])
    return "\n".join(rows)


def replace_block(text: str, start: str, end: str, replacement: str) -> str:
    si = text.find(start)
    ei = text.find(end)
    if si == -1 or ei == -1 or ei < si:
        raise ValueError(f"missing marker pair: {start} ... {end}")
    return text[:si] + replacement + text[ei + len(end):]


def render_readme(readme_path: Path, cases: list[dict], counts: dict, lang: str) -> str:
    text = readme_path.read_text(encoding="utf-8")
    text = replace_block(text, STATS_START, STATS_END, render_stats_block(counts, lang))
    text = replace_block(text, CATALOG_START, CATALOG_END, render_catalog_block(cases, lang))
    return text


def sync_readmes(root: Path, check_only: bool) -> list[str]:
    cases = load_cases(root)
    counts = compute_counts(root, cases)
    targets = ((root / "README.md", "ja"), (root / "README.en.md", "en"))
    stale: list[str] = []
    for path, lang in targets:
        if not path.is_file():
            continue
        current = path.read_text(encoding="utf-8")
        updated = render_readme(path, cases, counts, lang)
        if updated != current:
            if check_only:
                stale.append(path.name)
            else:
                path.write_text(updated, encoding="utf-8")
    return stale


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Update or verify auto-generated README tables.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--check", action="store_true", help="Fail if README.md or README.en.md is stale.")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    try:
        stale = sync_readmes(root, check_only=args.check)
    except ValueError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1

    if args.check:
        if stale:
            print(f"[FAIL] out-of-date README files ({', '.join(stale)}); run: python3 scripts/update_readme.py", file=sys.stderr)
            return 1
        print("[PASS] README.md and README.en.md auto-generated sections are in sync")
    else:
        print("Updated README.md and README.en.md auto-generated sections")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
