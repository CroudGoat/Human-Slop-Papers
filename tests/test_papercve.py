"""Offline regression, coexistence, bridge, and adversarial tests for PaperCVE integration."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [
    str(REPO_ROOT / ".agents" / "skills" / "papercve" / "scripts"),
    str(REPO_ROOT / "scripts"),
]

import audit_claims  # noqa: E402
import auto_review  # noqa: E402
import intake as app  # noqa: E402
import paper  # noqa: E402
import papercve_bridge as bridge  # noqa: E402
import record  # noqa: E402
import validate  # noqa: E402

EXAMPLES = REPO_ROOT / ".agents" / "skills" / "papercve" / "references"


def bot(number: int, body: str) -> dict:
    return {
        "id": number,
        "user": {"login": "github-actions[bot]"},
        "body": body,
        "created_at": "2026-12-28T00:00:00Z",
        "updated_at": "2026-12-28T00:00:00Z",
        "html_url": f"https://github.com/example/project/issues/2#issuecomment-{number}",
    }


class EvidenceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.finding = f = json.loads((EXAMPLES / "finding.json").read_text(encoding="utf-8"))
        self.issue = {
            "number": 2,
            "id": 42,
            "user": {"id": 1},
            "state": "open",
            "labels": [],
            "body": record.render(f),
            "title": "[audit] The printed mean differs from the stated calculation.",
        }
        self.comments = [bot(10, f"{record.SNAPSHOT}\nReport `{record.digest(f)}`\n" + record.render(f))]
        self.check = json.loads((EXAMPLES / "verification.json").read_text(encoding="utf-8"))
        self.check.update(issue=self.issue["number"], relationship="separate")
        self.entries: list[dict] = []
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.writes: list[tuple[str, dict | None]] = []
        mocks = patch.multiple(
            app,
            read=self.read,
            write=self.write,
            RECORDS=Path(self.tmp.name),
            latest=lambda source: None,
            check_version=lambda f, v: record.version(v["source"]),
        )
        mocks.start()
        self.addCleanup(mocks.stop)

    def read(self, path: str, *unused: object) -> object:
        if path.startswith("collaborators/"):
            return {"role_name": self.role, "user": {"id": self.actor}}
        if path.startswith("issues/2/comments?"):
            return self.comments.copy()
        if path == "issues/2":
            return self.issue.copy()
        raise AssertionError("Unexpected read " + path)

    def write(self, path: str, data: dict | None = None, method: str = "POST") -> dict:
        self.writes.append((path, data))
        return bot(100 + len(self.writes), (data or {}).get("body", ""))

    def submit(self, actor: int = 2, number: int = 20, **changes: object) -> None:
        payload = record.render(dict(self.check, **changes))
        comment = {
            "id": number,
            "user": {"id": actor, "login": "verifier"},
            "html_url": f"https://github.com/example/project/issues/2#issuecomment-{number}",
            "updated_at": "2026-12-28T00:00:00Z",
            "created_at": "2026-12-28T00:00:00Z",
            "body": "/verify\n" + payload,
        }
        self.last_submission = comment
        self.comments.append(comment)
        app.record(self.issue, self.finding, self.entries, self.comments, comment)

    def review(self, actor: int = 3, action: str = "accept", role: str = "maintain") -> dict | None:
        self.actor, self.role = actor, role
        key = record.review_key(self.issue, self.comments, self.finding, self.entries)
        target = " 20" if action in ("accept", "resolve") else ""
        comment = {
            "id": 40,
            "created_at": "2026-12-28T00:00:00Z",
            "user": {"type": "User", "login": "reviewer", "id": actor},
            "body": f"/review {action} {key}{target}\nI checked the data, controls and independent calculation.",
        }
        return app.review_submission(self.issue, self.finding, self.entries, self.comments, comment)

    def test_independence(self) -> None:
        with self.assertRaisesRegex(ValueError, "shared"):
            self.submit(actor=1)
        self.submit()
        self.submit(actor=4, number=21, scope="partial")
        for actor in (1, 2, 4):
            for action in ("accept", "resolve", "withdraw"):
                with (
                    self.subTest(actor=actor, action=action),
                    self.assertRaisesRegex(ValueError, "another reviewer"),
                ):
                    self.review(actor, action)
        with self.assertRaisesRegex(ValueError, "maintainer"):
            self.review(role="write")
        self.assertEqual(self.review()["reviewer"], 3)

    def test_stable_identity_and_stale_decision(self) -> None:
        self.submit()
        self.submit()
        self.assertEqual(len(self.entries), 1)
        review = self.review()
        for comment in self.comments:
            comment["html_url"] = comment["html_url"].replace("example/project", "new/name")
        data = record.archive(self.issue, self.finding, self.entries, self.comments)
        self.assertEqual(review, data["review"])
        self.assertEqual((data["id"], data["schema_version"]), ("PaperCVE-42", 1))
        self.assertEqual(
            review["key"], record.digest([42, data["snapshot_id"], self.finding, self.entries])
        )
        self.assertIsNone(
            record.decision(dict(self.issue, id=43), self.comments, self.finding, self.entries)
        )
        self.comments.append(dict(self.comments[0], id=33))
        with self.assertRaises(ValueError):
            record.archive(self.issue, self.finding, self.entries, self.comments)

    def test_counterevidence_follows_the_experiment(self) -> None:
        self.submit(verdict="refuted")
        edited = dict(self.finding, impact="The difference affected one estimate.", search=None)
        self.assertEqual(record.revision(edited), record.revision(self.finding))
        self.assertEqual(app.assessment(self.issue, edited, self.entries, None)[0][0], "disputed")
        edited["environment"] = "The results use two decimal places."
        labels, message = app.assessment(self.issue, edited, self.entries, None)
        self.assertEqual(labels[0], "needs-repro")
        self.assertIn("Earlier counterevidence", message)

    def test_resolved_is_independent_of_freshness(self) -> None:
        f = self.finding
        base = "https://github.com/example/project/commit/"
        f["source"] = base + "a" * 40
        self.issue["body"] = record.render(f)
        self.comments[0]["body"] = f"{record.SNAPSHOT}\nReport `{record.digest(f)}`\n" + record.render(f)
        later = base + "b" * 40
        self.submit(
            source=later,
            fix=later,
            revision=record.revision(f),
            metric="Total error",
            before=9,
            after=6,
            verdict="fixed",
        )
        with (
            patch.object(app, "latest", side_effect=TimeoutError),
            self.assertRaisesRegex(ValueError, "current source"),
        ):
            self.review(action="resolve")
        with patch.object(app, "latest", return_value="b" * 40):
            self.review(action="resolve")
        self.issue["state"] = "closed"
        for status, params in [
            ("source-hold", {"side_effect": TimeoutError}),
            ("recheck", {"return_value": "c" * 40}),
        ]:
            with patch.object(app, "latest", **params):
                app.handle(self.issue, {}, {})
            data = next(app.reports())
            self.assertIn(status, data["labels"])
            self.assertIn("resolved", data["labels"])
            self.assertTrue(record.final(data, data["review"]))
        self.assertNotIn(("issues/2", {"state": "open"}), self.writes)
        self.submit(actor=5, number=50, source=base + "c" * 40, revision=record.revision(f))
        self.assertIsNone(record.decision(self.issue, self.comments, f, self.entries))
        with patch.object(app, "latest", return_value="c" * 40):
            app.handle(self.issue, {}, {"action": "created", "comment": self.last_submission})
        self.assertIn(("issues/2", {"state": "open"}), self.writes)

    def test_index_uses_saved_records_and_live_receipts_authorize_archives(self) -> None:
        self.submit()
        app.handle(self.issue, {}, {})
        data = next(app.reports())
        self.assertEqual(data["verifications"], self.entries)
        with self.assertRaisesRegex(ValueError, "review"):
            record.archive(self.issue, self.finding, self.entries, self.comments)
        with patch.object(app, "publish_index") as publish:
            app.overview({}, app.reports())
        self.assertIn("PaperCVE-42", publish.call_args.args[1][0])

    def test_documentation_changes_cannot_hide_archive_renames(self) -> None:
        for name in ("findings/README.md", "findings/README.ja.md"):
            change = {"filename": name, "status": "modified"}
            with patch.object(app, "read", return_value=[change]):
                app.check_pr(12, "Clarify the archive guide.")
                change.update(previous_filename="findings/2.json", status="renamed")
                with self.assertRaises(ValueError):
                    app.check_pr(12, "Rename an archived finding.")

    def test_archive_must_match_reviewed_bytes(self) -> None:
        self.submit()
        self.review()
        data = record.archive(self.issue, self.finding, self.entries, self.comments)
        raw = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()
        sha = subprocess.check_output(["git", "hash-object", "--stdin"], input=raw).decode().strip()
        change = {"filename": "findings/2.json", "status": "added", "sha": sha}

        def read(path: str, *args: object) -> object:
            if path.startswith("pulls/"):
                return [change]
            return self.read(path, *args)

        with (
            patch.object(app, "read", side_effect=read),
            patch.object(app, "source_status", return_value=(set(), "Checked")),
        ):
            app.check_pr(12, "Archive the reviewed evidence from #2.")
            change["sha"] = "0" * 40
            with self.assertRaisesRegex(ValueError, "regenerate"):
                app.check_pr(12, "Archive the reviewed evidence from #2.")


class CoexistenceTests(unittest.TestCase):
    def test_non_papercve_japanese_issue_and_case_pr_are_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            event_path = Path(tmp) / "event.json"
            jp_issue = {
                "number": 1,
                "id": 1001,
                "user": {"login": "contributor", "id": 7},
                "state": "open",
                "labels": [{"name": "replication"}],
                "title": "[Replication] CrossEntropyの詳細な追試。",
                "body": "### Target case folder\nCross Entropy Loss\n",
                "comments": 0,
            }
            event_path.write_text(json.dumps({"action": "opened", "issue": {"number": 1}}), encoding="utf-8")
            with (
                patch.dict(os.environ, {"GITHUB_EVENT_PATH": str(event_path), "GITHUB_EVENT_NAME": "issues"}, clear=False),
                patch.object(app, "read", return_value=jp_issue),
                patch.object(app, "write") as write_mock,
            ):
                app.main()
            write_mock.assert_not_called()

            case_pr = {
                "number": 5,
                "state": "open",
                "pull_request": {"url": "https://api.github.com/repos/example/project/pulls/5"},
                "title": "日本語ケース追加",
                "body": "新しいケースを追加しました。",
            }
            event_path.write_text(json.dumps({"action": "opened", "pull_request": {"number": 5}}), encoding="utf-8")

            def read_pr(path: str, *args: object) -> object:
                if path == "issues/5":
                    return case_pr
                if path.startswith("pulls/5/files"):
                    return [{"filename": "Layer Normalization/case.json", "status": "modified"}]
                raise AssertionError("Unexpected read " + path)

            with (
                patch.dict(
                    os.environ,
                    {"GITHUB_EVENT_PATH": str(event_path), "GITHUB_EVENT_NAME": "pull_request_target"},
                    clear=False,
                ),
                patch.object(app, "read", side_effect=read_pr),
                patch.object(app, "write") as write_mock,
            ):
                app.main()
            write_mock.assert_not_called()

    def test_edited_title_cannot_escape_intake_after_snapshot(self) -> None:
        f = json.loads((EXAMPLES / "finding.json").read_text(encoding="utf-8"))
        item = {
            "number": 7,
            "user": {"login": "user"},
            "title": "Renamed title without prefix",
            "labels": [],
            "body": "non-json text",
        }
        self.assertFalse(app.is_papercve_issue(item))
        snap = [bot(10, f"{record.SNAPSHOT}\nReport `{record.digest(f)}`\n" + record.render(f))]
        self.assertTrue(app.is_papercve_issue(item, snap))

    def test_find_index_issue_respects_env_and_skips_issue_1(self) -> None:
        issue_1 = {"number": 1, "user": {"login": "contributor"}, "body": "[Replication] Japanese"}
        issue_42 = {"number": 42, "user": {"login": "github-actions[bot]"}, "body": app.INDEX + "\n..."}

        with (
            patch.dict(os.environ, {"PAPERCVE_INDEX_ISSUE": ""}, clear=False),
            patch.object(app, "read", return_value=[issue_1, issue_42]),
        ):
            self.assertEqual(app.find_index_issue()["number"], 42)

        with (
            patch.dict(os.environ, {"PAPERCVE_INDEX_ISSUE": ""}, clear=False),
            patch.object(app, "read", return_value=[issue_1]),
        ):
            self.assertIsNone(app.find_index_issue())

        with patch.dict(os.environ, {"PAPERCVE_INDEX_ISSUE": "abc"}, clear=False):
            with self.assertRaisesRegex(ValueError, "positive integer"):
                app.find_index_issue()

        with (
            patch.dict(os.environ, {"PAPERCVE_INDEX_ISSUE": "1"}, clear=False),
            patch.object(app, "read", return_value=issue_1),
        ):
            with self.assertRaisesRegex(ValueError, "not a PaperCVE index"):
                app.find_index_issue()

    def test_auto_review_handles_papercve_issue_without_conflicting_labels(self) -> None:
        finding = json.loads((EXAMPLES / "finding.json").read_text(encoding="utf-8"))
        body = "### Report\n" + record.render(finding)
        res = auto_review.review_issue(
            REPO_ROOT,
            "[audit] Printed mean exceeds stated formula.",
            body,
            [],
        )
        self.assertEqual(res["issue_type"], "papercve")
        self.assertEqual(res["verdict"], "TRIAGE_PASSED")
        self.assertEqual(res["add_labels"], [])
        self.assertEqual(res["remove_labels"], [])

        bad = auto_review.review_issue(REPO_ROOT, "[audit] Broken submission", "not json", [])
        self.assertEqual(bad["issue_type"], "papercve")
        self.assertEqual(bad["verdict"], "NEEDS_EVIDENCE")
        self.assertEqual(bad["add_labels"], [])


class BridgeAndValidationTests(unittest.TestCase):
    def _make_reviewed_archive(self, issue_num: int = 2) -> dict:
        finding = json.loads((EXAMPLES / "finding.json").read_text(encoding="utf-8"))
        finding["source"] = "https://arxiv.org/abs/2401.12345v1"
        verification = json.loads((EXAMPLES / "verification.json").read_text(encoding="utf-8"))
        verification.update(
            issue=issue_num,
            revision=record.revision(finding),
            source="https://arxiv.org/abs/2401.12345v1",
            relationship="separate",
        )
        entries = [
            {
                "comment": 20,
                "author": 2,
                "created": "2026-12-28T00:00:00Z",
                "verification": verification,
                "finding": finding,
            }
        ]
        issue_id = 777
        snapshot_id = 10
        key = record.digest([issue_id, snapshot_id, finding, entries])
        return {
            "schema_version": 1,
            "id": f"PaperCVE-{issue_id}",
            "issue_id": issue_id,
            "issue": issue_num,
            "snapshot_id": snapshot_id,
            "reporter": 1,
            "revision": record.revision(finding),
            "finding": finding,
            "verifications": entries,
            "review": {
                "action": "accept",
                "key": key,
                "comment": 40,
                "reviewer": 3,
                "created": "2026-12-28T01:00:00Z",
                "reason": "Checked the independent arithmetic and controls.",
                "verification": 20,
            },
        }

    def test_normalize_pinned_source_variants(self) -> None:
        self.assertEqual(
            bridge.normalize_pinned_source("https://arxiv.org/abs/2306.15595", "arXiv:2306.15595v2"),
            ("https://arxiv.org/abs/2306.15595v2", None),
        )
        sha = "a" * 40
        self.assertEqual(
            bridge.normalize_pinned_source(
                "https://github.com/org/repo",
                f"commit {sha} / arXiv:2401.00001v1",
            ),
            (f"https://github.com/org/repo/commit/{sha}", "https://arxiv.org/abs/2401.00001v1"),
        )
        self.assertEqual(
            bridge.normalize_pinned_source("https://pypi.org/project/torch", "torch==2.5.1"),
            ("https://pypi.org/project/torch/2.5.1/", None),
        )
        self.assertEqual(
            bridge.normalize_pinned_source("https://arxiv.org/abs/1607.06450", "torch==2.15.0+cu132"),
            ("https://pypi.org/project/torch/2.15.0/", None),
        )
        self.assertEqual(
            bridge.normalize_pinned_source("https://arxiv.org/abs/2106.13008", f"thuml/Autoformer@{sha}"),
            (f"https://github.com/thuml/Autoformer/commit/{sha}", None),
        )
        self.assertEqual(
            bridge.normalize_pinned_source("https://openreview.net/forum?id=abc", "ICLR 2025"),
            ("https://openreview.net/forum?id=abc", None),
        )
        with self.assertRaises(ValueError):
            bridge.normalize_pinned_source("https://github.com/org/repo", "main")
        with self.assertRaises(ValueError):
            bridge.normalize_pinned_source("https://arxiv.org/abs/2306.15595", "no version")

    def test_export_import_and_validate_case_with_papercve_archive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive_data = self._make_reviewed_archive(issue_num=9)
            (root / "findings").mkdir()
            archive_path = root / "findings" / "9.json"
            archive_path.write_text(json.dumps(archive_data, indent=2) + "\n", encoding="utf-8")

            draft = bridge.import_archive_to_case_draft(archive_path, root=root)
            self.assertEqual(draft["papercve"]["id"], "PaperCVE-777")
            self.assertEqual(draft["papercve"]["finding_file"], "findings/9.json")

            case_name = "Sample Case"
            (root / "README.md").write_text(f"# Index\n\n- [{case_name}](Sample%20Case/)\n", encoding="utf-8")
            (root / "README.en.md").write_text(f"# Index\n\n- [{case_name}](Sample%20Case/)\n", encoding="utf-8")
            case = root / case_name
            case.mkdir()
            (case / "README.md").write_text(
                "# Sample Case\n\n**Counterexample summary.**\n\n"
                "[Source](https://arxiv.org/abs/2401.12345v1) · [Index](../README.md)\n\n"
                "![Verification plot](verification.svg)\n\nMatched control and explicit scope.\n",
                encoding="utf-8",
            )
            (case / "verification.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="40"></svg>\n',
                encoding="utf-8",
            )
            (case / "case.json").write_text(json.dumps(draft, indent=2), encoding="utf-8")

            report = validate.run_validation(root)
            self.assertEqual(report.errors, [])
            self.assertIn("papercve-findings", [c.name for c in report.checks])
            self.assertEqual(audit_claims.compute_checksums(root), {})

            exported = bridge.export_case_to_finding(root, case_name)
            self.assertEqual(exported["type"], "finding")
            self.assertEqual(exported["source"], "https://arxiv.org/abs/2401.12345v1")

            catalog = validate.build_catalog(root, validate.iter_case_dirs(root))
            self.assertEqual(catalog["cases"][0]["papercve"]["id"], "PaperCVE-777")

            # Tampering with archive review key or case papercve link must fail validation.
            tampered = dict(archive_data)
            tampered["review"] = dict(archive_data["review"], key="0" * 64)
            archive_path.write_text(json.dumps(tampered, indent=2) + "\n", encoding="utf-8")
            bad_report = validate.run_validation(root)
            self.assertTrue(any("review.key" in e for e in bad_report.errors), bad_report.errors)

    def test_schema_papercve_matches_validator(self) -> None:
        schema = json.loads((REPO_ROOT / "schema" / "case.schema.json").read_text(encoding="utf-8"))
        pcve = schema["properties"]["papercve"]
        self.assertEqual(set(pcve["required"]), {"id", "issue", "revision"})
        self.assertEqual(set(pcve["properties"].keys()), {"id", "issue", "revision", "finding_file"})
        self.assertFalse(pcve["additionalProperties"])


class PaperLookupAndAdversarialTests(unittest.TestCase):
    def test_paper_lookup_fail_closed(self) -> None:
        self.assertEqual(paper.lookup("https://example.org/paper")[0], "manual")

        good_payload = json.dumps(
            {
                "target": "2401.12345v1",
                "status": "Pass",
                "paper": {"arxiv_id": "2401.12345"},
                "checks": [
                    {"name": "existence", "status": "Pass"},
                    {"name": "retraction_status", "status": "Pass"},
                    {"name": "withdrawal_status", "status": "Pass"},
                    {"name": "correction_status", "status": "Pass"},
                ],
            }
        )
        with patch.object(
            paper.subprocess,
            "run",
            return_value=subprocess.CompletedProcess([], 0, good_payload, ""),
        ):
            state, msg = paper.lookup("https://arxiv.org/abs/2401.12345v1")
            self.assertEqual(state, "matched")
            self.assertIn("2401.12345v1", msg)

        # Mismatched arXiv ID or failed check or timeout must fail closed as hold.
        bad_id = json.dumps({"target": "9999.99999v1", "status": "Pass", "paper": {"arxiv_id": "9999.99999"}, "checks": []})
        with patch.object(paper.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, bad_id, "")):
            self.assertEqual(paper.lookup("https://arxiv.org/abs/2401.12345v1"), ("hold", "paper:identifier-unconfirmed"))

        with patch.object(paper.subprocess, "run", side_effect=subprocess.TimeoutExpired("mekiki", 60)):
            self.assertEqual(paper.lookup("https://arxiv.org/abs/2401.12345v1"), ("hold", "paper:lookup-unavailable"))

    def test_paper_verify_pinned_release_matches_workflow(self) -> None:
        workflow = REPO_ROOT / ".github" / "workflows" / "papercve-intake.yml"
        with tempfile.TemporaryDirectory() as tmp:
            rel = Path(tmp) / "release.json"
            rel.write_text(
                json.dumps(
                    {
                        "tag_name": "v2026.12.10",
                        "assets": [
                            {
                                "name": "mekiki-v2026.12.10-x86_64-unknown-linux-gnu.tar.gz",
                                "digest": "sha256:2a3ba6863264366a5a442f2a1bcb2a79da070d06c5531a06aac87c217b1e5afa",
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            name, digest = paper.verify_pinned_release(rel, workflow)
            self.assertEqual(name, "mekiki-v2026.12.10-x86_64-unknown-linux-gnu")
            self.assertTrue(digest.startswith("sha256:"))

            rel.write_text(
                json.dumps(
                    {
                        "tag_name": "v2026.12.10",
                        "assets": [
                            {
                                "name": "mekiki-v2026.12.10-x86_64-unknown-linux-gnu.tar.gz",
                                "digest": "sha256:" + "0" * 64,
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(SystemExit):
                paper.verify_pinned_release(rel, workflow)

    def test_adversarial_inputs_fail_closed(self) -> None:
        # Duplicate JSON keys rejected
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            record.decode('{"a": 1, "a": 2}')

        # Oversized payload rejected (>12000 bytes)
        with self.assertRaisesRegex(ValueError, "12000"):
            record.decode('{"a": "' + "x" * 13000 + '"}')

        # Path traversal in GitHub source URL rejected
        self.assertFalse(record.source_ok(f"https://github.com/org/repo/blob/{'a'*40}/../secret.py"))

        # Non-Latin text in PaperCVE finding rejected
        f = json.loads((EXAMPLES / "finding.json").read_text(encoding="utf-8"))
        f["impact"] = "日本語の説明文です。"
        with self.assertRaises(record.LanguageError):
            record.valid(f, "finding")

        # Symlink archive rejected
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "findings").mkdir()
            target = root / "outside.json"
            target.write_text("{}", encoding="utf-8")
            link = root / "findings" / "5.json"
            link.symlink_to(target)
            _, errs = bridge.validate_archive_file(link, root=root)
            self.assertTrue(any("symlink" in e for e in errs))

        # Forged audit:resolved label without bot review decision is never final
        forged_issue = {"state": "closed", "labels": [{"name": "audit:resolved"}]}
        self.assertFalse(record.final(forged_issue, None))

        # Deeply nested JSON (30,000 brackets) must never raise RecursionError
        nested = "```json\n" + ("[" * 30000) + ("]" * 30000) + "\n```"
        self.assertFalse(app.has_papercve_body(nested))
        self.assertEqual(auto_review.detect_issue_type("Plain title", [], {}, body=nested), "generic")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "findings").mkdir()
            deep_archive = root / "findings" / "8.json"
            deep_archive.write_text(("[" * 30000) + ("]" * 30000), encoding="utf-8")
            parsed_arch, errs = bridge.validate_archive_file(deep_archive, root=root)
            self.assertIsNone(parsed_arch)
            self.assertTrue(any("invalid JSON" in e or "JSON object" in e for e in errs), errs)

    def test_archive_validator_rejects_weak_or_mismatched_records(self) -> None:
        base = BridgeAndValidationTests()._make_reviewed_archive(issue_num=2)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "findings").mkdir()
            p = root / "findings" / "2.json"

            # Unknown top-level key
            bad = dict(base, extra="nope")
            p.write_text(json.dumps(bad), encoding="utf-8")
            self.assertTrue(any("unknown archive fields" in e for e in bridge.validate_archive_file(p, root)[1]))

            # Missing review.verification target
            bad_ref = json.loads(json.dumps(base))
            bad_ref["review"]["verification"] = 999999
            bad_ref["review"]["key"] = record.digest([bad_ref["issue_id"], bad_ref["snapshot_id"], bad_ref["finding"], bad_ref["verifications"]])
            p.write_text(json.dumps(bad_ref), encoding="utf-8")
            self.assertTrue(any("review.verification" in e for e in bridge.validate_archive_file(p, root)[1]))

            # Reporter acting as reviewer
            bad_rev = json.loads(json.dumps(base))
            bad_rev["review"]["reviewer"] = bad_rev["reporter"]
            p.write_text(json.dumps(bad_rev), encoding="utf-8")
            self.assertTrue(any("cannot be the reporter" in e for e in bridge.validate_archive_file(p, root)[1]))

            # Resolve action with reproduced (not fixed) verdict
            bad_res = json.loads(json.dumps(base))
            bad_res["review"]["action"] = "resolve"
            p.write_text(json.dumps(bad_res), encoding="utf-8")
            self.assertTrue(any("fixed" in e for e in bridge.validate_archive_file(p, root)[1]))

    def test_export_never_fabricates_search_and_preserves_paper_and_import_types(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = root / "Norm Case"
            case.mkdir()
            (case / "case.json").write_text(
                json.dumps(
                    {
                        "title": "Norm Case",
                        "category": "numerics",
                        "source_url": "https://arxiv.org/abs/1607.06450",
                        "pinned_ref": "torch==2.15.0+cu132",
                        "status": "upstream-reported",
                        "upstream_links": ["https://github.com/pytorch/pytorch/issues/1"],
                        "repro": {"kind": "stdlib", "command": ["python3", "repro.py"], "expected_file": "expected.txt"},
                        "evidence": {
                            "visual": "verification.svg",
                            "numeric_check": "Observed residual norm is 1920.0 in BF16.",
                            "control": "FP32 control gives residual norm 0.0.",
                            "data_integrity": "Verified non-empty output and distinct inputs.",
                        },
                        "verdict": {
                            "result": "numeric-boundary-proven",
                            "formal_status": "empirical-only",
                            "false_statement": "Zero-sum output always yields zero backward gradient.",
                            "corrected_statement": "Exact mean without rounding yields zero backward gradient.",
                        },
                    }
                ),
                encoding="utf-8",
            )
            exported = bridge.export_case_to_finding(root, "Norm Case")
            self.assertEqual(exported["prior"], "unchecked")
            self.assertIsNone(exported["search"])
            self.assertIn("https://arxiv.org/abs/1607.06450", exported["references"])

            with self.assertRaisesRegex(ValueError, "Never fabricate"):
                bridge.export_case_to_finding(root, "Norm Case", prior="known")

            # Strict check-upstream exits 1 on unpinned arXiv
            (case / "case.json").write_text(
                json.dumps(
                    {
                        **json.loads((case / "case.json").read_text(encoding="utf-8")),
                        "pinned_ref": "arXiv:1607.06450",
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(bridge.main(["--root", str(root), "check-upstream", "--strict"]), 1)

            # Import classifies PyPI source as implementation
            arch = BridgeAndValidationTests()._make_reviewed_archive(issue_num=3)
            arch["finding"]["source"] = "https://pypi.org/project/torch/2.15.0/"
            arch["verifications"][0]["verification"]["source"] = "https://pypi.org/project/torch/2.15.0/"
            arch["revision"] = record.revision(arch["finding"])
            arch["verifications"][0]["verification"]["revision"] = arch["revision"]
            arch["verifications"][0]["finding"] = arch["finding"]
            arch["review"]["key"] = record.digest([arch["issue_id"], arch["snapshot_id"], arch["finding"], arch["verifications"]])
            (root / "findings").mkdir()
            ap = root / "findings" / "3.json"
            ap.write_text(json.dumps(arch), encoding="utf-8")
            draft = bridge.import_archive_to_case_draft(ap, root=root)
            self.assertEqual(draft["category"], "implementation")
            self.assertEqual(draft["verdict"]["result"], "impl-mismatch-proven")

    def test_validate_with_archive_works_under_github_actions_without_require_cld2(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            arch = BridgeAndValidationTests()._make_reviewed_archive(issue_num=2)
            (root / "findings").mkdir()
            (root / "findings" / "2.json").write_text(json.dumps(arch, indent=2) + "\n", encoding="utf-8")
            env = {k: v for k, v in os.environ.items() if k != "PAPERCVE_REQUIRE_CLD2"}
            env["GITHUB_ACTIONS"] = "true"
            proc = subprocess.run(
                [sys.executable, str(REPO_ROOT / "scripts" / "papercve_bridge.py"), "--root", str(root), "check-archives"],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_uninitialized_records_branch_notifies_reporter_before_failing_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            event_path = Path(tmp) / "event.json"
            f = json.loads((EXAMPLES / "finding.json").read_text(encoding="utf-8"))
            audit_issue = {
                "number": 9,
                "id": 900,
                "user": {"login": "reporter", "id": 11},
                "state": "open",
                "labels": [],
                "title": "[audit] Sample discrepancy",
                "body": record.render(f),
                "comments": 0,
            }
            event_path.write_text(json.dumps({"action": "opened", "issue": {"number": 9}}), encoding="utf-8")
            writes: list[tuple[str, dict | None]] = []

            def fake_read(path: str, *args: object) -> object:
                if path == "issues/9":
                    return audit_issue
                if path.startswith("issues/9/comments"):
                    return []
                raise AssertionError("Unexpected read " + path)

            def fake_write(path: str, data: dict | None = None, method: str = "POST") -> dict:
                writes.append((path, data))
                return {}

            with (
                patch.dict(os.environ, {"GITHUB_EVENT_PATH": str(event_path), "GITHUB_EVENT_NAME": "issues"}, clear=False),
                patch.object(app, "RECORDS", Path(tmp) / "missing-records"),
                patch.object(app, "read", side_effect=fake_read),
                patch.object(app, "write", side_effect=fake_write),
            ):
                with self.assertRaisesRegex(ValueError, "records branch"):
                    app.main()
            self.assertEqual(len(writes), 1)
            self.assertEqual(writes[0][0], "issues/9/comments")
            self.assertIn("papercve:uninitialized", writes[0][1]["body"])

    def test_full_refresh_isolates_subprocess_error_per_issue(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            event_path = Path(tmp) / "event.json"
            event_path.write_text("{}", encoding="utf-8")
            rec_dir = Path(tmp) / "records"
            rec_dir.mkdir()
            f = json.loads((EXAMPLES / "finding.json").read_text(encoding="utf-8"))
            issues = [
                {
                    "number": 10,
                    "id": 100,
                    "user": {"login": "u1", "id": 1},
                    "state": "open",
                    "labels": [],
                    "title": "[audit] Issue 10",
                    "body": record.render(f),
                },
                {
                    "number": 11,
                    "id": 101,
                    "user": {"login": "u2", "id": 2},
                    "state": "open",
                    "labels": [],
                    "title": "[audit] Issue 11",
                    "body": record.render(f),
                },
            ]
            seen: list[int] = []

            def fake_handle(row: dict, *args: object, **kwargs: object) -> None:
                seen.append(row["number"])
                if row["number"] == 10:
                    raise subprocess.CalledProcessError(1, ["gh"])

            def fake_read(path: str, *args: object) -> object:
                if path.startswith("issues?state=all"):
                    return issues
                if path.startswith("issues/comments"):
                    return []
                if path.startswith("issues?state=open"):
                    return []
                raise AssertionError("Unexpected read " + path)

            with (
                patch.dict(
                    os.environ,
                    {"GITHUB_EVENT_PATH": str(event_path), "GITHUB_EVENT_NAME": "schedule", "CASE_NUMBER": ""},
                    clear=False,
                ),
                patch.object(app, "RECORDS", rec_dir),
                patch.object(app, "read", side_effect=fake_read),
                patch.object(app, "handle", side_effect=fake_handle),
            ):
                app.main()
            self.assertEqual(seen, [10, 11])


if __name__ == "__main__":
    unittest.main()
