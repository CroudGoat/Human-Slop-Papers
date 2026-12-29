#!/usr/bin/env python3
"""Deterministically update auto-generated stats, category sections, and verdict tables in README.md and README.en.md."""

from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

if __package__:
    from .audit_claims import collect_evidence_files
else:
    from audit_claims import collect_evidence_files

SYSTEM_DIRS = frozenset({
    ".git",
    ".github",
    "__pycache__",
    "findings",
    "formal",
    "notes",
    "replications",
    "schema",
    "scripts",
    "templates",
    "tests",
})

STATS_START = "<!-- AUTO-STATS:START -->"
STATS_END = "<!-- AUTO-STATS:END -->"
CATALOG_START = "<!-- AUTO-CATALOG:START -->"
CATALOG_END = "<!-- AUTO-CATALOG:END -->"
SECTIONS_START = "<!-- AUTO-SECTIONS:START -->"
SECTIONS_END = "<!-- AUTO-SECTIONS:END -->"
REPLICATIONS_START = "<!-- AUTO-REPLICATIONS:START -->"
REPLICATIONS_END = "<!-- AUTO-REPLICATIONS:END -->"

DEFAULT_SECTIONS = [
    {"key": "norm_opt", "ja": "正規化・損失・最適化", "en": "Normalization, Loss, and Optimization"},
    {"key": "attn_sae", "ja": "Attention・位置表現・適応・拡散・SAE", "en": "Attention, Positional Encoding, Adaptation, Diffusion, and SAE"},
    {"key": "multimodal", "ja": "マルチモーダル・音声", "en": "Multimodal and Audio"},
    {"key": "cache_gen", "ja": "キャッシュ・マスク・SSM・生成", "en": "Caching, Masking, SSM, and Generation"},
    {"key": "moe_rl", "ja": "MoE・学習処理・RL", "en": "MoE, Training, and RL"},
    {"key": "bench", "ja": "ベンチマーク・採点", "en": "Benchmarks and Scoring"},
    {"key": "tables", "ja": "公開論文の掲載表・算術フォレンジック", "en": "Published Paper Tables and Arithmetic Forensics"},
]

CATEGORY_DEFAULT_SECTION = {
    "numerics": "norm_opt",
    "math": "norm_opt",
    "implementation": "cache_gen",
    "benchmark": "bench",
}

STATUS_JA = {
    "unreported": "未報告",
    "upstream-reported": "既報",
    "upstream-fixed": "修正済",
    "mathematical-property": "数理的性質",
    "known-limitation": "既知制約",
}

SEVERITY_LEVELS = ("critical", "high", "medium", "low")
SEVERITY_ORDER = {level: idx for idx, level in enumerate(SEVERITY_LEVELS)}
SEVERITY_LABEL = {"critical": "Critical", "high": "High", "medium": "Medium", "low": "Low"}


def resolve_severity(case: dict, case_meta: dict | None = None) -> str:
    """Resolve case severity from case.json, readme_sections.json, or deterministic fallback."""
    folder = case.get("_folder", "")
    if "severity" in case:
        raw = case["severity"]
    elif case_meta and "severity" in case_meta.get(folder, {}):
        raw = case_meta[folder]["severity"]
    else:
        return "high" if case.get("category") in {"implementation", "benchmark"} else "medium"
    if not isinstance(raw, str) or raw not in SEVERITY_ORDER:
        raise ValueError(f"invalid severity {raw!r} for case {folder or case.get('title', '?')}")
    return raw


def format_severity_badge(level: str) -> str:
    label = SEVERITY_LABEL[level]
    if level == "critical":
        return f"**`[{label}]`**"
    return f"`[{label}]`"


def format_severity_cell(level: str) -> str:
    label = SEVERITY_LABEL[level]
    if level == "critical":
        return f"**`{label}`**"
    return f"`{label}`"


def encode_folder(name: str) -> str:
    return quote(name, safe="")


