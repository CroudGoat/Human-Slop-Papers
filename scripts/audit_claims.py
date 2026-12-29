#!/usr/bin/env python3
"""Independent mechanical audit of committed data checksums, numeric claims, and cross-label identities."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import sys
from fractions import Fraction as F
from pathlib import Path

DATA_SUFFIXES = frozenset({".json", ".jsonl", ".csv", ".log", ".txt"})
SKIP_FILES = frozenset({"catalog.json", "llms.txt", "case.json"})
SKIP_DIRS = frozenset({".agents", ".git", "__pycache__", "findings", "schema", "scripts", "tests", "templates"})
CHECKSUM_FILE = Path("scripts/data_checksums.json")


def collect_evidence_files(root: Path) -> list[Path]:
    """Return sorted relative paths of all committed numeric/log evidence files."""
    files: list[Path] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if rel.parts[0] in SKIP_DIRS:
            continue
        if path.suffix.lower() not in DATA_SUFFIXES:
            continue
        if path.name in SKIP_FILES:
            continue
        files.append(path)
    return files


def compute_checksums(root: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for path in collect_evidence_files(root):
        rel = path.relative_to(root).as_posix()
        out[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    return out


def verify_checksums(root: Path, errors: list[str]) -> int:
    manifest_path = root / CHECKSUM_FILE
    if not manifest_path.is_file():
        errors.append(f"missing checksum manifest: {CHECKSUM_FILE}")
        return 0
    expected: dict[str, str] = json.loads(manifest_path.read_text(encoding="utf-8"))
    actual = compute_checksums(root)
    if set(actual.keys()) != set(expected.keys()):
        missing = sorted(set(expected.keys()) - set(actual.keys()))
        added = sorted(set(actual.keys()) - set(expected.keys()))
        if missing:
            errors.append(f"checksum manifest missing files on disk: {missing[:5]}")
        if added:
            errors.append(f"untracked evidence files not in {CHECKSUM_FILE}: {added[:5]}")
    for rel, exp_hash in sorted(expected.items()):
        act_hash = actual.get(rel)
        if act_hash is not None and act_hash != exp_hash:
            errors.append(f"SHA-256 mismatch for {rel}: expected {exp_hash[:12]} got {act_hash[:12]}")
    return len(expected)


def check_hf_cross_label_identity(root: Path, errors: list[str]) -> None:
    """Explicitly assert the known Mistral==Llama 9/9 identity and Qwen2!=Llama 0/9."""
    hf = root / "HuggingFace's Transformers： State-of-the-art Natural Language Processing"
    for fn in ("constraints.txt", "control.txt"):
        lines = (hf / fn).read_text(encoding="utf-8").splitlines()[1:]
        assert_cond(len(lines) == 27, f"HF {fn}: expected 27 rows, got {len(lines)}", errors)
        by_key: dict[tuple[str, str, str], str] = {}
        for ln in lines:
            model, seed, constraint, rest = ln.split(" ", 3)
            by_key[(model, seed, constraint)] = rest
        ml_same = sum(
            by_key[("Mistral", s, c)] == by_key[("Llama", s, c)]
            for s in ("0", "1", "2")
            for c in ("encoder", "badwords", "no_repeat")
        )
        ql_same = sum(
            by_key[("Qwen2", s, c)] == by_key[("Llama", s, c)]
            for s in ("0", "1", "2")
            for c in ("encoder", "badwords", "no_repeat")
        )
        assert_cond(ml_same == 9, f"HF {fn}: expected documented Mistral==Llama 9/9, got {ml_same}/9", errors)
        assert_cond(ql_same == 0, f"HF {fn}: unexpected Qwen2==Llama match ({ql_same}/9)", errors)


def assert_cond(cond: bool, msg: str, errors: list[str]) -> None:
    if not cond:
        errors.append(msg)


def verify_all_claims(root: Path) -> list[str]:
    """Verify exact numeric assertions across all 24 cases against committed raw files."""
    errors: list[str] = []

    # 1. Autoformer
    t = (root / "Autoformer： Decomposition Transformers with Auto-Correlation for Long-Term Series Forecasting/expected.txt").read_text(encoding="utf-8")
    assert_cond("batch_u_v lag=1" in t and "control_homog_u_u lag=0" in t, "Autoformer expected.txt mismatch", errors)

    # 2. Auxiliary-Loss-Free (all 6 steps logged)
    t = (root / "Auxiliary-Loss-Free Load Balancing Strategy for Mixture-of-Experts/expected.txt").read_text(encoding="utf-8")
    assert_cond(all(f"step={i} " in t for i in range(6)), "Aux-Loss-Free must print all 6 steps", errors)
    assert_cond("cumulative_osc=(6,6)" in t and "max_vio=0.5" in t and "max_vio=0.0" in t, "Aux-Loss-Free metrics mismatch", errors)

    # 3. Cross Entropy Loss
    ce_lines = (root / "Cross Entropy Loss/ce.log").read_text(encoding="utf-8").splitlines()[1:]
    bf_g = {toks[2]: float(toks[4]) for ln in ce_lines for toks in [ln.split()] if toks[0] == "torch.bfloat16" and toks[1] == "6"}
    f64_g = {toks[2]: float(toks[4]) for ln in ce_lines for toks in [ln.split()] if toks[0] == "torch.float64" and toks[1] == "6"}
    assert_cond(bf_g["0"] > 0 and bf_g["1"] == 0.0 and bf_g["2"] < 0, f"Cross Entropy BF16 flip failed: {bf_g}", errors)
    assert_cond(all(v < 0 for v in f64_g.values()), f"Cross Entropy FP64 control failed: {f64_g}", errors)
    red = [json.loads(ln) for ln in (root / "Cross Entropy Loss/reduce.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    r65520 = [r for r in red if r["n"] == 65520 and r["classes"] == 2 and not r["cast"]]
    assert_cond(len(r65520) == 1 and r65520[0]["nonzero"] == 0, "Cross Entropy FP16 65520 zeroing missing", errors)

    # 4. Decoupled Weight Decay (AdamW)
    aw = json.loads((root / "Decoupled Weight Decay Regularization/result.json").read_text(encoding="utf-8"))
    assert_cond(aw["torch.bfloat16_one_step_zero_grad"]["total"] == 65278 and aw["torch.bfloat16_one_step_zero_grad"]["changed"] == 0, "AdamW BF16 mismatch", errors)
    assert_cond(aw["torch.float16_one_step_zero_grad"]["nonfinite"] == 63486 and aw["torch.float16_eps_1e-4_control"]["nonfinite"] == 0, "AdamW FP16 mismatch", errors)

    # 5. DeepScaleR
    ds = json.loads((root / "DeepScaleR： Surpassing O1-Preview with a 1.5B Model by Scaling RL/conflicts.json").read_text(encoding="utf-8"))["summary"]
    assert_cond(ds["conflicts"] == 94 and ds["lower_bound"] == 146 and ds["overlap"] == 1, f"DeepScaleR summary mismatch: {ds}", errors)
    pj = json.loads((root / "DeepScaleR： Surpassing O1-Preview with a 1.5B Model by Scaling RL/partition.json").read_text(encoding="utf-8"))
    assert_cond(pj[0]["gradient"] > 0 and pj[1]["gradient"] < 0, "DeepScaleR partition sign flip missing", errors)

    # 6. DeepSeek-V3
    t = (root / "DeepSeek-V3 Technical Report/expected.txt").read_text(encoding="utf-8")
    assert_cond("dispatch=(2, 0)" in t and "aux_count=(1, 1)" in t and "aux_loss=1.000" in t, "DeepSeek-V3 expected.txt mismatch", errors)

    # 7. Differential Transformer (strict max checks across all 12 rows)
    dt = [json.loads(ln) for ln in (root / "Differential Transformer/results.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert_cond(len(dt) == 12, f"DiffAttn expected 12 rows, got {len(dt)}", errors)
    max_out = max(r["output"][0] for r in dt)
    max_grad = max(r["gradient"][0] for r in dt)
    max_fix = max(r["output"][1] for r in dt)
    assert_cond(abs(max_out - 0.7696846723556519) < 1e-9, f"DiffAttn max_out mismatch: {max_out}", errors)
    assert_cond(abs(max_grad - 15.40609073638916) < 1e-9, f"DiffAttn max_grad mismatch: {max_grad}", errors)
    assert_cond(max_fix <= 4.8e-7, f"DiffAttn fix control exceeded: {max_fix}", errors)

    # 8. T5
    t5 = [json.loads(ln) for ln in (root / "Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer/results.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    t5c = [json.loads(ln) for ln in (root / "Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer/control.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert_cond(t5[0]["max_difference"] > 17.1 and t5[2]["max_difference"] > 17.1, "T5 leak magnitude mismatch", errors)
    assert_cond(t5[1]["max_difference"] == 0.0 and t5c[0]["max_difference"] == 0.0, "T5 controls nonzero", errors)

    # 9. GQA
    t = (root / "GQA： Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints/expected.txt").read_text(encoding="utf-8")
    assert_cond("mha=0.731059 gqa=0.500000" in t, "GQA expected.txt mismatch", errors)

    # 10. HF Transformers (explicit cross-label identity assertion)
    check_hf_cross_label_identity(root, errors)

    # 11. IFEval
    ife = root / "Instruction-Following Evaluation for Large Language Models"
    for fn, exp_lang, exp_prompt, exp_inst in (
        ("zero.csv", 31, 96, 239),
        ("dot.csv", 31, 81, 222),
        ("options.csv", 0, 66, 198),
    ):
        with (ife / fn).open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        lang_ok = sum(r["instruction_pass"] == "True" for r in rows if r["instruction"] == "language:response_language")
        inst_ok = sum(r["instruction_pass"] == "True" for r in rows)
        seen_prompts = {}
        for r in rows:
            seen_prompts[r["key"]] = r["prompt_pass"] == "True"
        prompt_ok = sum(seen_prompts.values())
        assert_cond(len(rows) == 834 and len(seen_prompts) == 541, f"IFEval {fn} row/prompt count mismatch", errors)
        assert_cond(lang_ok == exp_lang and prompt_ok == exp_prompt and inst_ok == exp_inst, f"IFEval {fn} totals mismatch: {(lang_ok, prompt_ok, inst_ok)}", errors)
    with (ife / "echo.csv").open(encoding="utf-8") as f:
        erows = list(csv.DictReader(f))
    assert_cond(len(erows) == 41 and sum(r["repeat_pass"] == "True" for r in erows) == 41, "IFEval echo mismatch", errors)
    sums_lines = (ife / "SHA256SUMS").read_text(encoding="utf-8").strip().splitlines()
    assert_cond(len(sums_lines) == 6 and not any(x in (ife / "SHA256SUMS").read_text(encoding="utf-8") for x in ("zero.csv", "dot.csv", "audit.txt")), "IFEval SHA256SUMS assumption changed", errors)

    # 12. Layer Normalization (strict FP32 w=768 bound <= 0.00043)
    ln_rows = [json.loads(ln) for ln in (root / "Layer Normalization/layer.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert_cond(len(ln_rows) == 15, f"LayerNorm expected 15 rows, got {len(ln_rows)}", errors)
    ln_map = {(r["width"], r["mode"]): r["norm"] for r in ln_rows}
    assert_cond(ln_map[(128, "bf16")] == 1920.0 and abs(ln_map[(4096, "bf16")] - 10861.16015625) < 1e-6, "LayerNorm BF16 norm mismatch", errors)
    assert_cond(0.0 < ln_map[(768, "fp32")] <= 0.00043, f"LayerNorm FP32 w=768 out of bound: {ln_map[(768, 'fp32')]}", errors)

    # 13. LoRA
    t = (root / "LoRA： Low-Rank Adaptation of Large Language Models/expected.txt").read_text(encoding="utf-8")
    assert_cond("angle= 0" in t and "norm=1.0000" in t and "angle=90" in t and "norm=0.0000" in t, "LoRA expected.txt mismatch", errors)

    # 14. LongBench
    with (root / "LongBench： A Bilingual, Multitask Benchmark for Long Context Understanding/results.csv").open(encoding="utf-8") as f:
        lb = list(csv.DictReader(f))
    assert_cond(len(lb) == 1600, f"LongBench expected 1600 rows, got {len(lb)}", errors)
    zeros = sum(float(r["score"]) == 0.0 for r in lb)
    assert_cond(zeros == 24, f"LongBench expected 24 zeros, got {zeros}", errors)

    # 15. MMLU-Pro
    mp = [json.loads(ln) for ln in (root / "MMLU-Pro： A More Robust and Challenging Multi-Task Language Understanding Benchmark/trace.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert_cond(mp[0]["summary"]["total"]["acc"] == 0.25 and mp[1]["summary"]["total"]["acc"] == 0.75, "MMLU-Pro acc mismatch", errors)

    # 16. Mixtral (verify native.jsonl has 8 rows / 2 archs, results/unequal have 12 rows / 4 archs)
    mxn = [json.loads(ln) for ln in (root / "Mixtral of Experts/native.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert_cond(len(mxn) == 8 and {r["name"] for r in mxn} == {"mixtral", "qwen"}, "Mixtral native.jsonl mismatch", errors)
    for fn in ("results.txt", "unequal.txt"):
        mlines = (root / "Mixtral of Experts" / fn).read_text(encoding="utf-8").splitlines()[1:]
        assert_cond(len(mlines) == 12, f"Mixtral {fn} expected 12 rows, got {len(mlines)}", errors)
        ratios = [float(ln.split()[-2]) for ln in mlines]
        assert_cond(all(3.99 <= r <= 4.01 for r in ratios), f"Mixtral {fn} ratios outside ~4.0: {ratios}", errors)

    # 17. ORPO (verify matched length-normalized formula matches results.txt)
    olines = (root / "ORPO： Monolithic Preference Optimization without Reference Model/results.txt").read_text(encoding="utf-8").splitlines()
    lor_w3 = float(olines[0].split("log_odds_ratio ")[1].split()[0])
    lor_w4 = float(olines[1].split("log_odds_ratio ")[1].split()[0])
    p_a_n, p_b_n = math.exp(math.log(0.495) / 2.0), math.exp(math.log(0.315) / 2.0)
    analytic_w3 = math.log((p_a_n / (1.0 - p_a_n)) / (p_b_n / (1.0 - p_b_n)))
    assert_cond(abs(lor_w3 - analytic_w3) < 1e-9, f"ORPO width=3 mismatch: {lor_w3} vs {analytic_w3}", errors)
    assert_cond(lor_w3 > 0 and lor_w4 < 0, "ORPO sign flip missing", errors)

    # 18. Gradient Clipping (verify thread-dependence for 1024^2)
    mj = json.loads((root / "On the difficulty of training Recurrent Neural Networks/matrix.json").read_text(encoding="utf-8"))
    tj = json.loads((root / "On the difficulty of training Recurrent Neural Networks/threads.json").read_text(encoding="utf-8"))
    assert_cond(mj["rows"][0]["nonzero"] == 0 and mj["rows"][1]["nonzero"] == 16777216, "GradClip matrix.json mismatch", errors)
    t1_1 = [r for r in tj["rows"] if r["threads"] == 1 and r["groups"] == 1][0]
    t2_1 = [r for r in tj["rows"] if r["threads"] == 2 and r["groups"] == 1][0]
    assert_cond(t1_1["nonzero"] == 0 and t2_1["nonzero"] == 1048576, "GradClip threads.json mismatch", errors)

    # 19. Qwen
    qw = [json.loads(ln) for ln in (root / "Qwen Technical Report/qwen.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert_cond(qw[2]["single"] == 2.5 and qw[2]["block"][0] == 23.0, "Qwen leak value mismatch", errors)
    qhashes = {ln.split()[0] for ln in (root / "Qwen Technical Report/hashes.txt").read_text(encoding="utf-8").splitlines() if ln.strip()}
    assert_cond(len(qhashes) == 1, f"Qwen hashes.txt expected 1 unique SHA, got {len(qhashes)}", errors)

    # 20. RULER (4096 has 9 tasks, 8192 has 2 tasks; verify distinct seed-43 distributions)
    def ruler_load(fn: str) -> dict[str, list[tuple[int, float]]]:
        out: dict[str, list[tuple[int, float]]] = {}
        with (root / "RULER： What's the Real Context Size of Your Long-Context Language Models？" / fn).open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                out.setdefault(r["task"], []).append((int(r["set_equal"]), float(r["control_seed43"])))
        return out
    r4, r8 = ruler_load("4096.csv"), ruler_load("8192.csv")
    assert_cond(len(r4) == 9 and set(r8.keys()) == {"cwe", "fwe"}, "RULER task coverage mismatch", errors)
    for tname in ("cwe", "fwe"):
        assert_cond(sum(x[0] for x in r4[tname]) == 500 and sum(x[0] for x in r8[tname]) == 500, f"RULER {tname} not 500/500", errors)
    same_cwe = sum(a[1] == b[1] for a, b in zip(r4["cwe"], r8["cwe"]))
    assert_cond(same_cwe == 7, f"RULER cwe seed43 overlap mismatch: {same_cwe}", errors)

    # 21. RoFormer (seed 0 and seed 2 share exact pos-1023 gap)
    rl = (root / "RoFormer： Enhanced Transformer with Rotary Position Embedding/rope.log").read_text(encoding="utf-8").splitlines()
    g1023 = [float(ln.split()[2]) for ln in rl if ln.startswith("gap 1023 ")]
    assert_cond(g1023 == [0.01171875, 0.013671875, 0.01171875], f"RoFormer gap mismatch: {g1023}", errors)

    # 22. Whisper (strict <= 1.44e-6 bound)
    wh = [json.loads(ln) for ln in (root / "Robust Speech Recognition via Large-Scale Weak Supervision/trace.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    max_ok = max(wh[3]["max_error_per_token"][0])
    max_bad = max(wh[4]["max_error_per_token"][0])
    assert_cond(max_ok <= 1.44e-6 and max_ok > 1.43e-6, f"Whisper [3,1,1] bound mismatch: {max_ok}", errors)
    assert_cond(abs(max_bad - 0.9340363144874573) < 1e-9, f"Whisper [3,2] error mismatch: {max_bad}", errors)

    # 23. RMSNorm
    assert_cond(F(1, 1000) ** 2 / (F(1, 1000) ** 2 + F(1, 1_000_000)) == F(1, 2), "RMSNorm 1x mismatch", errors)
    assert_cond(F(2, 1000) ** 2 / (F(2, 1000) ** 2 + F(1, 1_000_000)) == F(4, 5), "RMSNorm 2x mismatch", errors)

    # 24. Switch Transformers
    t = (root / "Switch Transformers： Scaling to Trillion Parameter Models with Simple and Efficient Sparsity/expected.txt").read_text(encoding="utf-8")
    assert_cond("L=1.0000" in t and "L=0.8850" in t and "L=0.8760" in t, "Switch expected.txt mismatch", errors)

    # 25. Repo-wide mechanical checks across ALL case folders (all 72+ cases)
    system_dirs = {".git", ".github", "__pycache__", "findings", "formal", "notes", "replications", "schema", "scripts", "templates", "tests"}
    all_case_dirs = sorted(
        p for p in root.iterdir()
        if p.is_dir() and p.name not in system_dirs and not p.name.startswith(".")
    )
    assert_cond(len(all_case_dirs) >= 24, f"unexpected case folder count: {len(all_case_dirs)}", errors)
    for case_dir in all_case_dirs:
        cj_path = case_dir / "case.json"
        if not cj_path.is_file():
            errors.append(f"{case_dir.name}: missing case.json")
            continue
        cj = json.loads(cj_path.read_text(encoding="utf-8"))
        vis = cj.get("evidence", {}).get("visual", "")
        if not vis or not (case_dir / vis).is_file() or (case_dir / vis).stat().st_size == 0:
            errors.append(f"{case_dir.name}: missing or empty evidence.visual ({vis})")
        verdict = cj.get("verdict", {})
        if verdict.get("formal_status") == "lean4-verified":
            lean_rel = verdict.get("formal_lean", "")
            lean_file = root / lean_rel if lean_rel else None
            if not lean_file or not lean_file.is_file():
                errors.append(f"{case_dir.name}: missing formal_lean file {lean_rel}")
            elif "sorry" in lean_file.read_text(encoding="utf-8"):
                errors.append(f"{case_dir.name}: sorry token found in {lean_rel}")
        # Confirm every case has either a root-stdlib script or at least one non-empty committed data/output file.
        if cj.get("repro", {}).get("kind") != "root-stdlib":
            data_files = [
                f for f in case_dir.iterdir()
                if f.is_file() and f.suffix.lower() in DATA_SUFFIXES and f.name != "case.json" and f.stat().st_size > 0
            ]
            if not data_files:
                errors.append(f"{case_dir.name}: no non-empty committed numeric/log output file")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit raw evidence checksums and numeric claims across all 24 cases.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--write-checksums", action="store_true", help="Write/refresh scripts/data_checksums.json.")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    if args.write_checksums:
        sums = compute_checksums(root)
        out_path = root / CHECKSUM_FILE
        out_path.write_text(json.dumps(sums, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"Wrote {CHECKSUM_FILE} ({len(sums)} files)")
        return 0

    errors: list[str] = []
    n_files = verify_checksums(root, errors)
    errors.extend(verify_all_claims(root))

    if errors:
        for err in errors:
            print(f"[FAIL] {err}", file=sys.stderr)
        return 1

    print(f"[PASS] audit_claims: verified {n_files} SHA-256 checksums, 24 deep assertions, and all case folder invariants")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
