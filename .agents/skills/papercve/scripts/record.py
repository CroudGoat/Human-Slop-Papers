"""Portable, read-only helper. Requires only Python 3.10+, and gh for GitHub reads."""

import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import unicodedata
from datetime import date
from pathlib import Path

try:
    import pycld2
except ImportError:
    if os.getenv("PAPERCVE_REQUIRE_CLD2") == "1":
        raise
    pycld2 = None  # Offline drafts still get the script check. PaperCVE CI requires pycld2.

REVIEW = "<!-- papercve:review:v1 -->"
SNAPSHOT = "<!-- papercve:finding:v1 -->"
MARK = "<!-- papercve:receipt:v1 -->"
FENCE = "```"
COMMON = {
    "evidence",
    "comparison",
    "source",
    "environment",
    "reproduce",
    "observed",
    "control",
    "limits",
    "agent",
}
FINDING = COMMON | {
    "location",
    "expected",
    "impact",
    "prior",
    "search",
    "references",
    "contribution",
}
VERIFICATION = COMMON | {"issue", "revision", "verdict", "relationship", "scope"}
PIN = re.compile(
    r"https://(?:github\.com/[\w.-]+/[\w.-]+/(?:blob|tree|commit)/[a-f0-9]{40}(?:/[\w./+%-]+)?(?:#L\d+(?:-L\d+)?)?"
    r"|arxiv\.org/abs/\d{4}\.\d{4,5}v[1-9]\d*"
    r"|huggingface\.co/(?:datasets/)?[\w.-]+/[\w.-]+/(?:blob|tree)/[a-f0-9]{40}(?:/[\w./+%-]+)?"
    r"|pypi\.org/project/[\w.-]+/\d[\w.+-]*/?)"
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


class LanguageError(ValueError):
    pass


class UnclearLanguage(ValueError):
    pass


def english(value, field, *, required=False):
    """Check human prose independently of the JSON keys, URLs and Markdown template."""
    text = unicodedata.normalize("NFKC", value or "")
    text = re.sub(r"https?://\S+|\b[0-9a-f]{32,64}\b", " ", text)
    text = text.removeprefix("[audit]").strip()
    problem = f"English only. Rewrite the {field} in clear English and link to non-English source material."
    if required and not re.search("[a-zA-Z]{2}", text):
        raise LanguageError(problem)
    for line in text.splitlines():
        words = re.findall(r"[^\W\d_]+", line)
        for word in words:
            if any(
                "LATIN" not in unicodedata.name(ch, "") and not ("α" <= ch.lower() <= "ω") for ch in word
            ):
                raise LanguageError(problem)
            if re.search(r"[Α-Ωα-ω]{2,}", word):
                raise LanguageError(problem)
        # A detector trained on sentences misclassifies bare assignments and calls.
        # Still check scripts above, and leave strings, comments and prose to the detector.
        if field == "reproduce" and re.fullmatch(
            r"(?:def\s+\w+\([^)]*\):|[\w.]+\s*(?:\(.*\)|=\s*[\[({].*[\])}]))", line.strip()
        ):
            tokens = re.sub(r"\b(?:def|for|in|if|else)\b", " ", line)
            if not re.search(r"""["'#`]|//|\b[^\W\d_]{2,}\s+[^\W\d_]{2,}\b""", tokens):
                continue
        # Treat an identifier as data. Judge the surrounding prose on its own.
        prose = re.sub(r"\b(?:[a-zA-Z]\w*_\w+|[A-Z]{2,}[a-z]\w*|[A-Z]{2,}\d+)\b", " ", line)
        if len(words) == 1 and words[0].isupper() and len(words[0]) <= 5 and not required:
            continue
        if not pycld2 or not re.search(r"[A-Za-z]{2}", prose):
            continue
        try:
            reliable, _, languages = pycld2.detect(prose.lower(), isPlainText=True)
            if not reliable:
                languages = pycld2.detect(prose.lower(), isPlainText=True, bestEffort=True)[2]
        except pycld2.error:
            raise LanguageError(problem) from None
        if any(lang not in ("en", "un") for _, lang, _, _ in languages):
            raise LanguageError(problem)
        if (languages[0][1] == "un" and prose == line) or (
            not reliable
            and len(words) <= 2
            and prose == line
            and (required or field not in ("agent", "environment", "location", "metric"))
            and not re.search(r"\d|`", line)
        ):
            raise UnclearLanguage(f"Use a complete English sentence for {field}. Language unclear.")


def measured(c):
    """Check the transport format. Interpretation belongs to a reviewer."""
    require(isinstance(c, dict), "comparison must be an object")
    pair = {"observed", "control"}
    if c.keys() == pair:
        for k in pair:
            require(
                isinstance(c[k], str) and c[k].strip() and len(c[k]) <= 500 and FENCE not in c[k],
                "give both exact outputs",
            )
            english(c[k], "metric")
        return
    require(c.keys() == pair | {"metric", "unit", "n"}, "use both outputs or a numeric comparison")
    require(type(c["n"]) is int and c["n"] > 0, "n must be a positive sample size")
    for k in ("metric", "unit"):
        require(
            isinstance(c[k], str) and c[k].strip() and len(c[k]) <= 120 and FENCE not in c[k],
            f"specify the {k}",
        )
        english(c[k], "metric")
    for k in pair:
        v = c[k]
        require(type(v) in (int, float) and abs(v) < 1e308 and math.isfinite(v), "finite values required")


def locations(d):
    source = d["source"]
    yield family(source), "location", d["location"].casefold()
    if "#L" in source:
        yield family(source), "line", source.split(version(source), 1)[-1]


def candidate(d, other):
    return bool(set(locations(d)).intersection(locations(other)))


def experiment(d):
    # Commentary alone cannot create a new experiment.
    return digest(
        [d.get(k) for k in ("source", "location", "environment", "reproduce", "expected", "evidence")]
    )


def identical(d, other):
    return experiment(d) == experiment(other)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate JSON key")
    return result


def decode(raw):
    require(len(raw.encode()) <= 12000, "maximum 12000 bytes")
    try:
        obj = json.loads(raw, object_pairs_hook=unique)
    except RecursionError:
        raise ValueError("JSON nesting too deep") from None
    require(isinstance(obj, dict), "one JSON object required")
    return obj


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def revision(obj):
    # Bind measurements, conditions and scope. Correcting attribution/search does not retarget a check.
    return digest(
        {
            k: obj[k]
            for k in (
                "source",
                "paper",
                "location",
                "environment",
                "reproduce",
                "expected",
                "observed",
                "control",
                "limits",
                "comparison",
                "evidence",
            )
            if k in obj
        }
    )


def manual(source):
    return not PIN.fullmatch(source)


def source_ok(source):
    if PIN.fullmatch(source):
        return ".." not in source
    host = re.fullmatch(r"https://([A-Za-z0-9.-]+\.[a-zA-Z]{2,})/[^\s]+", source)
    return host and host[1].lower().removeprefix("www.") not in {
        "github.com",
        "arxiv.org",
        "huggingface.co",
        "pypi.org",
    }


def valid(d, kind):
    require(d.get("type") == kind, "type must be " + kind)
    keys = FINDING if kind == "finding" else VERIFICATION
    extra = {"type"}
    if kind == "finding" and "paper" in d:
        paper = d["paper"]
        require(
            isinstance(paper, str)
            and source_ok(paper)
            and (manual(paper) or paper.startswith("https://arxiv.org/abs/")),
            "pin the paper edition",
        )
        extra.add("paper")
    if kind == "verification":
        require(
            d.get("relationship") in ("separate", "shared", "unknown"),
            "declare relationship: separate, shared or unknown",
        )
        require(d.get("scope") in ("full", "partial"), "declare scope: full or partial")
        if d.get("verdict") in ("fixed", "refuted"):
            require(d["scope"] == "full", "a fix or refutation must address the claim itself")
        if "supersedes" in d:
            keys = keys | {"supersedes", "reason"}
            require(type(d["supersedes"]) is int and d["supersedes"] > 0, "use the original comment ID")
        if d.get("verdict") == "fixed":
            keys = keys | {"fix", "metric", "before", "after"}
            for k in ("before", "after"):
                v = d.get(k)
                require(
                    type(v) in (float, int) and abs(v) < 1e308 and math.isfinite(v),
                    "fixed requires finite numeric before and after values",
                )
            require(d["before"] != d["after"], "no measured change")
            pair = d.get("comparison")
            require(
                isinstance(pair, dict)
                and d["before"] == pair.get("observed")
                and d["after"] == pair.get("control")
                and d.get("metric") == pair.get("metric"),
                "use the comparison metric and the same before/after pair",
            )
    withdrawal = d.get("verdict") == "inconclusive" and "supersedes" in d and "comparison" not in d
    if withdrawal:
        keys = keys - {"comparison"}
    require(keys <= d.keys(), "missing: " + ", ".join(sorted(keys - d.keys())))
    require(not d.keys() - keys - extra, "unexpected fields")
    for k in keys - {
        "search",
        "comparison",
        "issue",
        "references",
        "supersedes",
        "before",
        "after",
    }:
        v = d[k]
        require(
            isinstance(v, str)
            and v.strip()
            and v == v.strip()
            and len(v) <= 3000
            and FENCE not in v
            and v.lower() not in ("todo", "tbd", "...", "n/a"),
            "invalid: " + k,
        )
        if k not in {"source", "fix", "revision", "verdict", "prior", "relationship", "scope"}:
            english(v, k)
    require(source_ok(d["source"]), "use a pinned version or an HTTPS paper URL")
    if not withdrawal:
        measured(d["comparison"])
    if kind == "finding":
        prior, refs, search = d["prior"], d["references"], d["search"]
        require(
            isinstance(refs, list)
            and all(isinstance(u, str) and re.fullmatch(r"https://[\w.-]+/\S+", u) for u in refs),
            "references must be HTTPS URLs",
        )
        require(prior in ("known", "related", "not-found", "unchecked"), "specify prior work")
        if prior in ("known", "related"):
            require(refs, "link the earlier work")
        if search is None:
            require(prior == "unchecked", "use unchecked for a missing search")
        else:
            require(
                isinstance(search, dict) and search.keys() == {"date", "sources", "terms", "limits"},
                "search requires date, sources, terms and limits",
            )
            when = search["date"]
            require(
                isinstance(when, str)
                and re.fullmatch(r"\d{4}-\d{2}-\d{2}", when)
                and date.fromisoformat(when) <= date.today(),
                "give a search date in YYYY-MM-DD",
            )
            for k in ("sources", "terms", "limits"):
                text = search[k]
                require(
                    isinstance(text, str) and text.strip() and FENCE not in text, f"describe search {k}"
                )
                english(text, "search " + k, required=True)
    else:
        require(
            type(d["issue"]) is int and d["issue"] > 0 and re.fullmatch("[a-f0-9]{64}", d["revision"]),
            "invalid issue or revision",
        )
        require(d["verdict"] in ("reproduced", "refuted", "inconclusive", "fixed"), "invalid verdict")
        if d["verdict"] == "fixed":
            require(
                PIN.fullmatch(d["fix"])
                and ".." not in d["fix"]
                and family(d["fix"]) == family(d["source"]),
                "pin the fix in the tested project",
            )
    require(len(render(d).encode()) <= 12000, "formatted body exceeds 12000 bytes")
    return d


def render(obj):
    return FENCE + "json\n" + json.dumps(obj, ensure_ascii=False, indent=2) + "\n" + FENCE


def parse(body, kind="finding"):
    raw = (body or "").strip().replace("\r\n", "\n")
    if kind == "verification":
        require(raw.startswith("/verify\n"), "expected /verify on first line")
        raw = raw[len("/verify") :].strip()
    else:
        raw = raw.removeprefix("### Report\n").strip()
    require(
        raw.startswith(FENCE + "json\n") and raw.endswith("\n" + FENCE),
        "expected one fenced json block",
    )
    return valid(decode(raw[8:-4]), kind)


def family(url):
    if manual(url):
        return url.split("#")[0]
    if url.startswith("https://arxiv.org/abs/"):
        return url.rsplit("v", 1)[0]
    if url.startswith("https://pypi.org/project/"):
        return url.rstrip("/").rsplit("/", 1)[0].lower()
    return re.split(r"/(?:blob|tree|commit)/", url, maxsplit=1)[0].lower()


def version(url):
    if manual(url):
        return url
    if url.startswith("https://arxiv.org/abs/"):
        return url.rsplit("v", 1)[1]
    if url.startswith("https://pypi.org/project/"):
        return url.rstrip("/").rsplit("/", 1)[1]
    return re.split(r"/(?:blob|tree|commit)/", url, maxsplit=1)[1].split("/")[0].split("#")[0]


def bind(d, number, finding):
    require(d["issue"] == number and d["revision"] == revision(finding), "wrong issue or stale revision")
    origin, tested = finding["source"], d["source"]
    package = origin.startswith("https://github.com/") and tested.startswith("https://pypi.org/project/")
    require(
        family(tested) == family(origin) or package,
        "tested source must be the same project or its PyPI release",
    )
    if d["verdict"] == "fixed":
        require(not package and not manual(origin), "use project revisions to document the fix")
        require(
            version(d["fix"]) != version(origin) and version(tested) != version(origin),
            "fix requires a new version",
        )


def active(entries):
    replaced = {e["verification"].get("supersedes") for e in entries}
    return [e for e in entries if e["comment"] not in replaced]


def correction(v, author, entries, reporter=None):
    if author == reporter:
        require(v["relationship"] != "separate", "use shared for a reporter self-check")
    for entry in entries:
        old = entry["verification"]
        if old["revision"] != v["revision"] or (family(old["source"]), version(old["source"])) != (
            family(v["source"]),
            version(v["source"]),
        ):
            continue
        if v.get("supersedes") == entry["comment"]:
            continue
        # Different operators can independently see the same outcome. Compare provenance
        # for resubmissions by one actor, never the values or choice of denominator.
        if entry["author"] == author:
            require(
                any(old.get(k) != v.get(k) for k in ("evidence", "environment", "reproduce")),
                f"same run as #issuecomment-{entry['comment']}, use supersedes to correct it",
            )

    if "supersedes" in v:
        require(
            any(e["author"] == author and e["comment"] == v["supersedes"] for e in active(entries)),
            "supersedes must identify your own active verification on this issue",
        )


def snapshot(comments):
    for c in reversed(comments):
        body = c.get("body") or ""
        if c["user"]["login"] == "github-actions[bot]" and body.startswith(SNAPSHOT + "\n"):
            if c.get("created_at") != c.get("updated_at"):
                continue
            # Read the stored record under its original rules even after validation changes.
            try:
                _, meta, block = body.split("\n", 2)
                d = decode(block.removeprefix(FENCE + "json\n").removesuffix(FENCE))
                if meta.endswith(f"`{digest(d)}`"):
                    return d, c["id"]
            except ValueError:
                continue
    return None, None


def identity(item):
    # GitHub's numeric Issue ID is independent of the repository path and local Issue number.
    return {
        "schema_version": 1,
        "id": f"PaperCVE-{item['id']}",
        "issue_id": item["id"],
        "issue": item["number"],
    }


def review_key(item, comments, finding, entries):
    # A later snapshot with identical text is still a different submission.
    return digest([item["id"], snapshot(comments)[1], finding, entries])


def decision(item, comments, finding, entries):
    """Read the latest recorded decision for this exact evidence, never Issue labels."""
    for c in reversed(comments):
        body = c.get("body") or ""
        if c["user"]["login"] != "github-actions[bot]" or not body.startswith(REVIEW + "\n"):
            continue
        if c.get("created_at") != c.get("updated_at"):
            return None
        try:
            review = decode(body.split(FENCE + "json\n", 1)[1].rsplit(FENCE, 1)[0])
            if review["key"] == review_key(item, comments, finding, entries):
                return review
        except (ValueError, KeyError, IndexError):
            pass
        return None
    return None


def final(item, review):
    return bool(item["state"] == "closed" and review and review["action"] in ("resolve", "withdraw"))


def current(e, finding):
    return not e.get("historical") and e.get("claim", e["verification"]["revision"]) == revision(finding)


def gh(repo, path, pages=False):
    require(re.fullmatch(r"[\w.-]+/[\w.-]+", repo) and ".." not in repo, "specify OWNER/REPO")
    cmd = ["gh", "api", f"repos/{repo}/{path}"]
    if pages:
        cmd += ["--paginate", "--slurp"]
    data = json.loads(subprocess.check_output(cmd))
    return [i for page in data for i in page] if pages else data


def group_comments(comments):
    # GitHub returns a repository-wide stream. Restore chronological order within each discussion.
    groups = {}
    for c in comments:
        if c["user"]["login"] == "github-actions[bot]":
            number = int(c["issue_url"].rsplit("/", 1)[1])
            groups.setdefault(number, []).append(c)
    for group in groups.values():
        group.sort(key=lambda c: c["id"])
    return groups


def receipts(comments, number, finding, links=None):
    records = {}
    for c in comments:
        body = c.get("body") or ""
        if c["user"]["login"] != "github-actions[bot]" or not body.startswith(MARK + "\n"):
            continue
        try:
            entry = json.loads(body.split(FENCE + "json\n", 1)[1].rsplit("\n" + FENCE, 1)[0])
            v = entry["verification"]
            if v["issue"] != number:
                continue
            if c.get("created_at") != c.get("updated_at"):
                entry["historical"] = True
            # Earlier receipts may lack the tested claim. Only attach an exact revision match.
            if v["revision"] == digest(finding) and "claim" not in entry:
                entry["claim"] = revision(finding)
            if finding and current(entry, finding) and "finding" not in entry:
                entry["finding"] = finding
            records[entry["comment"]] = entry
            if links is not None:
                links[entry["comment"]] = c["id"]
        except (IndexError, ValueError, KeyError, TypeError):
            continue
    return [records[k] for k in sorted(records)]


def evidence(issue, finding, entries, comments):
    require(snapshot(comments)[0] == finding, "wait for the latest finding receipt")
    return {
        **identity(issue),
        "snapshot_id": snapshot(comments)[1],
        "reporter": issue["user"]["id"],
        "revision": revision(finding),
        "finding": finding,
        "verifications": entries,
        "review": decision(issue, comments, finding, entries),
    }


def archive(issue, finding, entries, comments):
    data = evidence(issue, finding, entries, comments)
    require(
        data["review"] and data["review"]["action"] in ("accept", "resolve"),
        "review of the current report and evidence is required before archival",
    )
    return data


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["check", "body", "queue", "brief", "archive"])
    p.add_argument("target", nargs="?")
    p.add_argument("--title", help="also validate the outgoing Issue title")
    p.add_argument("-R", "--repo", default="")
    args = p.parse_args()
    if args.action in ("check", "body"):
        if not args.target:
            p.error("JSON path required")
        if not pycld2:
            print("Partial language check only. CI uses pycld2.", file=sys.stderr)
        if args.title:
            english(args.title, "Issue title", required=True)
        d = decode(Path(args.target).read_text(encoding="utf-8"))
        verify = d.get("type") == "verification"
        valid(d, "verification" if verify else "finding")
        if args.repo and verify:
            item = gh(args.repo, f"issues/{d['issue']}")
            require("pull_request" not in item, "choose an Issue")
            comments = gh(args.repo, f"issues/{d['issue']}/comments?per_page=100", True)
            finding, _ = snapshot(comments)
            require(finding, "wait for a saved report")
            bind(d, d["issue"], finding)
            entries = receipts(comments, d["issue"], finding)
            actor = int(subprocess.check_output(["gh", "api", "user", "--jq", ".id"]))
            correction(d, actor, entries, item["user"]["id"])
        elif args.repo:
            for item in gh(args.repo, "issues?state=all&per_page=100", True):
                if "pull_request" in item:
                    continue
                try:
                    other = parse(item["body"])
                except ValueError:
                    if not item.get("comments"):
                        continue
                    other, _ = snapshot(
                        gh(args.repo, f"issues/{item['number']}/comments?per_page=100", True)
                    )
                    if not other:
                        continue
                if candidate(d, other):
                    hint = f"Check related {item['state']} Issue #{item['number']} before posting."
                    require(not identical(d, other), hint + " Same evidence.")
                    print(hint, file=sys.stderr)
        if args.action == "body":
            print(("/verify\n" if verify else "") + render(d))
        else:
            print("valid format", d["revision"] if verify else revision(d), "record", digest(d))
        return
    if args.action == "queue":
        items = gh(args.repo, "issues?state=all&per_page=100&sort=created&direction=asc", True)

        def priority(i):
            labels = {v["name"] for v in i["labels"]}
            if labels & {"audit:disputed", "audit:objection"}:
                return 0
            if {"audit:high-impact", "audit:needs-repro"} <= labels:
                return 1
            if "audit:recheck" in labels:
                return 2
            return 3 if "audit:needs-repro" in labels else 4

        actor = int(subprocess.check_output(["gh", "api", "user", "--jq", ".id"]))
        items.sort(key=lambda i: (priority(i), i["user"]["id"] == actor, i["updated_at"]))
        grouped = group_comments(gh(args.repo, "issues/comments?per_page=100", True))
    else:
        if not args.target or not args.target.isdigit():
            p.error("issue number required")
        items = [gh(args.repo, "issues/" + args.target)]
    for i in items:
        if "pull_request" in i:
            require(args.action == "queue", "use the original Issue")
            continue
        n = i["number"]
        if args.action == "queue" and not i.get("comments", 1):
            continue
        comments = (
            grouped.get(n, [])
            if args.action == "queue"
            else gh(args.repo, f"issues/{n}/comments?per_page=100", True)
        )
        d, _ = snapshot(comments)
        if not d and args.action == "queue":
            continue
        require(d, "wait for a saved report")
        entries = receipts(comments, n, d)
        if args.action == "queue" and final(i, decision(i, comments, d, entries)):
            continue
        if args.action == "archive":
            require(parse(i["body"]) == d, "wait for the report to be corrected or recorded")
            out = archive(i, d, entries, comments)
        else:
            out = {
                **identity(i),
                "revision": revision(d),
                "source": d["source"],
                "location": d["location"],
                "environment": d["environment"],
                **({"paper": d["paper"]} if "paper" in d else {}),
            }
            if args.action == "queue":
                out["reporter"] = i["user"]["id"]
                out["own_report"] = i["user"]["id"] == actor
                out["labels"] = [v["name"] for v in i["labels"] if v["name"].startswith("audit:")]
        print(json.dumps(out, ensure_ascii=False, indent=None if args.action == "queue" else 2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error))