def load_section_meta(root: Path) -> dict:
    meta_path = root / "scripts" / "readme_sections.json"
    if meta_path.is_file():
        return json.loads(meta_path.read_text(encoding="utf-8"))
    return {"sections": DEFAULT_SECTIONS, "cases": {}}


def extract_bold_summary(readme_path: Path) -> str:
    if not readme_path.is_file():
        return ""
    text = readme_path.read_text(encoding="utf-8")
    m = re.search(r"^\*\*([^*]+)\*\*", text, re.MULTILINE)
    return m.group(1).strip() if m else ""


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
        data["_bold_ja"] = extract_bold_summary(path / "README.md")
        cases.append(data)
    return cases


def load_replications(root: Path) -> list[dict]:
    rep_dir = root / "replications"
    if not rep_dir.is_dir():
        return []
    records: list[dict] = []
    for path in sorted(rep_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        data["_file"] = path.name
        records.append(data)
    return records


def compute_counts(root: Path, cases: list[dict], replications: list[dict], meta: dict | None = None) -> dict:
    case_meta = (meta or {}).get("cases", {})
    cats = collections.Counter(c["category"] for c in cases)
    severities = collections.Counter(resolve_severity(c, case_meta) for c in cases)
    statuses = collections.Counter(c["status"] for c in cases)
    repros = collections.Counter(c["repro"]["kind"] for c in cases)
    verdicts = collections.Counter(c["verdict"]["result"] for c in cases)
    formal_status = collections.Counter(c["verdict"].get("formal_status", "empirical-only") for c in cases)
    rep_outcomes = collections.Counter(r["outcome"] for r in replications)
    lean_files = sorted((root / "formal" / "lean").rglob("*.lean")) if (root / "formal" / "lean").is_dir() else []
    rocq_files = sorted((root / "formal" / "rocq").rglob("*.v")) if (root / "formal" / "rocq").is_dir() else []
    z3_cases = sum(1 for c in cases if c["verdict"].get("formal_z3"))
    z3_script = root / "formal" / "z3" / "verify_all.py"
    if z3_script.is_file():
        z3_text = z3_script.read_text(encoding="utf-8")
        z3_topics = len(re.findall(r"^\s*#\s*\d+\.\s+", z3_text, re.MULTILINE))
        z3_checks = len(re.findall(r"^\s*check_(?:sat|valid)\(", z3_text, re.MULTILINE))
    else:
        z3_topics = 0
        z3_checks = 0
    linked_lean = sum(1 for c in cases if c["verdict"].get("formal_lean"))
    linked_rocq = sum(1 for c in cases if c["verdict"].get("formal_rocq"))
    return {
        "total": len(cases),
        "checksums": len(collect_evidence_files(root)),
        "cats": cats,
        "severities": severities,
        "statuses": statuses,
        "repros": repros,
        "verdicts": verdicts,
        "formal_status": formal_status,
        "lean_files": len(lean_files),
        "rocq_files": len(rocq_files),
        "linked_lean": linked_lean,
        "linked_rocq": linked_rocq,
        "z3_cases": z3_cases,
        "z3_topics": z3_topics,
        "z3_checks": z3_checks,
        "replications_total": len(replications),
        "rep_outcomes": rep_outcomes,
        "replicated_cases": len({r["case"] for r in replications}),
    }


def esc_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def render_stats_block(counts: dict, lang: str) -> str:
    c = counts
    if lang == "ja":
        sev = c["severities"]
        lines = [
            "| 項目 | 件数・内訳 |",
            "|---|---|",
            "| 作成・確認状況 | **AI による自動作成のみ（人間によるレビュー・目視チェック未実施）** |",
            f"| 総ケース数 | **{c['total']}**（`implementation`: {c['cats']['implementation']} / `benchmark`: {c['cats']['benchmark']} / `math`: {c['cats']['math']} / `numerics`: {c['cats']['numerics']}） |",
            f"| 重要度内訳 (`severity`) | **`Critical`**: **{sev['critical']}** / `High`: **{sev['high']}** / `Medium`: **{sev['medium']}** / `Low`: **{sev['low']}** |",
            f"| 判定内訳 (`verdict.result`) | `impl-mismatch-proven`: {c['verdicts']['impl-mismatch-proven']} / `benchmark-bug-proven`: {c['verdicts']['benchmark-bug-proven']} / `counterexample-proven`: {c['verdicts']['counterexample-proven']} / `numeric-boundary-proven`: {c['verdicts']['numeric-boundary-proven']} |",
            f"| 形式検証ステータス | `lean4-verified`: **{c['formal_status']['lean4-verified']}** / `empirical-only`: {c['formal_status']['empirical-only']} |",
            f"| 形式検証ファイル | Lean 4: **{c['lean_files']}** ファイル（ケース連携 {c['linked_lean']}） / Rocq・Coq: **{c['rocq_files']}** ファイル（ケース連携 {c['linked_rocq']}） / Z3 SMT: **{c['z3_topics']}** テーマ・**{c['z3_checks']}** 検査（ケース連携 {c['z3_cases']}） |",
            f"| 再現種別 (`repro.kind`) | `external-data`: {c['repros']['external-data']} / `stdlib`: {c['repros']['stdlib']} / `torch-cpu`: {c['repros']['torch-cpu']} / `root-stdlib`: {c['repros']['root-stdlib']} |",
            f"| 上流状況 (`status`) | `upstream-reported`: {c['statuses']['upstream-reported']} / `unreported`: {c['statuses']['unreported']} / `mathematical-property`: {c['statuses']['mathematical-property']} / `known-limitation`: {c['statuses']['known-limitation']} / `upstream-fixed`: {c['statuses']['upstream-fixed']} |",
            f"| 独立追試ログ ([`replications/`](replications/README.md)) | **{c['replications_total']} 件**（対象 {c['replicated_cases']} ケース：`reproduced`: {c['rep_outcomes']['reproduced']} / `partial`: {c['rep_outcomes']['partial']} / `not-reproduced`: {c['rep_outcomes']['not-reproduced']} / `upstream-fixed`: {c['rep_outcomes']['upstream-fixed']}） |",
            "",
            "<details>",
            "<summary>重要度ランク基準（AI による自動分類・人手チェック未実施）</summary>",
            "",
            "> この重要度ランク（`Critical` / `High` / `Medium` / `Low`）は **AI が自動で付けた目安**であり、人間によるチェックは入っていません。最小の再現条件で起きる技術的破綻の種類を示すもので、実運用での発生頻度や研究不正の判定ではありません。",
            "",
            "| ランク | 基準 |",
            "|---|---|",
            "| **`Critical`** | 警告なしに計算・メモリ・KV キャッシュが壊れる、更新や採点が反転する、文書間で情報が漏れる、または主要定理・主要アルゴリズム式そのものに反例がある |",
            "| `High` | 主要な機能・マスク・キャッシュ・評価ハーネス、または論文の主要式・掲載表に明確な仕様不一致や数値矛盾がある |",
            "| `Medium` | 低精度丸め・特定のオプション組合せ・境界条件・局所的な表の数値ずれ・付録の証明ステップの誤りなど、条件付きで発生する |",
            "| `Low` | 既知の理論的境界や docstring・表記上の誤りなど、限定的な注記レベルにとどまる |",
            "",
            "</details>",
        ]
    else:
        sev = c["severities"]
        lines = [
            "| Metric | Count / Breakdown |",
            "|---|---|",
            "| Authorship & review | **AI-generated only (not human-reviewed)** |",
            f"| Total cases | **{c['total']}** (`implementation`: {c['cats']['implementation']} / `benchmark`: {c['cats']['benchmark']} / `math`: {c['cats']['math']} / `numerics`: {c['cats']['numerics']}) |",
            f"| Severity breakdown (`severity`) | **`Critical`**: **{sev['critical']}** / `High`: **{sev['high']}** / `Medium`: **{sev['medium']}** / `Low`: **{sev['low']}** |",
            f"| Verdicts (`verdict.result`) | `impl-mismatch-proven`: {c['verdicts']['impl-mismatch-proven']} / `benchmark-bug-proven`: {c['verdicts']['benchmark-bug-proven']} / `counterexample-proven`: {c['verdicts']['counterexample-proven']} / `numeric-boundary-proven`: {c['verdicts']['numeric-boundary-proven']} |",
            f"| Formal verification status | `lean4-verified`: **{c['formal_status']['lean4-verified']}** / `empirical-only`: {c['formal_status']['empirical-only']} |",
            f"| Formal proof files | Lean 4: **{c['lean_files']}** files ({c['linked_lean']} linked) / Rocq/Coq: **{c['rocq_files']}** files ({c['linked_rocq']} linked) / Z3 SMT: **{c['z3_topics']}** topics / **{c['z3_checks']}** checks ({c['z3_cases']} linked) |",
            f"| Reproducer kind (`repro.kind`) | `external-data`: {c['repros']['external-data']} / `stdlib`: {c['repros']['stdlib']} / `torch-cpu`: {c['repros']['torch-cpu']} / `root-stdlib`: {c['repros']['root-stdlib']} |",
            f"| Upstream status (`status`) | `upstream-reported`: {c['statuses']['upstream-reported']} / `unreported`: {c['statuses']['unreported']} / `mathematical-property`: {c['statuses']['mathematical-property']} / `known-limitation`: {c['statuses']['known-limitation']} / `upstream-fixed`: {c['statuses']['upstream-fixed']} |",
            f"| Independent replications ([`replications/`](replications/README.md)) | **{c['replications_total']}** ({c['replicated_cases']} cases: `reproduced`: {c['rep_outcomes']['reproduced']} / `partial`: {c['rep_outcomes']['partial']} / `not-reproduced`: {c['rep_outcomes']['not-reproduced']} / `upstream-fixed`: {c['rep_outcomes']['upstream-fixed']}) |",
            "",
            "<details>",
            "<summary>Severity rubric (AI-classified, not human-reviewed)</summary>",
            "",
            "> These severity ranks (`Critical` / `High` / `Medium` / `Low`) were **assigned automatically by AI without human review**. They indicate the technical failure class under the minimal trigger, not real-world frequency or research misconduct.",
            "",
            "| Rank | Criteria |",
            "|---|---|",
            "| **`Critical`** | Silent computation, memory, or KV-cache corruption; inverted update, rejection, or scoring direction; cross-document leakage; or refutation of a headline theorem or core algorithm equation |",
            "| `High` | Clear specification mismatch, broken feature/mask/cache/scorer path, or major contradiction in a headline equation or table |",
            "| `Medium` | Conditional precision/rounding edge case, narrow option interaction, localized table discrepancy, or appendix proof-step error |",
            "| `Low` | Known theoretical boundary caveat, docstring or notation inaccuracy, or narrow specification note |",
            "",
            "</details>",
        ]
    return "\n".join([STATS_START, *lines, STATS_END])


def format_rep_cell(reps: list[dict]) -> str:
    if not reps:
        return "—"
    cnt = collections.Counter(r["outcome"] for r in reps)
    parts: list[str] = []
    if cnt["reproduced"]:
        parts.append(f"{cnt['reproduced']} reproduced")
    if cnt["partial"]:
        parts.append(f"{cnt['partial']} partial")
    if cnt["not-reproduced"]:
        parts.append(f"{cnt['not-reproduced']} not-repro")
    if cnt["upstream-fixed"]:
        parts.append(f"{cnt['upstream-fixed']} fixed")
    return " / ".join(parts)


def render_catalog_block(cases: list[dict], replications: list[dict], lang: str, meta: dict | None = None) -> str:
    case_meta = (meta or {}).get("cases", {})
    by_case: dict[str, list[dict]] = collections.defaultdict(list)
    for r in replications:
        by_case[r["case"]].append(r)

    ordered = sorted(cases, key=lambda c: (SEVERITY_ORDER[resolve_severity(c, case_meta)], c["_folder"]))

    if lang == "ja":
        summary = f"全 {len(cases)} ケースの重要度・判定・形式検証・追試一覧（自動生成・重要度順）"
        header = "| # | 重要度 | ケース | カテゴリ | 判定 | 形式検証 | 追試 | 再現種別 | 状態 |"
    else:
        summary = f"Full severity, verdict, formal-verification, and replication table ({len(cases)} cases, auto-generated, sorted by severity)"
        header = "| # | Severity | Case | Category | Verdict | Formal | Replications | Repro | Status |"

    rows = [
        CATALOG_START,
        "<details>",
        f"<summary>{summary}</summary>",
        "",
        header,
        "|---:|---|---|---|---|---|---|---|---|",
    ]
    for idx, c in enumerate(ordered, 1):
        folder_url = encode_folder(c["_folder"])
        title = esc_cell(c["title"])
        sev_cell = format_severity_cell(resolve_severity(c, case_meta))
        v = c["verdict"]
        formal_links: list[str] = []
        if v.get("formal_lean"):
            formal_links.append(f"[Lean]({v['formal_lean']})")
        if v.get("formal_rocq"):
            formal_links.append(f"[Rocq]({v['formal_rocq']})")
        if v.get("formal_z3"):
            formal_links.append("[Z3](formal/z3/verify_all.py)")
        formal_cell = " · ".join(formal_links) if formal_links else "`empirical-only`"
        rep_cell = format_rep_cell(by_case.get(c["_folder"], []))
        rows.append(
            f"| {idx} | {sev_cell} | [{title}]({folder_url}/) | `{c['category']}` | `{v['result']}` | {formal_cell} | {rep_cell} | `{c['repro']['kind']}` | `{c['status']}` |"
        )
    rows.extend(["", "</details>", CATALOG_END])
    return "\n".join(rows)


def render_replications_table(replications: list[dict]) -> str:
    if not replications:
        return "\n".join([REPLICATIONS_START, "_No independent replication logs recorded yet._", REPLICATIONS_END])
    lines = [
        REPLICATIONS_START,
        "| Date | Verifier | Case | Outcome | Environment | Baseline Match | Log |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in sorted(replications, key=lambda x: (x["date"], x["_file"]), reverse=True):
        case_url = "../" + encode_folder(r["case"]) + "/"
        env = r["environment"]
        env_s = esc_cell(f"{env['os']} / Py {env['python']} / {env['packages']}")
        match_s = "yes" if r["matches_baseline"] else "diff"
        lines.append(
            f"| `{r['date']}` | `{esc_cell(r['verifier'])}` | [{esc_cell(r['case'])}]({case_url}) | `{r['outcome']}` | {env_s} | `{match_s}` | [{r['_file']}]({r['_file']}) |"
        )
    lines.append(REPLICATIONS_END)
    return "\n".join(lines)


PAPER_SUBSECTIONS = [
    {"key": "paper_math", "ja": "数式・定理・証明の反例", "en": "Equations, Theorems, and Proof Counterexamples"},
    {"key": "paper_tables", "ja": "公開論文の掲載表・数値矛盾", "en": "Published Paper Tables and Arithmetic Forensics"},
    {"key": "paper_numerics", "ja": "数値計算の境界破綻", "en": "Numerical Precision & Boundary Breakdowns"},
]

HARNESS_BENCH_FOLDERS = frozenset({
    "BIG-Bench Hard（lm-eval-harnessのbbh_cot_fewshot抽出切り詰め）",
    "EvalPlus（Mbpp 164・295の恒真式パス）",
    "Instruction-Following Evaluation for Large Language Models",
    "LiveCodeBench（入力エコー除外による分母縮小・pass@k未ガード）",
    "LongBench： A Bilingual, Multitask Benchmark for Long Context Understanding",
    "MMLU-Pro： A More Robust and Challenging Multi-Task Language Understanding Benchmark",
    "RULER： What's the Real Context Size of Your Long-Context Language Models？",
    "SimpleQA（openai simple-evalsの判定反転）",
})


def classify_top_group(case: dict, case_meta: dict) -> tuple[str, str | None]:
    """Split cases into two top-level groups: paper-level errors vs implementation/harness bugs."""
    cat = case["category"]
    folder = case["_folder"]
    m = case_meta.get(folder, {})
    if cat == "math":
        return ("paper", "paper_math")
    if cat == "numerics":
        return ("paper", "paper_numerics")
    if cat == "benchmark":
        if m.get("section") == "tables":
            return ("paper", "paper_tables")
        if folder not in HARNESS_BENCH_FOLDERS and "arxiv.org" in case.get("source_url", ""):
            return ("paper", "paper_tables")
        return ("impl", "bench")
    return ("impl", None)


def render_case_bullet(c: dict, case_meta: dict, lang: str) -> str:
    folder = c["_folder"]
    folder_url = encode_folder(folder)
    m = case_meta.get(folder, {})
    v = c["verdict"]
    sev_badge = format_severity_badge(resolve_severity(c, case_meta))
    badges: list[str] = []
    if v.get("formal_lean"):
        badges.append("Lean 4")
    if v.get("formal_rocq"):
        badges.append("Rocq")
    if v.get("formal_z3"):
        badges.append("Z3")
    if lang == "ja":
        badges.append(STATUS_JA.get(c["status"], c["status"]))
        label = m.get("label_ja") or c["title"]
        summary = m.get("summary_ja") or c["_bold_ja"] or v["false_statement"]
        badge_str = f"（{' · '.join(badges)}）"
    else:
        badges.append(c["status"])
        label = m.get("label_en") or c["title"]
        summary = m.get("summary_en") or v["false_statement"]
        badge_str = f" ({' · '.join(badges)})"
    return f"- {sev_badge} [{label}]({folder_url}/){badge_str} — {summary}"


def render_sections_block(cases: list[dict], meta: dict, lang: str) -> str:
    sections = meta.get("sections", DEFAULT_SECTIONS)
    case_meta = meta.get("cases", {})
    impl_sections = [s for s in sections if s["key"] != "tables"]
    valid_impl_keys = {s["key"] for s in impl_sections}

    paper_grouped: dict[str, list[dict]] = {s["key"]: [] for s in PAPER_SUBSECTIONS}
    impl_grouped: dict[str, list[dict]] = {s["key"]: [] for s in impl_sections}

    for c in cases:
        group, forced_sub = classify_top_group(c, case_meta)
        if group == "paper":
            paper_grouped[forced_sub or "paper_math"].append(c)
        else:
            m = case_meta.get(c["_folder"], {})
            sec_key = forced_sub or m.get("section")
            if sec_key not in valid_impl_keys:
                sec_key = CATEGORY_DEFAULT_SECTION.get(c["category"], impl_sections[0]["key"])
                if sec_key not in valid_impl_keys:
                    sec_key = impl_sections[0]["key"]
            impl_grouped[sec_key].append(c)

    paper_total = sum(len(v) for v in paper_grouped.values())
    impl_total = sum(len(v) for v in impl_grouped.values())

    lines = [SECTIONS_START]

    if paper_total:
        top_heading = (
            f"## 1. 論文そのものの誤り・反例（{paper_total}）"
            if lang == "ja"
            else f"## 1. Paper-Level Errors & Counterexamples ({paper_total})"
        )
        section_note = (
            "> _注: 以下の各ケースの要約・反例解釈・重要度ランクはすべて AI が作成したもので、人間によるチェックは行っていません。必ず各リンク先の再現スクリプトと原典をご確認ください。_"
            if lang == "ja"
            else "> _Note: All summaries, interpretations, and severity ranks below were generated by AI without human review. Always inspect the linked reproducer and primary paper yourself._"
        )
        lines.extend([top_heading, "", section_note, ""])
        for sec in PAPER_SUBSECTIONS:
            items = sorted(
                paper_grouped[sec["key"]],
                key=lambda c: (SEVERITY_ORDER[resolve_severity(c, case_meta)], c["_folder"]),
            )
            if not items:
                continue
            sub_heading = f"### {sec['ja']}（{len(items)}）" if lang == "ja" else f"### {sec['en']} ({len(items)})"
            lines.extend([sub_heading, ""])
            lines.extend(render_case_bullet(c, case_meta, lang) for c in items)
            lines.append("")

    if impl_total:
        top_heading = (
            f"## 2. 公開実装・評価ハーネスのバグ・仕様不一致（{impl_total}）"
            if lang == "ja"
            else f"## 2. Implementation & Evaluation Harness Bugs ({impl_total})"
        )
        section_note = (
            "> _注: 以下の実装・評価ハーネス検証および重要度ランクもすべて AI が作成したもので、人間によるチェックは行っていません。対象バージョンと再現コードをご自身でご確認ください。_"
            if lang == "ja"
            else "> _Note: All implementation and harness reports and severity ranks below were generated by AI without human review. Verify the pinned version and reproducer code yourself._"
        )
        lines.extend([top_heading, "", section_note, ""])
        for sec in impl_sections:
            items = sorted(
                impl_grouped[sec["key"]],
                key=lambda c: (SEVERITY_ORDER[resolve_severity(c, case_meta)], c["_folder"]),
            )
            if not items:
                continue
            sub_heading = f"### {sec['ja']}（{len(items)}）" if lang == "ja" else f"### {sec['en']} ({len(items)})"
            lines.extend([sub_heading, ""])
            lines.extend(render_case_bullet(c, case_meta, lang) for c in items)
            lines.append("")

    if lines[-1] == "":
        lines.pop()
    lines.append(SECTIONS_END)
    return "\n".join(lines)


def replace_block(text: str, start: str, end: str, replacement: str) -> str:
    si = text.find(start)
    ei = text.find(end)
    if text.count(start) != 1 or text.count(end) != 1 or ei < si:
        raise ValueError(f"missing or invalid marker pair: {start} ... {end}")
    return text[:si] + replacement + text[ei + len(end):]


def render_readme(readme_path: Path, cases: list[dict], replications: list[dict], counts: dict, meta: dict, lang: str) -> str:
    if not readme_path.is_file():
        raise ValueError(f"missing README: {readme_path.name}")
    text = readme_path.read_text(encoding="utf-8")
    text = replace_block(text, STATS_START, STATS_END, render_stats_block(counts, lang))
    text = replace_block(text, CATALOG_START, CATALOG_END, render_catalog_block(cases, replications, lang, meta=meta))
    text = replace_block(text, SECTIONS_START, SECTIONS_END, render_sections_block(cases, meta, lang))
    if lang == "ja":
        return re.sub(r"全\d+出力ファイルの SHA-256", f"全{counts['checksums']}出力ファイルの SHA-256", text)
    return re.sub(r"\d+ committed evidence SHA-256 checksums", f"{counts['checksums']} committed evidence SHA-256 checksums", text)


def sync_readmes(root: Path, check_only: bool) -> list[str]:
    cases = load_cases(root)
    replications = load_replications(root)
    meta = load_section_meta(root)
    counts = compute_counts(root, cases, replications, meta=meta)
    targets = ((root / "README.md", "ja"), (root / "README.en.md", "en"))
    updates = {}
    for path, lang in targets:
        updates[path] = render_readme(path, cases, replications, counts, meta, lang)

    rep_readme = root / "replications" / "README.md"
    if not rep_readme.is_file():
        raise ValueError("missing README: replications/README.md")
    updates[rep_readme] = replace_block(
        rep_readme.read_text(encoding="utf-8"), REPLICATIONS_START, REPLICATIONS_END,
        render_replications_table(replications),
    )

    stale: list[str] = []
    for path, updated in updates.items():
        if updated != path.read_text(encoding="utf-8"):
            if check_only:
                stale.append(path.relative_to(root).as_posix())
            else:
                path.write_text(updated, encoding="utf-8")
    return stale


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Update or verify auto-generated README tables and sections.")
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
