"""Unit tests for scripts/validate.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import new_case  # noqa: E402
import validate  # noqa: E402


def write_minimal_repo(root: Path) -> Path:
    """Create a valid minimal repository layout inside root."""
    (root / "README.md").write_text("# Index\n\n- [Sample Case](Sample%20Case/)\n", encoding="utf-8")
    (root / "README.en.md").write_text("# Index\n\n- [Sample Case](Sample%20Case/)\n", encoding="utf-8")
    case = root / "Sample Case"
    case.mkdir()
    (case / "README.md").write_text(
        "# Sample Case\n\n**Counterexample summary.**\n\n"
        "[Source](https://arxiv.org/abs/0000.00000) · [Index](../README.md)\n\n"
        "![Verification plot](verification.svg)\n\n"
        "Detailed explanation with matched control and explicit scope.\n",
        encoding="utf-8",
    )
    (case / "reproduce.py").write_text("assert 1 + 1 == 2\nprint('ok')\n", encoding="utf-8")
    (case / "expected.txt").write_text("ok\n", encoding="utf-8")
    (case / "verification.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="40"></svg>\n',
        encoding="utf-8",
    )
    (case / "case.json").write_text(
        json.dumps(
            {
                "title": "Sample Case",
                "category": "math",
                "source_url": "https://arxiv.org/abs/0000.00000",
                "pinned_ref": "arXiv:0000.00000v1",
                "status": "mathematical-property",
                "repro": {
                    "kind": "stdlib",
                    "command": ["python3", "reproduce.py"],
                    "expected_file": "expected.txt",
                    "deterministic": True,
                    "timeout_sec": 15,
                },
                "evidence": {
                    "visual": "verification.svg",
                    "numeric_check": "Measured value matches exact expected value 2.",
                    "control": "Matched control condition verifies baseline invariant.",
                    "data_integrity": "Verified non-empty output and no duplicate inputs.",
                },
                "verdict": {
                    "result": "counterexample-proven",
                    "formal_status": "lean4-verified",
                    "false_statement": "Sample false statement refuted by explicit witness.",
                    "corrected_statement": "Sample corrected theorem holding under explicit assumptions.",
                    "formal_lean": "formal/lean/Sample.lean",
                    "formal_z3": False,
                },
            }
        ),
        encoding="utf-8",
    )
    (root / "formal" / "lean").mkdir(parents=True, exist_ok=True)
    (root / "formal" / "lean" / "Sample.lean").write_text("theorem ok : True := trivial\n", encoding="utf-8")
    return case


class ValidateTests(unittest.TestCase):
    def test_valid_minimal_repo_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_minimal_repo(root)
            report = validate.run_validation(root)
            self.assertEqual(report.errors, [])

    def test_detects_broken_markdown_link(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = write_minimal_repo(root)
            (case / "README.md").write_text(
                "# Sample Case\n\n[Source](https://arxiv.org/abs/0000.00000) · [Missing](nope.py)\n",
                encoding="utf-8",
            )
            report = validate.run_validation(root)
            self.assertTrue(any("markdown-links" in e for e in report.errors))

    def test_detects_unindexed_case(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_minimal_repo(root)
            extra = root / "Unlisted Case"
            extra.mkdir()
            (extra / "README.md").write_text(
                "# Unlisted Case\n\n[Source](https://arxiv.org/abs/0000.00001) body text here.\n",
                encoding="utf-8",
            )
            report = validate.run_validation(root)
            self.assertTrue(any("index-coverage:README.md" in e for e in report.errors))

    def test_detects_leaked_local_path_and_forbidden_binary(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = write_minimal_repo(root)
            (case / "notes.txt").write_text("loaded from /home/alice/secret.pt\n", encoding="utf-8")
            (case / "paper.pdf").write_bytes(b"%PDF-1.4")
            report = validate.run_validation(root)
            hygiene_errors = [e for e in report.errors if e.startswith("artifact-hygiene:")]
            self.assertEqual(len(hygiene_errors), 1)
            self.assertIn("leaked local path", hygiene_errors[0])
            self.assertIn("forbidden binary/archive extension", hygiene_errors[0])

    def test_detects_repro_output_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = write_minimal_repo(root)
            (case / "expected.txt").write_text("different\n", encoding="utf-8")
            report = validate.run_validation(root)
            self.assertTrue(any("output mismatch" in e for e in report.errors))

    def test_single_case_mode_runs_isolated(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_minimal_repo(root)
            report = validate.run_validation(root, only_case="Sample Case")
            self.assertEqual(report.errors, [])

    def test_template_manifest_passes(self) -> None:
        template_dir = REPO_ROOT / "templates" / "case-template"
        data, errors = validate.validate_case_manifest(template_dir / "case.json")
        self.assertEqual(errors, [])
        self.assertIsNotNone(data)
        status, details = validate.run_repro_command(
            case_dir=template_dir,
            command=data["repro"]["command"],
            expected_file=data["repro"]["expected_file"],
            output_file=None,
            deterministic=True,
            timeout_sec=30,
            strict_diff=True,
        )
        self.assertEqual(status, "pass", details)

    def test_catches_repro_timeout(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = write_minimal_repo(root)
            (case / "reproduce.py").write_text("import time; time.sleep(5)\n", encoding="utf-8")
            status, details = validate.run_repro_command(
                case_dir=case,
                command=["python3", "reproduce.py"],
                expected_file="expected.txt",
                output_file=None,
                deterministic=True,
                timeout_sec=1,
                strict_diff=True,
            )
            self.assertEqual(status, "fail")
            self.assertIn("timed out", details)

    def test_rejects_unknown_repro_field_and_bad_types(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = write_minimal_repo(root)
            manifest = json.loads((case / "case.json").read_text(encoding="utf-8"))
            manifest["title"] = "x"
            manifest["repro"]["deterministic"] = "yes"
            manifest["repro"]["extra_field"] = 123
            (case / "case.json").write_text(json.dumps(manifest), encoding="utf-8")
            _, errors = validate.validate_case_manifest(case / "case.json")
            self.assertTrue(any("title" in e for e in errors))
            self.assertTrue(any("deterministic" in e for e in errors))
            self.assertTrue(any("unknown repro fields" in e for e in errors))

    def test_output_file_must_be_generated_not_stale_copy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = write_minimal_repo(root)
            # No-op script should fail if output_file == expected_file was deleted pre-run.
            (case / "reproduce.py").write_text("pass\n", encoding="utf-8")
            status, details = validate.run_repro_command(
                case_dir=case,
                command=["python3", "reproduce.py"],
                expected_file="expected.txt",
                output_file="expected.txt",
                deterministic=True,
                timeout_sec=10,
                strict_diff=True,
            )
            self.assertEqual(status, "fail")
            self.assertIn("not created", details)

    def test_new_case_scaffolds_valid_folder_and_catalog(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_minimal_repo(root)
            (root / "formal" / "lean" / "SwitchTransformers.lean").write_text(
                "theorem ok : True := trivial\n", encoding="utf-8"
            )
            rc = new_case.main(
                [
                    "--root",
                    str(root),
                    "--title",
                    "Example: New Paper?",
                    "--category",
                    "math",
                    "--source-url",
                    "https://arxiv.org/abs/2501.00001",
                    "--pinned-ref",
                    "arXiv:2501.00001v1",
                ]
            )
            self.assertEqual(rc, 0)
            folder = "Example： New Paper？"
            self.assertTrue((root / folder / "case.json").is_file())
            for index_name in ("README.md", "README.en.md"):
                p = root / index_name
                p.write_text(
                    p.read_text(encoding="utf-8")
                    + "- [Example](Example%EF%BC%9A%20New%20Paper%EF%BC%9F/)\n",
                    encoding="utf-8",
                )
            validate.write_catalog_files(root, validate.iter_case_dirs(root))
            report = validate.run_validation(root, check_catalog=True)
            self.assertEqual(report.errors, [])

    def test_check_catalog_detects_stale_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_minimal_repo(root)
            report = validate.run_validation(root, check_catalog=True)
            self.assertTrue(any("catalog-sync" in e for e in report.errors))

    def test_rejects_missing_evidence_and_unembedded_visual(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = write_minimal_repo(root)
            (case / "README.md").write_text(
                "# Sample Case\n\n[Source](https://arxiv.org/abs/0000.00000) body without image.\n",
                encoding="utf-8",
            )
            manifest = json.loads((case / "case.json").read_text(encoding="utf-8"))
            manifest["evidence"]["numeric_check"] = "short"
            (case / "case.json").write_text(json.dumps(manifest), encoding="utf-8")
            _, errors = validate.validate_case_manifest(case / "case.json")
            self.assertTrue(any("README.md must embed evidence.visual" in e for e in errors))
            self.assertTrue(any("evidence.numeric_check" in e for e in errors))

    def test_detects_unsafe_svg_and_duplicate_data_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = write_minimal_repo(root)
            (case / "verification.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>\n',
                encoding="utf-8",
            )
            (case / "a.csv").write_text("k,v\n1,2\n", encoding="utf-8")
            (case / "b.csv").write_text("k,v\n1,2\n", encoding="utf-8")
            report = validate.run_validation(root)
            self.assertTrue(any("unsafe SVG" in e for e in report.errors))
            self.assertTrue(any("duplicate data file SHA-256" in e for e in report.errors))

    def test_repro_cannot_read_expected_file_to_cheat(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = write_minimal_repo(root)
            (case / "reproduce.py").write_text(
                "from pathlib import Path\nprint(Path('expected.txt').read_text(), end='')\n",
                encoding="utf-8",
            )
            status, details = validate.run_repro_command(
                case_dir=case,
                command=["python3", "reproduce.py"],
                expected_file="expected.txt",
                output_file=None,
                deterministic=True,
                timeout_sec=10,
                strict_diff=True,
            )
            self.assertEqual(status, "fail", details)

    def test_rejects_missing_verdict_and_bad_lean_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = write_minimal_repo(root)
            manifest = json.loads((case / "case.json").read_text(encoding="utf-8"))
            manifest["verdict"]["formal_lean"] = "formal/lean/DoesNotExist.lean"
            (case / "case.json").write_text(json.dumps(manifest), encoding="utf-8")
            _, errors = validate.validate_case_manifest(case / "case.json", root=root)
            self.assertTrue(any("verdict.formal_lean file not found" in e for e in errors))


    def test_update_readme_sync_and_stale_detection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_minimal_repo(root)
            (root / "replications").mkdir(exist_ok=True)
            (root / "replications" / "README.md").write_text(
                "# Replications\n\n<!-- AUTO-REPLICATIONS:START -->\n<!-- AUTO-REPLICATIONS:END -->\n",
                encoding="utf-8",
            )
            for name in ("README.md", "README.en.md"):
                p = root / name
                p.write_text(
                    p.read_text(encoding="utf-8")
                    + "\n<!-- AUTO-STATS:START -->\n<!-- AUTO-STATS:END -->\n"
                    + "<!-- AUTO-CATALOG:START -->\n<!-- AUTO-CATALOG:END -->\n",
                    encoding="utf-8",
                )
            sys.path.insert(0, str(REPO_ROOT / "scripts"))
            import update_readme  # noqa: E402

            self.assertEqual(
                update_readme.sync_readmes(root, check_only=True),
                ["README.md", "README.en.md", "replications/README.md"],
            )
            self.assertEqual(update_readme.sync_readmes(root, check_only=False), [])
            self.assertEqual(update_readme.sync_readmes(root, check_only=True), [])
            # Verify generated markdown keeps index coverage valid.
            report = validate.run_validation(root)
            self.assertEqual(report.errors, [])

    def test_llms_txt_encodes_parentheses_in_folder_names(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_minimal_repo(root)
            paren_dir = root / "Case log(0) test"
            paren_dir.mkdir()
            for fn in ("README.md", "reproduce.py", "expected.txt", "verification.svg", "case.json"):
                (paren_dir / fn).write_text((root / "Sample Case" / fn).read_text(encoding="utf-8"), encoding="utf-8")
            for idx_name in ("README.md", "README.en.md"):
                p = root / idx_name
                p.write_text(
                    p.read_text(encoding="utf-8") + "- [Case log(0)](Case%20log%280%29%20test/)\n",
                    encoding="utf-8",
                )
            validate.write_catalog_files(root, validate.iter_case_dirs(root))
            llms = (root / "llms.txt").read_text(encoding="utf-8")
            self.assertIn("(Case%20log%280%29%20test/README.md)", llms)
            report = validate.run_validation(root, check_catalog=True)
            self.assertEqual(report.errors, [])

    def test_replications_validation_and_cli(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_minimal_repo(root)
            sys.path.insert(0, str(REPO_ROOT / "scripts"))
            import log_replication  # noqa: E402

            rc = log_replication.main(
                [
                    "--root",
                    str(root),
                    "--case",
                    "Sample Case",
                    "--verifier",
                    "@tester",
                    "--outcome",
                    "reproduced",
                    "--command",
                    "python3 reproduce.py",
                    "--output",
                    "verified ok output 12345",
                    "--date",
                    "2026-12-29",
                ]
            )
            self.assertEqual(rc, 0)
            report = validate.run_validation(root)
            self.assertEqual(report.errors, [])

            # Unknown case name and invalid outcome must fail validation.
            bad = root / "replications" / "2026-12-29-bad.json"
            bad.write_text(
                json.dumps(
                    {
                        "case": "Nonexistent Case",
                        "date": "2026-12-29",
                        "verifier": "@bad",
                        "outcome": "maybe",
                        "environment": {"os": "Linux", "python": "3.12", "packages": "stdlib"},
                        "command": "python3 x.py",
                        "observed_output": "some observed output",
                        "matches_baseline": False,
                        "ai_assisted": False,
                    }
                ),
                encoding="utf-8",
            )
            report_bad = validate.run_validation(root)
            self.assertTrue(any("replications" in e and "unknown case folder" in e for e in report_bad.errors))
            self.assertTrue(any("replications" in e and "invalid outcome" in e for e in report_bad.errors))


if __name__ == "__main__":
    unittest.main()
