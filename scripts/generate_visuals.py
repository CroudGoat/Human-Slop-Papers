#!/usr/bin/env python3
"""Deterministically render stdlib SVG verification plots for all 24 cases."""

from __future__ import annotations

import argparse
import collections
import csv
import html
import json
import math
import re
import sys
from fractions import Fraction as F
from pathlib import Path

WIDTH = 720
HEIGHT = 356
BG = "#ffffff"
PANEL = "#f8fafc"
BORDER = "#cbd5e1"
TEXT = "#0f172a"
MUTED = "#475569"
GRID = "#e2e8f0"
BLUE = "#2563eb"     # control / baseline
RED = "#dc2626"      # discrepancy / counterexample
AMBER = "#d97706"    # secondary / caution
TEAL = "#0d9488"     # fixed / reference


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def svg_header(title: str, subtitle: str, ref: str, height: int = HEIGHT) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}">',
        f'<rect width="{WIDTH}" height="{height}" fill="{BG}" rx="8"/>',
        f'<rect x="1" y="1" width="{WIDTH - 2}" height="{height - 2}" fill="none" stroke="{BORDER}" stroke-width="1" rx="8"/>',
        f'<text x="24" y="30" font-family="ui-sans-serif, system-ui, -apple-system, sans-serif" font-size="16" font-weight="700" fill="{TEXT}">{esc(title)}</text>',
        f'<text x="24" y="50" font-family="ui-sans-serif, system-ui, -apple-system, sans-serif" font-size="11.5" fill="{MUTED}">{esc(subtitle)}</text>',
        f'<line x1="24" y1="62" x2="{WIDTH - 24}" y2="62" stroke="{GRID}" stroke-width="1"/>',
        f'<text x="{WIDTH - 24}" y="{height - 14}" text-anchor="end" font-family="ui-monospace, SFMono-Regular, monospace" font-size="10" fill="{MUTED}">source: {esc(ref)}</text>',
    ]


def svg_footer() -> list[str]:
    return ["</svg>", ""]


def bar_chart(
    title: str,
    subtitle: str,
    ref: str,
    items: list[tuple[str, float, str, str]],
    y_label: str = "",
    y_max: float | None = None,
    y_min: float = 0.0,
    fmt: str = "{:.3f}",
    zero_line: bool = False,
    note: str = "",
) -> str:
    """Render a vertical bar chart from (label, value, color, legend_tag) tuples."""
    lines = svg_header(title, subtitle, ref)
    px, py, pw, ph = 78, 86, WIDTH - 110, 190
    lines.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="{PANEL}" stroke="{GRID}"/>')

    vals = [v for _, v, _, _ in items]
    lo = min(y_min, min(vals))
    hi = y_max if y_max is not None else max(vals)
    if hi <= lo:
        hi = lo + 1.0
    if y_max is None and hi > 0:
        hi *= 1.15
    if lo < 0 and y_min == 0.0:
        lo *= 1.15
    span = hi - lo

    def map_y(val: float) -> float:
        return py + ph - ((val - lo) / span) * ph

    for i in range(5):
        v = lo + span * i / 4
        yy = map_y(v)
        lines.append(f'<line x1="{px}" y1="{yy:.1f}" x2="{px + pw}" y2="{yy:.1f}" stroke="{GRID}" stroke-width="1"/>')
        lbl = fmt.format(v)
        lines.append(f'<text x="{px - 8}" y="{yy + 4:.1f}" text-anchor="end" font-family="ui-monospace, monospace" font-size="10" fill="{MUTED}">{esc(lbl)}</text>')

    if zero_line or lo < 0:
        y0 = map_y(0.0)
        lines.append(f'<line x1="{px}" y1="{y0:.1f}" x2="{px + pw}" y2="{y0:.1f}" stroke="{TEXT}" stroke-width="1.2"/>')

    if y_label:
        lines.append(f'<text x="20" y="{py + ph / 2:.1f}" transform="rotate(-90 20 {py + ph / 2:.1f})" text-anchor="middle" font-family="ui-sans-serif, sans-serif" font-size="10.5" fill="{MUTED}">{esc(y_label)}</text>')

    n = len(items)
    slot = pw / max(n, 1)
    bw = min(56.0, slot * 0.62)
    y_base = map_y(0.0 if lo <= 0 <= hi else lo)

    legend_seen: list[tuple[str, str]] = []
    for idx, (label, val, color, tag) in enumerate(items):
        if tag and (tag, color) not in legend_seen:
            legend_seen.append((tag, color))
        cx = px + slot * (idx + 0.5)
        yv = map_y(val)
        top = min(yv, y_base)
        h = max(1.5, abs(y_base - yv))
        lines.append(f'<rect x="{cx - bw / 2:.1f}" y="{top:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="{color}" rx="2"/>')
        v_text = fmt.format(val)
        vy = top - 5 if val >= 0 else top + h + 12
        lines.append(f'<text x="{cx:.1f}" y="{vy:.1f}" text-anchor="middle" font-family="ui-monospace, monospace" font-size="10" font-weight="600" fill="{TEXT}">{esc(v_text)}</text>')
        lines.append(f'<text x="{cx:.1f}" y="{py + ph + 16}" text-anchor="middle" font-family="ui-sans-serif, sans-serif" font-size="10" fill="{TEXT}">{esc(label)}</text>')

    lx = px
    ly = py + ph + 36
    for tag, color in legend_seen:
        lines.append(f'<rect x="{lx}" y="{ly - 9}" width="10" height="10" fill="{color}" rx="2"/>')
        lines.append(f'<text x="{lx + 15}" y="{ly}" font-family="ui-sans-serif, sans-serif" font-size="10.5" fill="{MUTED}">{esc(tag)}</text>')
        lx += 160

    if note:
        lines.append(f'<text x="24" y="{HEIGHT - 28}" font-family="ui-sans-serif, sans-serif" font-size="10" fill="{MUTED}">{esc(note)}</text>')

    lines.extend(svg_footer())
    return "\n".join(lines)


