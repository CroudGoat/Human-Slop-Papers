"""Look up a public arXiv ID via mekiki without forwarding report text or credentials."""

import json
import os
import re
import subprocess
from pathlib import Path

WORKFLOW_PATH = Path(".github/workflows/papercve-intake.yml")


def lookup(source, binary="mekiki"):
    """Verify arXiv existence, retraction, withdrawal, and correction status."""
    match = re.fullmatch(r"https://arxiv.org/abs/(\d{4}\.\d{4,5})v([1-9]\d*)", source)
    if not match:
        return "manual", "Source requires separate review."
    target = match[1] + "v" + match[2]
    try:
        result = subprocess.run(
            [binary, "paper", target, "--json"],
            timeout=60,
            text=True,
            capture_output=True,
            env={k: os.environ[k] for k in ("PATH", "HOME", "TMPDIR") if k in os.environ},
        )
        data = json.loads(result.stdout)
        checks = {r["name"]: r["status"] for r in data["checks"]}
        required = (
            "existence",
            "retraction_status",
            "withdrawal_status",
            "correction_status",
        )
        if data.get("target") != target or (data.get("paper") or {}).get("arxiv_id") != match[1]:
            return "hold", "paper:identifier-unconfirmed"
        status = " ".join(f"{k}={checks.get(k, 'unknown')}" for k in required)
        if (
            result.returncode
            or data.get("status") != "Pass"
            or not all(checks.get(k) == "Pass" for k in required)
        ):
            return "hold", "paper:check-publication-status"
        return (
            "matched",
            f"mekiki {target}: {status}. Version and claims require review.",
        )
    except (
        OSError,
        subprocess.TimeoutExpired,
        ValueError,
        KeyError,
        AttributeError,
        TypeError,
    ):
        return "hold", "paper:lookup-unavailable"


def verify_pinned_release(release_json: Path, workflow_path: Path = WORKFLOW_PATH) -> tuple[str, str]:
    """Verify the latest mekiki release asset and SHA-256 match the pinned workflow."""
    data = json.loads(release_json.read_text(encoding="utf-8"))
    name = "mekiki-" + data["tag_name"] + "-x86_64-unknown-linux-gnu"
    digest = next(a["digest"] for a in data["assets"] if a["name"] == name + ".tar.gz")
    body = workflow_path.read_text(encoding="utf-8")
    if (
        name not in body
        or not re.fullmatch(r"sha256:[a-f0-9]{64}", digest)
        or digest[7:] not in body
    ):
        raise SystemExit(
            f"Review the new distribution, check paper JSON and update {workflow_path.name} in a PR."
        )
    return name, digest


if __name__ == "__main__":
    import sys

    name, digest = verify_pinned_release(Path(sys.argv[1]))
    print(name, digest)