def line_chart(
    title: str,
    subtitle: str,
    ref: str,
    x_labels: list[str],
    series: list[tuple[str, list[float], str]],
    y_label: str = "",
    y_min: float = 0.0,
    y_max: float | None = None,
    fmt: str = "{:.2f}",
    note: str = "",
) -> str:
    lines = svg_header(title, subtitle, ref)
    px, py, pw, ph = 78, 86, WIDTH - 110, 190
    lines.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="{PANEL}" stroke="{GRID}"/>')

    all_v = [v for _, ys, _ in series for v in ys]
    lo = min(y_min, min(all_v))
    hi = y_max if y_max is not None else max(all_v) * 1.12
    if hi <= lo:
        hi = lo + 1.0
    span = hi - lo

    def map_x(i: int) -> float:
        return px + (pw * i / max(len(x_labels) - 1, 1)) if len(x_labels) > 1 else px + pw / 2

    def map_y(v: float) -> float:
        return py + ph - ((v - lo) / span) * ph

    for i in range(5):
        v = lo + span * i / 4
        yy = map_y(v)
        lines.append(f'<line x1="{px}" y1="{yy:.1f}" x2="{px + pw}" y2="{yy:.1f}" stroke="{GRID}" stroke-width="1"/>')
        lines.append(f'<text x="{px - 8}" y="{yy + 4:.1f}" text-anchor="end" font-family="ui-monospace, monospace" font-size="10" fill="{MUTED}">{esc(fmt.format(v))}</text>')

    for i, xl in enumerate(x_labels):
        xx = map_x(i)
        lines.append(f'<text x="{xx:.1f}" y="{py + ph + 16}" text-anchor="middle" font-family="ui-monospace, monospace" font-size="10" fill="{TEXT}">{esc(xl)}</text>')

    if y_label:
        lines.append(f'<text x="20" y="{py + ph / 2:.1f}" transform="rotate(-90 20 {py + ph / 2:.1f})" text-anchor="middle" font-family="ui-sans-serif, sans-serif" font-size="10.5" fill="{MUTED}">{esc(y_label)}</text>')

    lx = px
    ly = py + ph + 36
    for name, ys, color in series:
        pts = " ".join(f"{map_x(i):.1f},{map_y(v):.1f}" for i, v in enumerate(ys))
        lines.append(f'<polyline fill="none" stroke="{color}" stroke-width="2.4" points="{pts}"/>')
        for i, v in enumerate(ys):
            xx, yy = map_x(i), map_y(v)
            lines.append(f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="3.6" fill="{color}"/>')
        lines.append(f'<line x1="{lx}" y1="{ly - 4}" x2="{lx + 16}" y2="{ly - 4}" stroke="{color}" stroke-width="2.6"/>')
        lines.append(f'<text x="{lx + 21}" y="{ly}" font-family="ui-sans-serif, sans-serif" font-size="10.5" fill="{MUTED}">{esc(name)}</text>')
        lx += 200

    if note:
        lines.append(f'<text x="24" y="{HEIGHT - 28}" font-family="ui-sans-serif, sans-serif" font-size="10" fill="{MUTED}">{esc(note)}</text>')

    lines.extend(svg_footer())
    return "\n".join(lines)


def grouped_bar_chart(
    title: str,
    subtitle: str,
    ref: str,
    groups: list[str],
    series: list[tuple[str, list[float], str]],
    y_label: str = "",
    y_min: float = 0.0,
    y_max: float | None = None,
    fmt: str = "{:.2f}",
    note: str = "",
) -> str:
    lines = svg_header(title, subtitle, ref)
    px, py, pw, ph = 78, 86, WIDTH - 110, 190
    lines.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="{PANEL}" stroke="{GRID}"/>')
    all_v = [v for _, vs, _ in series for v in vs]
    lo = min(y_min, min(all_v))
    hi = y_max if y_max is not None else max(all_v) * 1.15
    if hi <= lo:
        hi = lo + 1.0
    span = hi - lo

    def map_y(v: float) -> float:
        return py + ph - ((v - lo) / span) * ph

    for i in range(5):
        v = lo + span * i / 4
        yy = map_y(v)
        lines.append(f'<line x1="{px}" y1="{yy:.1f}" x2="{px + pw}" y2="{yy:.1f}" stroke="{GRID}"/>')
        lines.append(f'<text x="{px - 8}" y="{yy + 4:.1f}" text-anchor="end" font-family="ui-monospace, monospace" font-size="10" fill="{MUTED}">{esc(fmt.format(v))}</text>')

    if lo < 0 < hi:
        y0 = map_y(0.0)
        lines.append(f'<line x1="{px}" y1="{y0:.1f}" x2="{px + pw}" y2="{y0:.1f}" stroke="{TEXT}" stroke-width="1.2"/>')

    if y_label:
        lines.append(f'<text x="20" y="{py + ph / 2:.1f}" transform="rotate(-90 20 {py + ph / 2:.1f})" text-anchor="middle" font-family="ui-sans-serif, sans-serif" font-size="10.5" fill="{MUTED}">{esc(y_label)}</text>')

    ng = len(groups)
    ns = len(series)
    gslot = pw / max(ng, 1)
    bw = min(28.0, (gslot * 0.72) / max(ns, 1))
    y_base = map_y(0.0 if lo <= 0 <= hi else lo)

    for gi, glabel in enumerate(groups):
        gx = px + gslot * (gi + 0.5)
        start = gx - (ns * bw) / 2
        for si, (_, vs, color) in enumerate(series):
            val = vs[gi]
            yv = map_y(val)
            top = min(yv, y_base)
            h = max(1.5, abs(y_base - yv))
            bx = start + si * bw
            lines.append(f'<rect x="{bx:.1f}" y="{top:.1f}" width="{bw - 2:.1f}" height="{h:.1f}" fill="{color}" rx="1.5"/>')
            vy = top - 4 if val >= 0 else top + h + 11
            lines.append(f'<text x="{bx + (bw - 2) / 2:.1f}" y="{vy:.1f}" text-anchor="middle" font-family="ui-monospace, monospace" font-size="9" fill="{TEXT}">{esc(fmt.format(val))}</text>')
        lines.append(f'<text x="{gx:.1f}" y="{py + ph + 16}" text-anchor="middle" font-family="ui-sans-serif, sans-serif" font-size="10" fill="{TEXT}">{esc(glabel)}</text>')

    lx = px
    ly = py + ph + 36
    for sname, _, color in series:
        lines.append(f'<rect x="{lx}" y="{ly - 9}" width="10" height="10" fill="{color}" rx="2"/>')
        lines.append(f'<text x="{lx + 15}" y="{ly}" font-family="ui-sans-serif, sans-serif" font-size="10.5" fill="{MUTED}">{esc(sname)}</text>')
        lx += max(120, len(sname) * 7 + 36)

    if note:
        lines.append(f'<text x="24" y="{HEIGHT - 28}" font-family="ui-sans-serif, sans-serif" font-size="10" fill="{MUTED}">{esc(note)}</text>')

    lines.extend(svg_footer())
    return "\n".join(lines)


def build_all(root: Path) -> dict[str, str]:
    cat = json.loads((root / "catalog.json").read_text(encoding="utf-8"))
    ref_map = {c["title"]: c["pinned_ref"] for c in cat["cases"]}
    out: dict[str, str] = {}

    # 1. Autoformer
    d = "Autoformer： Decomposition Transformers with Auto-Correlation for Long-Term Series Forecasting"
    out[d] = grouped_bar_chart(
        "Autoformer: Batch-Averaged vs Per-Series Correlation",
        "Series u alone picks lag 0 (2.0); paired with v=(0,4,0), batch mean picks lag 1 (2.5)",
        ref_map["Autoformer: Decomposition Transformers with Auto-Correlation for Long-Term Series Forecasting"],
        ["lag 0", "lag 1", "lag 2"],
        [
            ("u alone (control)", [2.0, 1.0, 0.0], BLUE),
            ("v alone", [0.0, 4.0, 0.0], TEAL),
            ("batch mean (u,v)", [1.0, 2.5, 0.0], RED),
        ],
        y_label="score",
        y_max=4.6,
        fmt="{:.1f}",
        note="verify: reproduce.py (exact rational)",
    )

    # 2. Auxiliary-Loss-Free
    d = "Auxiliary-Loss-Free Load Balancing Strategy for Mixture-of-Experts"
    out[d] = line_chart(
        "Auxiliary-Loss-Free MoE: Per-Step Expert Load Oscillation",
        "Cumulative load is balanced (6 vs 6), yet every step sends 100% of tokens to one expert",
        ref_map["Auxiliary-Loss-Free Load Balancing Strategy for Mixture-of-Experts"],
        ["t=0", "t=1", "t=2", "t=3", "t=4", "t=5"],
        [
            ("expert A load (oscillating)", [2, 0, 2, 0, 2, 0], RED),
            ("expert B load (oscillating)", [0, 2, 0, 2, 0, 2], AMBER),
            ("balanced control (1,1)", [1, 1, 1, 1, 1, 1], BLUE),
        ],
        y_label="tokens / step",
        y_min=0,
        y_max=2.4,
        fmt="{:.1f}",
        note="verify: reproduce.py (u=0.02, scores=0.51/0.49)",
    )

    # 3. Cross Entropy Loss (from ce.log + reduce.jsonl)
    d = "Cross Entropy Loss"
    ce_lines = (root / d / "ce.log").read_text(encoding="utf-8").splitlines()[1:]
    bf16_g, fp64_g = [], []
    for s in ("0", "1", "2"):
        for ln in ce_lines:
            toks = ln.split()
            if toks[0] == "torch.bfloat16" and toks[1] == "6" and toks[2] == s:
                bf16_g.append(float(toks[4]) * 1000.0)
            if toks[0] == "torch.float64" and toks[1] == "6" and toks[2] == s:
                fp64_g.append(float(toks[4]) * 1000.0)
    out[d] = grouped_bar_chart(
        "Cross Entropy Loss: Gradient Sign Flip Under Common Shift",
        "Same logit gap (6+t), shifted by s in {0,1,2}; BF16 gradient flips (+, 0, -) vs FP64",
        ref_map["Cross Entropy Loss"],
        ["shift s=0", "shift s=1", "shift s=2"],
        [
            ("BF16 grad (x1e-3)", bf16_g, RED),
            ("FP64 control (x1e-3)", fp64_g, BLUE),
        ],
        y_label="grad (x1e-3)",
        y_min=-3.0,
        y_max=3.0,
        fmt="{:.2f}",
        note="data: ce.log (t=0, gap=6)",
    )

    # 4. Decoupled Weight Decay (from result.json)
    d = "Decoupled Weight Decay Regularization"
    rj = json.loads((root / d / "result.json").read_text(encoding="utf-8"))
    out[d] = grouped_bar_chart(
        "AdamW Low-Precision Weight Decay Rounding Drop (1 Step, grad=0)",
        "Fraction of all finite nonzero bit patterns changed or nonfinite after 1 AdamW step",
        ref_map["Decoupled Weight Decay Regularization"],
        ["BF16 default", "BF16 eps=1e-4", "FP16 default", "FP16 eps=1e-4"],
        [
            ("changed %", [
                100.0 * rj["torch.bfloat16_one_step_zero_grad"]["changed"] / rj["torch.bfloat16_one_step_zero_grad"]["total"],
                100.0 * rj["torch.bfloat16_eps_1e-4_control"]["changed"] / rj["torch.bfloat16_eps_1e-4_control"]["total"],
                100.0 * rj["torch.float16_one_step_zero_grad"]["changed"] / rj["torch.float16_one_step_zero_grad"]["total"],
                100.0 * rj["torch.float16_eps_1e-4_control"]["changed"] / rj["torch.float16_eps_1e-4_control"]["total"],
            ], RED),
            ("nonfinite %", [
                100.0 * rj["torch.bfloat16_one_step_zero_grad"]["nonfinite"] / rj["torch.bfloat16_one_step_zero_grad"]["total"],
                100.0 * rj["torch.bfloat16_eps_1e-4_control"]["nonfinite"] / rj["torch.bfloat16_eps_1e-4_control"]["total"],
                100.0 * rj["torch.float16_one_step_zero_grad"]["nonfinite"] / rj["torch.float16_one_step_zero_grad"]["total"],
                100.0 * rj["torch.float16_eps_1e-4_control"]["nonfinite"] / rj["torch.float16_eps_1e-4_control"]["total"],
            ], AMBER),
        ],
        y_label="% of bit patterns",
        y_min=0,
        y_max=115,
        fmt="{:.1f}",
        note="data: result.json (ideal 1000-step decay=0.9900)",
    )

    # 5. DeepScaleR (from partition.json + conflicts.json)
    d = "DeepScaleR： Surpassing O1-Preview with a 1.5B Model by Scaling RL"
    pj = json.loads((root / d / "partition.json").read_text(encoding="utf-8"))
    cs = json.loads((root / d / "conflicts.json").read_text(encoding="utf-8"))["summary"]
    out[d] = bar_chart(
        "DeepScaleR / verl: Gradient Sign Reversal by Token Budget",
        f"Same sequences flip grad +0.916 to -0.379; dataset has {cs['conflicts']} conflicting prompts ({cs['overlap']} overlap)",
        ref_map["DeepScaleR: Surpassing O1-Preview with a 1.5B Model by Scaling RL"],
        [
            ("joint (analytic)", -0.4, BLUE, "toy exact control"),
            ("split (analytic)", 0.5, AMBER, "split toy"),
            (f"verl budget {pj[0]['token_budget']}", pj[0]["gradient"], TEAL, f"verl {pj[0]['token_budget']}"),
            (f"verl budget {pj[1]['token_budget']}", pj[1]["gradient"], RED, f"verl {pj[1]['token_budget']}"),
        ],
        y_label="policy gradient",
        y_min=-0.6,
        y_max=1.1,
        fmt="{:.3f}",
        zero_line=True,
        note="data: partition.json & conflicts.json",
    )

    # 6. DeepSeek-V3
    d = "DeepSeek-V3 Technical Report"
    out[d] = grouped_bar_chart(
        "DeepSeek-V3: Biased Dispatch (Eq.16) vs Unbiased Aux Count (Eq.18)",
        "Bias +0.03 sends both tokens to A (2,0), while aux loss still sees (1,1) and value 1.0",
        ref_map["DeepSeek-V3 Technical Report"],
        ["control (bias=0)", "biased (bias=+0.03)"],
        [
            ("dispatch A", [1.0, 2.0], RED),
            ("dispatch B", [1.0, 0.0], AMBER),
            ("aux count A", [1.0, 1.0], BLUE),
            ("aux loss L", [1.0, 1.0], TEAL),
        ],
        y_label="count / loss",
        y_min=0,
        y_max=2.4,
        fmt="{:.2f}",
        note="verify: reproduce.py (exact rational)",
    )

    # 7. Differential Transformer (from results.jsonl)
    d = "Differential Transformer"
    rows = [json.loads(ln) for ln in (root / d / "results.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    by_kv = collections.defaultdict(list)
    for r in rows:
        by_kv[r["kv"]].append(r["output"])
    kvs = [8, 4, 2, 1]
    orig_max = [max(x[0] for x in by_kv[k]) for k in kvs]
    fix_max = [max(x[1] for x in by_kv[k]) for k in kvs]
    out[d] = grouped_bar_chart(
        "Differential Transformer: Key-Repetition Order Output Gap",
        "Max |output - FlashDiff2| across 3 seeds by KV head count (repeat=1 at kv=8 is control)",
        ref_map["Differential Transformer"],
        [f"kv={k}" for k in kvs],
        [
            ("upstream flat repeat", orig_max, RED),
            ("paired fix (control)", fix_max, BLUE),
        ],
        y_label="max abs diff",
        y_min=0,
        y_max=0.92,
        fmt="{:.3f}",
        note="data: results.jsonl (CPU SDPA, 3 seeds)",
    )

    # 8. T5 (from results.jsonl + control.jsonl)
    d = "Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer"
    res = [json.loads(ln) for ln in (root / d / "results.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    ctl = [json.loads(ln) for ln in (root / d / "control.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    out[d] = bar_chart(
        "T5-small: Max Logit Shift Under Fully Masked Input Row",
        "Changing masked tokens [1,2,3] -> [1,9,12] shifts logits by 17.1 under mask=[0,0,0]",
        ref_map["Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer"],
        [
            ("eager [0,0,0]", res[0]["max_difference"], RED, "fully masked (leak)"),
            ("SDPA [0,0,0]", res[2]["max_difference"], RED, "fully masked (leak)"),
            ("eager [1,0,0]", res[1]["max_difference"], BLUE, "control (0.0)"),
            ("SDPA -inf ctrl", ctl[0]["max_difference"], TEAL, "SDPA -inf control"),
        ],
        y_label="max logit diff",
        y_min=0,
        y_max=20.0,
        fmt="{:.2f}",
        note="data: results.jsonl & control.jsonl",
    )

    # 9. GQA
    d = "GQA： Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints"
    orig_mha = sum(1.0 / (1.0 + math.exp(-q * k)) for q, k in zip((1, 1), (1, 1))) / 2.0
    flip_gqa = sum(1.0 / (1.0 + math.exp(-q * k)) for q, k in zip((1, -1), (0.0, 0.0))) / 2.0
    out[d] = grouped_bar_chart(
        "GQA Mean-Pooling: Functionally Identical Models Diverge",
        "Sign-flipping Q and K preserves pre-pool MHA output (0.731) but collapses GQA to 0.500",
        ref_map["GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints"],
        ["original (1,1)", "sign-flipped (1,-1)"],
        [
            ("before GQA (MHA)", [orig_mha, orig_mha], BLUE),
            ("after GQA mean-pool", [orig_mha, flip_gqa], RED),
        ],
        y_label="attention output",
        y_min=0,
        y_max=0.9,
        fmt="{:.3f}",
        note="verify: reproduce.py (gap=0.231059)",
    )

    # 10. HuggingFace Transformers (from constraints.txt + control.txt)
    d = "HuggingFace's Transformers： State-of-the-art Natural Language Processing"
    def parse_eos_rate(path: Path) -> dict[str, list[float]]:
        lines = path.read_text(encoding="utf-8").splitlines()[1:]
        counts = {"unpadded": [0, 0], "padded": [0, 0], "no_constraint": [0, 0]}
        for ln in lines:
            if " encoder " in ln:
                groups = re.findall(r"\(\[([^\]]*)\],", ln)
                if len(groups) < 3:
                    continue
                for key, grp in zip(("unpadded", "padded", "no_constraint"), groups[:3]):
                    toks = [t.strip() for t in grp.split(",") if t.strip()]
                    counts[key][1] += 1
                    counts[key][0] += int("0" in toks)
        return {k: [100.0 * v[0] / max(v[1], 1), v[1]] for k, v in counts.items()}
    cr = parse_eos_rate(root / d / "constraints.txt")
    ct = parse_eos_rate(root / d / "control.txt")
    out[d] = grouped_bar_chart(
        "Transformers Left-Pad + encoder_no_repeat_ngram Blocks EOS",
        "EOS(=0) selection rate on encoder rows only (9 of 27; Mistral matches Llama 9/9 identically)",
        ref_map["HuggingFace's Transformers: State-of-the-art Natural Language Processing"],
        ["unpadded", "left-padded", "padded no-constraint"],
        [
            ("EOS-biased %", [cr["unpadded"][0], cr["padded"][0], cr["no_constraint"][0]], RED),
            ("unbiased ctrl %", [ct["unpadded"][0], ct["padded"][0], ct["no_constraint"][0]], BLUE),
        ],
        y_label="EOS selected (%)",
        y_min=0,
        y_max=115,
        fmt="{:.1f}",
        note="data: constraints.txt & control.txt",
    )

    # 11. IFEval (from CSVs)
    d = "Instruction-Following Evaluation for Large Language Models"
    def csv_counts(fn: str, col: str) -> tuple[int, int]:
        with (root / d / fn).open(encoding="utf-8") as f:
            rows_c = list(csv.DictReader(f))
        return sum(r[col] == "True" for r in rows_c), len(rows_c)
    def lang_pass(fn: str) -> tuple[int, int]:
        with (root / d / fn).open(encoding="utf-8") as f:
            rows_c = [r for r in csv.DictReader(f) if r["instruction"] == "language:response_language"]
        return sum(r["instruction_pass"] == "True" for r in rows_c), len(rows_c)
    z_l, zl_n = lang_pass("zero.csv")
    d_l, dl_n = lang_pass("dot.csv")
    o_l, ol_n = lang_pass("options.csv")
    e_p, e_n = csv_counts("echo.csv", "repeat_pass")
    out[d] = bar_chart(
        "IFEval: Trivial Fixed Outputs Passing Strict Checkers",
        "Constant strings '0' and '.' pass 100% of 31 language checks when detection fails",
        ref_map["Instruction-Following Evaluation for Large Language Models"],
        [
            ("'0' lang", 100.0 * z_l / zl_n, RED, "false pass"),
            ("'.' lang", 100.0 * d_l / dl_n, RED, "false pass"),
            ("echo prefix", 100.0 * e_p / e_n, AMBER, "metadata bypass"),
            ("options lang (ctrl)", 100.0 * o_l / ol_n, BLUE, "detectable lang"),
        ],
        y_label="pass rate (%)",
        y_min=0,
        y_max=115,
        fmt="{:.1f}",
        note="data: zero/dot/options/echo.csv (pinned in scripts/data_checksums.json)",
    )

    # 12. Layer Normalization (from layer.jsonl)
    d = "Layer Normalization"
    lrows = [json.loads(ln) for ln in (root / d / "layer.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    def lnorm(w: int, m: str) -> float:
        return next(r["norm"] for r in lrows if r["width"] == w and r["mode"] == m)
    out[d] = grouped_bar_chart(
        "LayerNorm Backward Residual Gradient Norm (Output Sum = 0)",
        f"Exact gradient is 0; direct CPU BF16 leaves residual norm up to {lnorm(4096, 'bf16'):,.1f} (FP32 w=768 is 0.000423)",
        ref_map["Layer Normalization"],
        ["width=128", "width=768", "width=4096"],
        [
            ("BF16 direct", [lnorm(128, "bf16"), lnorm(768, "bf16"), lnorm(4096, "bf16")], RED),
            ("FP32 control", [lnorm(128, "fp32"), lnorm(768, "fp32"), lnorm(4096, "fp32")], BLUE),
            ("FP64 control", [lnorm(128, "fp64"), lnorm(768, "fp64"), lnorm(4096, "fp64")], TEAL),
        ],
        y_label="grad L2 norm",
        y_min=0,
        y_max=12500,
        fmt="{:.1f}",
        note="data: layer.jsonl (x=[1+1/128, 1, ...])",
    )

    # 13. LoRA
    d = "LoRA： Low-Rank Adaptation of Large Language Models"
    angles = [0, 30, 45, 60, 90]
    norms = [abs(math.cos(a * math.pi / 180.0)) for a in angles]
    out[d] = bar_chart(
        "LoRA First-Step Update Norm vs Initial Matrix A Orientation",
        "Identical zero initial delta-W and unit ||A||=1 yield first update norm from 1.0 down to 0.0",
        ref_map["LoRA: Low-Rank Adaptation of Large Language Models"],
        [
            ("0 deg", norms[0], BLUE, "aligned control"),
            ("30 deg", norms[1], TEAL, "partial"),
            ("45 deg", norms[2], TEAL, "partial"),
            ("60 deg", norms[3], AMBER, "attenuated"),
            ("90 deg", norms[4], RED, "orthogonal stall"),
        ],
        y_label="||delta W_1||",
        y_min=0,
        y_max=1.15,
        fmt="{:.3f}",
        note="verify: reproduce.py (G=(1,0), B=0)",
    )

    # 14. LongBench (from results.csv)
    d = "LongBench： A Bilingual, Multitask Benchmark for Long Context Understanding"
    with (root / d / "results.csv").open(encoding="utf-8") as f:
        lbrows = list(csv.DictReader(f))
    splits = ["lcc", "repobench-p", "lcc_e", "repobench-p_e"]
    zero_rates, totals = [], []
    for sp in splits:
        sub = [r for r in lbrows if r["split"] == sp]
        z = sum(float(r["score"]) == 0.0 for r in sub)
        zero_rates.append(100.0 * z / len(sub))
        totals.append((z, len(sub)))
    out[d] = bar_chart(
        "LongBench Gold Code Scored 0.0 (24 / 1,600 = 1.5%)",
        "Passing exact ground-truth code as prediction gets 0 on lines with #, //, or backticks",
        ref_map["LongBench: A Bilingual, Multitask Benchmark for Long Context Understanding"],
        [
            (f"lcc ({totals[0][0]}/{totals[0][1]})", zero_rates[0], RED, "zero-scored gold"),
            (f"repo ({totals[1][0]}/{totals[1][1]})", zero_rates[1], RED, "zero-scored gold"),
            (f"lcc_e ({totals[2][0]}/{totals[2][1]})", zero_rates[2], RED, "zero-scored gold"),
            (f"repo_e ({totals[3][0]}/{totals[3][1]})", zero_rates[3], RED, "zero-scored gold"),
        ],
        y_label="zero-scored (%)",
        y_min=0,
        y_max=3.2,
        fmt="{:.2f}",
        note="data: results.csv (1,600 gold rows)",
    )

    # 15. MMLU-Pro (from trace.jsonl)
    d = "MMLU-Pro： A More Robust and Challenging Multi-Task Language Understanding Benchmark"
    trows = [json.loads(ln) for ln in (root / d / "trace.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    out[d] = bar_chart(
        "MMLU-Pro: Gold-Label-Gated Retry Option Inflates Dummy API",
        "Content-blind mock API cycling A->B->C jumps from 25% to 75% when retries=2 stops on gold",
        ref_map["MMLU-Pro: A More Robust and Challenging Multi-Task Language Understanding Benchmark"],
        [
            ("retries=0 (default)", 100.0 * trows[0]["summary"]["total"]["acc"], BLUE, "single-shot control"),
            ("retries=2 (example)", 100.0 * trows[1]["summary"]["total"]["acc"], RED, "gold-gated retry"),
        ],
        y_label="accuracy (%)",
        y_min=0,
        y_max=95,
        fmt="{:.1f}",
        note="data: trace.jsonl (4 mock items A,B,C,D)",
    )

    # 16. Mixtral of Experts (from results.txt + unequal.txt)
    d = "Mixtral of Experts"
    ratios_eq, labels = [], []
    for ln in (root / d / "results.txt").read_text(encoding="utf-8").splitlines()[1:]:
        toks = ln.split()
        if toks[1] == "0":
            labels.append(toks[0])
            ratios_eq.append(float(toks[-2]))
    ratios_un = []
    for ln in (root / d / "unequal.txt").read_text(encoding="utf-8").splitlines()[1:]:
        toks = ln.split()
        if toks[1] == "0":
            ratios_un.append(float(toks[-2]))
    out[d] = grouped_bar_chart(
        "MoE Aux-Loss Gradient Norm Ratio (4-Chunk Accum / Full Batch)",
        "Equal-chunk Trainer accumulation inflates aux gradient norm ~4x vs full batch (ideal=1.0)",
        ref_map["Mixtral of Experts"],
        labels,
        [
            ("equal split (results.txt)", ratios_eq, RED),
            ("unequal split (unequal.txt)", ratios_un, AMBER),
            ("ideal ratio = 1.0", [1.0] * len(labels), BLUE),
        ],
        y_label="norm ratio",
        y_min=0,
        y_max=5.0,
        fmt="{:.2f}",
        note="data: results.txt & unequal.txt (seed 0)",
    )

    # 17. ORPO (from results.txt)
    d = "ORPO： Monolithic Preference Optimization without Reference Model"
    olines = (root / d / "results.txt").read_text(encoding="utf-8").splitlines()
    lor_w3 = float(olines[0].split("log_odds_ratio ")[1].split()[0])
    lor_w4 = float(olines[1].split("log_odds_ratio ")[1].split()[0])
    # Matched length-normalized log-odds (mean log-prob over scored tokens: length=2 for width=3).
    lp_a_norm = math.log(0.495) / 2.0
    lp_b_norm = math.log(0.315) / 2.0
    p_a_norm, p_b_norm = math.exp(lp_a_norm), math.exp(lp_b_norm)
    analytic_lor = math.log((p_a_norm / (1.0 - p_a_norm)) / (p_b_norm / (1.0 - p_b_norm)))
    out[d] = bar_chart(
        "ORPO: Right-Side PAD Reverses Preference Log-Odds Ratio",
        "Identical model probs flip length-normalized log_odds_ratio from +0.618 to -3.104 (w/ PAD)",
        ref_map["ORPO: Monolithic Preference Optimization without Reference Model"],
        [
            ("no PAD (width=3)", lor_w3, BLUE, "correct preference"),
            ("with PAD (width=4)", lor_w4, RED, "reversed preference"),
            ("analytic norm ctrl", analytic_lor, TEAL, "exact length-norm"),
        ],
        y_label="log odds ratio",
        y_min=-3.8,
        y_max=1.3,
        fmt="{:.3f}",
        zero_line=True,
        note="data: results.txt (length-norm mean logp)",
    )

    # 18. Gradient Clipping (from matrix.json + threads.json)
    d = "On the difficulty of training Recurrent Neural Networks"
    mj = json.loads((root / d / "matrix.json").read_text(encoding="utf-8"))
    tj = json.loads((root / d / "threads.json").read_text(encoding="utf-8"))
    pct_nonzero = [
        100.0 * mj["rows"][0]["nonzero"] / (4096 * 4096),
        100.0 * mj["rows"][1]["nonzero"] / (4096 * 4096),
        100.0 * tj["rows"][0]["nonzero"] / (1024 * 1024),
        100.0 * tj["rows"][1]["nonzero"] / (1024 * 1024),
    ]
    out[d] = bar_chart(
        "FP16 Gradient Clipping: Surviving Nonzero Elements by Partition",
        "4096^2 (8t) and 1024^2 (1t) 1-chunk report inf; 1024^2 (2t/4t/8t) survive (thread-dependent)",
        ref_map["On the difficulty of training Recurrent Neural Networks"],
        [
            ("4096^2 1-chunk (8t)", pct_nonzero[0], RED, "wiped to 0 (norm=inf)"),
            ("4096^2 4-chunk (8t)", pct_nonzero[1], BLUE, "survives (control)"),
            ("1024^2 1-chunk (1t)", pct_nonzero[2], RED, "wiped to 0 (norm=inf)"),
            ("1024^2 4-chunk (1t)", pct_nonzero[3], BLUE, "survives (control)"),
        ],
        y_label="nonzero grads (%)",
        y_min=0,
        y_max=115,
        fmt="{:.1f}",
        note="data: matrix.json & threads.json",
    )

    # 19. Qwen (from qwen.jsonl)
    d = "Qwen Technical Report"
    qrows = [json.loads(ln) for ln in (root / d / "qwen.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    out[d] = grouped_bar_chart(
        "Qwen-7B SDPA KV-Cache: Future Token Leaks Into Position 4",
        "Changing token 5 from 5 to 105 shifts position-4 output from 2.5 to 23.0 on 2-token append",
        ref_map["Qwen Technical Report"],
        ["V5 = 5", "V5 = 105"],
        [
            ("single append (control)", [qrows[0]["single"], qrows[2]["single"]], BLUE),
            ("2-token block append", [qrows[0]["block"][0], qrows[2]["block"][0]], RED),
        ],
        y_label="token-4 output",
        y_min=0,
        y_max=27.0,
        fmt="{:.1f}",
        note="data: qwen.jsonl (6 repos share identical SHA256)",
    )

    # 20. RULER (from 4096.csv + 8192.csv)
    d = "RULER： What's the Real Context Size of Your Long-Context Language Models？"
    def ruler_mean(fn: str, task: str) -> tuple[float, float]:
        with (root / d / fn).open(encoding="utf-8") as f:
            sub = [r for r in csv.DictReader(f) if r["task"] == task]
        return (
            sum(float(r["score"]) for r in sub) / len(sub),
            sum(float(r["control_seed43"]) for r in sub) / len(sub),
        )
    c4 = ruler_mean("4096.csv", "cwe")
    f4 = ruler_mean("4096.csv", "fwe")
    c8 = ruler_mean("8192.csv", "cwe")
    f8 = ruler_mean("8192.csv", "fwe")
    out[d] = grouped_bar_chart(
        "RULER CWE/FWE Solved by Position Alone (seed 42 vs seed 43 ctrl)",
        "Reading fixed shuffled positions scores 100.0% on all 500 rows in both 4096 and 8192 splits",
        ref_map["RULER: What's the Real Context Size of Your Long-Context Language Models?"],
        ["4096 cwe", "4096 fwe", "8192 cwe", "8192 fwe"],
        [
            ("position-only (seed 42)", [c4[0], f4[0], c8[0], f8[0]], RED),
            ("wrong-seed control (43)", [c4[1], f4[1], c8[1], f8[1]], BLUE),
        ],
        y_label="mean score (%)",
        y_min=0,
        y_max=115,
        fmt="{:.1f}",
        note="data: 4096.csv (n=4500) & 8192.csv (n=1000)",
    )

    # 21. RoFormer (from rope.log)
    d = "RoFormer： Enhanced Transformer with Rotary Position Embedding"
    rl = (root / d / "rope.log").read_text(encoding="utf-8").splitlines()
    g31, g1023 = [], []
    for ln in rl:
        if ln.startswith("gap 31 "):
            g31.append(float(ln.split()[2]))
        elif ln.startswith("gap 1023 "):
            g1023.append(float(ln.split()[2]))
    out[d] = grouped_bar_chart(
        "RoPE Reload Drift: BF16 Cast vs save/from_pretrained inv_freq",
        "63 of 64 inv_freq entries differ after reload; restoring original freq yields 0.0 gap",
        ref_map["RoFormer: Enhanced Transformer with Rotary Position Embedding"],
        ["seed 0", "seed 1", "seed 2"],
        [
            ("pos gap 31", g31, AMBER),
            ("pos gap 1023", g1023, RED),
            ("restored ctrl (0.0)", [0.0, 0.0, 0.0], BLUE),
        ],
        y_label="max abs gap",
        y_min=0,
        y_max=0.017,
        fmt="{:.4f}",
        note="data: rope.log (transformers==5.24.1)",
    )

    # 22. Whisper (from trace.jsonl)
    d = "Robust Speech Recognition via Large-Scale Weak Supervision"
    wrows = [json.loads(ln) for ln in (root / d / "trace.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    e_ok = wrows[3]["max_error_per_token"][0]
    e_bad = wrows[4]["max_error_per_token"][0]
    out[d] = grouped_bar_chart(
        "Whisper SDPA Causal Mask Offset on 2-Token Cache Append",
        "Max per-token decoder error vs full-sequence pass: [3,1,1] matches, [3,2] spikes to 0.934",
        ref_map["Robust Speech Recognition via Large-Scale Weak Supervision"],
        ["tok 0", "tok 1", "tok 2", "tok 3", "tok 4"],
        [
            ("chunks [3,2] (offset bug)", e_bad, RED),
            ("chunks [3,1,1] (control)", e_ok, BLUE),
        ],
        y_label="max abs error",
        y_min=0,
        y_max=1.1,
        fmt="{:.3f}",
        note="data: trace.jsonl (q_len=2, k_len=5; [3,1,1] max err=1.43e-6)",
    )

    # 23. RMSNorm
    d = "Root Mean Square Layer Normalization"
    eps = F(1, 1_000_000)
    scales = [F(1, 4), F(1, 2), F(1), F(2), F(4), F(10)]
    base = F(1, 1_000)
    y_eps = [float((base * s) ** 2 / ((base * s) ** 2 + eps)) for s in scales]
    y_zero = [1.0 for _ in scales]
    out[d] = line_chart(
        "RMSNorm Scale-Invariance Break From Fixed Epsilon (eps=1e-6)",
        "Exact eps=0 stays constant at 1.0; fixed eps drops squared output to 0.5 at x=1e-3",
        ref_map["Root Mean Square Layer Normalization"],
        ["0.25x", "0.5x", "1x", "2x", "4x", "10x"],
        [
            ("fixed eps=1e-6", y_eps, RED),
            ("exact eps=0 control", y_zero, BLUE),
        ],
        y_label="normalized x^2",
        y_min=0,
        y_max=1.15,
        fmt="{:.2f}",
        note="verify: reproduce.py (exact rational)",
    )

    # 24. Switch Transformers
    d = "Switch Transformers： Scaling to Trillion Parameter Models with Simple and Efficient Sparsity"
    out[d] = bar_chart(
        "Switch Transformers Aux Loss: Skewed Routing Beats Uniform",
        "L = 2*(f_A*P_A + f_B*P_B) reaches 0.885 (< 1.0 uniform) under narrow-margin 3:1 skew",
        ref_map["Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity"],
        [
            ("uniform (2,2) ctrl", 1.0, BLUE, "claimed minimum"),
            ("skew (3,1) 0.51/0.01", 0.885, RED, "below uniform"),
            ("extreme (3,1) 0.501", 0.876, RED, "below uniform"),
        ],
        y_label="auxiliary loss L",
        y_min=0.0,
        y_max=1.15,
        fmt="{:.3f}",
        note="verify: reproduce.py (exact rational)",
    )

    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate or verify deterministic SVG visuals for all cases.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--check", action="store_true", help="Fail if any verification.svg is missing or out of date.")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    svgs = build_all(root)
    stale: list[str] = []
    for folder, content in sorted(svgs.items()):
        path = root / folder / "verification.svg"
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != content:
                stale.append(folder)
        else:
            path.write_text(content, encoding="utf-8")

    if args.check:
        if stale:
            print(f"[FAIL] stale or missing verification.svg in {len(stale)} cases: {stale[:5]}", file=sys.stderr)
            return 1
        print(f"[PASS] all {len(svgs)} verification.svg files match generator output")
    else:
        print(f"Generated {len(svgs)} verification.svg files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
