"""GitHub bookkeeping for PaperCVE audit Issues, /verify receipts, and archive PRs.

Runs in coexistence mode: non-PaperCVE Issues and PRs are left untouched so
standard Human-Slop-Papers bilingual forms and case PRs continue normally.
"""

import html
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / ".agents/skills/papercve/scripts"), str(ROOT / "scripts")]
from record import (  # noqa: E402
    MARK,
    REVIEW,
    SNAPSHOT,
    active,
    archive,
    bind,
    correction,
    current,
    decision,
    decode,
    digest,
    english,
    evidence,
    experiment,
    family,
    final,
    gh,
    group_comments,
    identity,
    locations,
    parse,
    receipts,
    render,
    require,
    review_key,
    revision,
    snapshot,
    version,
)
from upstream import check_version, latest  # noqa: E402

REPO = os.getenv("GITHUB_REPOSITORY")
STATUS = "<!-- papercve:status -->"
INDEX = "<!-- papercve:open -->"
RECORDS = ROOT / ".records"
ARCHIVE_DOCS = frozenset({"findings/README.md", "findings/README.ja.md"})


def read(path, pages=False):
    return gh(REPO, path, pages)


def write(path, data=None, method="POST"):
    cmd = ["gh", "api", "repos/" + REPO + "/" + path, "-X", method]
    if data is not None:
        cmd += ["--input", "-"]
    result = subprocess.run(cmd, input=json.dumps(data), text=True, check=True, stdout=subprocess.PIPE)
    if result.stdout.strip():
        return json.loads(result.stdout)


def is_index(item):
    return item["user"]["login"] == "github-actions[bot]" and (item.get("body") or "").startswith(INDEX)


def has_papercve_body(body):
    """Return True if an Issue body looks like a PaperCVE JSON finding submission."""
    raw = (body or "").strip().replace("\r\n", "\n")
    raw = raw.removeprefix("### Report\n").strip()
    if not (raw.startswith("```json\n") and raw.endswith("\n```")):
        return False
    try:
        obj = decode(raw[8:-4])
    except (ValueError, RecursionError):
        return False
    return isinstance(obj, dict) and obj.get("type") == "finding"


def has_papercve_comments(comments):
    for c in comments or ():
        if c["user"]["login"] != "github-actions[bot]":
            continue
        body = c.get("body") or ""
        if body.startswith((SNAPSHOT + "\n", STATUS + "\n")):
            return True
    return False


def is_papercve_issue(item, comments=None):
    """Identify PaperCVE audit Issues without claiming unrelated bilingual Issues."""
    if not item or "pull_request" in item or is_index(item):
        return False
    title = (item.get("title") or "").strip().lower()
    if title.startswith("[audit]"):
        return True
    if any((l.get("name") or "").startswith("audit:") for l in item.get("labels") or ()):
        return True
    if has_papercve_body(item.get("body")):
        return True
    return has_papercve_comments(comments)


def pr_touches_archive(files):
    return any(
        path.startswith("findings/") and path not in ARCHIVE_DOCS
        for f in files
        for path in (f["filename"], f.get("previous_filename", ""))
    )


def find_index_issue(*, allow_create=False):
    """Locate the bot-owned PaperCVE index Issue without overwriting unrelated Issues."""
    configured = (os.getenv("PAPERCVE_INDEX_ISSUE") or "").strip()
    if configured:
        require(re.fullmatch(r"[1-9]\d*", configured), "PAPERCVE_INDEX_ISSUE must be a positive integer")
        dashboard = read(f"issues/{configured}")
        require(is_index(dashboard), f"Issue #{configured} is not a PaperCVE index Issue")
        return dashboard
    for candidate in read("issues?state=open&per_page=100&sort=created&direction=asc", True):
        if "pull_request" not in candidate and is_index(candidate):
            return candidate
    if allow_create:
        return write(
            "issues",
            {
                "title": "Open reports and impact",
                "body": f"{INDEX}\n**0 unresolved reports**\n",
            },
        )
    return None


def notify_uninitialized(item, comments):
    """Post one notice on a PaperCVE Issue when the records branch is not yet initialized."""
    marker = "<!-- papercve:uninitialized -->"
    if any(
        c["user"]["login"] == "github-actions[bot]" and (c.get("body") or "").startswith(marker)
        for c in (comments or ())
    ):
        return
    write(
        f"issues/{item['number']}/comments",
        {
            "body": (
                f"{marker}\nPaperCVE intake is not initialized yet (`records` branch missing). "
                "See `findings/README.md` to initialize the `records` branch and re-run intake."
            )
        },
    )


def record(item, d, entries, comments, c):
    """Record only the new submission. A rejected comment never becomes valid by accident."""
    n, author = item["number"], c["user"]["id"]
    if any(e["comment"] == c["id"] for e in entries):
        return
    v = parse(c["body"], "verification")
    bind(v, n, d)
    correction(v, author, entries, item["user"]["id"])
    if "supersedes" in v:
        require(v["supersedes"] < c["id"], "choose an earlier verification")
    entry = {
        "comment": c["id"],
        "author": author,
        "created": c["created_at"],
        "verification": v,
        "finding": d,
    }
    who = "Reporter" if author == item["user"]["id"] else "Other account"
    comments.append(
        write(
            f"issues/{n}/comments",
            {
                "body": MARK
                + f"\n{who} · declared {v['relationship']} · {v['verdict']} ({v['scope']}) · [Submission {c['id']}](#issuecomment-{c['id']}) · Unreviewed\n\n"
                + render(entry)
            },
        )
    )
    entries.append(entry)
    entries.sort(key=lambda e: e["comment"])


def source_status(d, selected=None, submission=None):
    """Keep edition and release checks separate from scientific assessment."""
    labels, notes = set(), []
    try:
        tip = latest(d["source"])
        if tip is None:
            labels.add("manual-source")
            notes.append("Check the source and edition manually")
        else:
            require(re.fullmatch(r"[\w.+-]{1,100}", tip), "invalid version")
            notes.append(f"Current source `{tip}`")
            tested = check_version(d, selected) if selected else version(d["source"])
            if tested != tip:
                labels.add("recheck")
                notes.append("Check the current version")
        if "paper" in d:
            paper_tip = latest(d["paper"])
            if paper_tip is None:
                labels.add("manual-paper")
                notes.append("Check the linked paper and errata manually")
            elif paper_tip != version(d["paper"]):
                labels.add("recheck")
                notes.append(f"Check the newer paper v{paper_tip}")
            else:
                notes.append(f"Paper metadata checked for v{paper_tip}")
        checked = selected or submission
        if submission and not selected:
            check_version(d, submission)
        if checked and checked["source"].startswith("https://pypi.org/"):
            published = latest(checked["source"])
            require(re.fullmatch(r"[\w.+-]{1,100}", published), "invalid package release")
            notes.append(f"PyPI `{published}` · check the build separately")
            if version(checked["source"]) != published:
                labels.add("recheck")
    except (OSError, ValueError, KeyError, TypeError, IndexError, subprocess.SubprocessError):
        labels.add("source-hold")
        notes.append("Source, version or publication check pending")
    return labels, " · ".join(notes)


def selected_check(entries, d, review):
    if not review or review["action"] not in ("accept", "resolve"):
        return None
    return next(
        (
            e["verification"]
            for e in active(entries)
            if e["comment"] == review["verification"] and current(e, d)
        ),
        None,
    )


def review_submission(item, d, entries, comments, c):
    """Record a maintainer decision bound to the exact evidence snapshot inspected."""
    user = c["user"]
    require(user["type"] == "User", "a human maintainer must review the evidence")
    permission = read(f"collaborators/{user['login']}/permission")
    require(
        permission["user"]["id"] == user["id"] and permission["role_name"] in ("admin", "maintain"),
        "only a maintainer or administrator can record a decision",
    )
    line, _, reason = c["body"].partition("\n")
    m = re.fullmatch(
        r"/review (accept|resolve|withdraw|reopen) ([0-9a-f]{64})(?: ([1-9][0-9]{0,19}))?", line.strip()
    )
    require(m, "use /review ACTION KEY [verification ID] followed by the reason on a new line")
    action, key, target = m.groups()
    if action != "reopen":
        require(user["id"] != item["user"]["id"], "the reporter must request another reviewer")
        require(
            not any(e["author"] == user["id"] and current(e, d) for e in entries),
            "contributors to this claim must request another reviewer",
        )
    n = item["number"]
    require(
        key == review_key(item, comments, d, entries), "evidence changed, read the latest record and checks"
    )
    require(0 < len(reason.strip()) <= 3000 and "```" not in reason, "explain the decision in English")
    english(reason, "review reason", required=True)
    require(
        bool(target) == (action in ("accept", "resolve")),
        "select one verification for accept or resolve only",
    )
    result = {
        "action": action,
        "key": key,
        "comment": c["id"],
        "reviewer": user["id"],
        "created": c["created_at"],
        "reason": reason.strip(),
        "verification": int(target) if target else None,
    }
    if target:
        v = selected_check(entries, d, result)
        require(
            v
            and v["relationship"] == "separate"
            and v["scope"] == "full"
            and v["verdict"] != "inconclusive",
            "select a current full submission from a separate operator",
        )
        require(
            not any(e["author"] == item["user"]["id"] and e["comment"] == int(target) for e in entries),
            "the reporter cannot supply the separate check",
        )
        flags, _ = source_status(d, v)
        require(not flags & {"recheck", "source-hold"}, "check the current source before review")
        require(action != "resolve" or v["verdict"] == "fixed", "resolution requires a current fix")
    previous = decision(item, comments, d, entries)
    if previous and previous["comment"] >= c["id"]:
        return
    comments.append(
        write(
            f"issues/{n}/comments",
            {
                "body": REVIEW
                + f"\n[Decision by {user['login']}](#issuecomment-{c['id']}) · {action}\n\n"
                + render(result)
            },
        )
    )
    return result


def assessment(item, d, entries, review):
    live = active(entries)
    now = [e for e in live if current(e, d)]
    selected = selected_check(entries, d, review)
    labels, watch = source_status(d, selected, now[-1]["verification"] if now else None)
    # Publication checks determine freshness; only an explicit review determines resolution.
    approved = selected is not None
    objections = [e["comment"] for e in now if e["verification"]["verdict"] == "refuted"]
    past = [e["comment"] for e in live if not current(e, d) and e["verification"]["verdict"] == "refuted"]
    if review and review["action"] == "withdraw":
        state = "withdrawn"
    elif approved and review["action"] == "resolve":
        state = "resolved"
    elif any(l["name"] == "audit:objection" for l in item["labels"]) or (objections and not approved):
        state = "disputed"
    elif approved:
        state = "reviewed"
    else:
        state = "evidence-pending" if now else "needs-repro"
    prior = d["prior"]
    if prior == "not-found" and not approved:
        prior = "unchecked"
    labels.add("prior-" + prior)
    lines = [
        f"**{state}** · Submissions on this claim **{len(now)}** · On file **{len(entries)}** · Reported prior work **{prior}**",
        watch,
    ]
    if objections:
        lines.append("Counterevidence on file " + " ".join(f"[{i}](#issuecomment-{i})" for i in objections))
    if past:
        lines.append("Earlier counterevidence · " + " ".join(f"[{i}](#issuecomment-{i})" for i in past))
    if state == "resolved":
        lines.append(
            f"Fix verified on `{version(selected['source'])}`. A release check alone cannot establish recurrence."
        )
    if review:
        lines.append(f"[Review · {review['action']}](#issuecomment-{review['comment']})")
    return [state, *sorted(labels)], "\n\n".join(lines)


def reports():
    for path in sorted(RECORDS.glob("[0-9]*.json"), key=lambda p: int(p.stem)):
        require(path.stem.isdigit() and not path.is_symlink(), "invalid record path")
        data = json.loads(path.read_text(encoding="utf-8"))
        require(data["issue"] == int(path.stem) and data["schema_version"] == 1, "invalid record")
        yield data


def remember(known, n, d):
    for key in (experiment(d), *locations(d)):
        known[key] = min(known.get(key, n), n)


def related(item, d, known):
    n = item["number"]
    exact = known.get(experiment(d), n)
    if exact < n:
        return exact, True
    match = min(known.get(k, n) for k in locations(d))
    return (match if match < n else None), False


def save_report(item, comments, labels, state):
    # Re-read only bot records from this event; the Git mirror never authorizes a decision.
    d, _ = snapshot(comments)
    n = item["number"]
    links = {}
    entries = receipts(comments, n, d, links=links)
    data = evidence(item, d, entries, comments)
    data.update(state=state, labels=labels, receipt_ids={str(k): v for k, v in links.items()})
    path = RECORDS / f"{n}.json"
    require(not path.is_symlink(), "invalid record path")
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return data


def sync(item, comments, labels, message, state=None):
    path = "issues/" + str(item["number"])
    wanted = {"audit:" + l for l in labels}
    old = {
        l["name"]
        for l in item["labels"]
        if re.fullmatch(r"audit:[a-z-]+", l["name"])
        and l["name"] not in {"audit:objection", "audit:high-impact"}
    }
    prev = next(
        (
            c
            for c in comments
            if c["user"]["login"] == "github-actions[bot]" and c["body"].startswith(STATUS)
        ),
        None,
    )
    text = STATUS + "\n" + message
    if old == wanted and prev and prev["body"] == text and state in (None, item["state"]):
        return True
    fresh = read(path)
    if any(fresh[k] != item[k] for k in ("body", "title", "state")):
        return False
    if wanted - old:
        write(path + "/labels", {"labels": sorted(wanted - old)})
    for label in old - wanted:
        write(path + "/labels/" + label, method="DELETE")
    if not prev:
        write(path + "/comments", {"body": text})
    elif prev["body"] != text:
        write("issues/comments/" + str(prev["id"]), {"body": text}, "PATCH")
    return True


def pr_language(item):
    english(item["title"], "PR title", required=True)
    body = re.sub(r"<!--.*?-->", "", item["body"] or "", flags=re.DOTALL)
    body = re.sub(r"(?m)^## (Summary|Evidence and limitations)\s*$", "", body)
    english(body, "PR description", required=True)


def handle(item, known, event, comments=None):
    n = item["number"]
    path = f"issues/{n}/comments"
    if comments is None:
        comments = read(path + "?per_page=100", True)
    saved, _ = snapshot(comments)
    problem = match = None
    try:
        english(item["title"], "Issue title", required=True)
        d = parse(item["body"])
        match, same = related(item, d, known)
        if same:
            problem = ("duplicate", f"Use #{match} for this experiment.")
    except ValueError as e:
        problem = ("needs-format", f"{e} Edit this Issue in English to retry.")
    if problem:
        d = saved
    elif saved != d:
        fresh = read(f"issues/{n}")
        if any(fresh[k] != item[k] for k in ("body", "title", "state")):
            return "The Issue changed during intake. Check the newer status."
        comments.append(
            write(path, {"body": SNAPSHOT + f"\nUnreviewed report · record `{digest(d)}`\n" + render(d)})
        )
    entries = receipts(comments, n, d or {})
    c = event.get("comment")
    action = event.get("action")
    review = decision(item, comments, d, entries) if d else None
    failure = None
    if c and action != "deleted":
        try:
            require(d, "wait for the first valid report")
            require(
                action == "created" and c["created_at"] == c["updated_at"],
                "post a new comment to correct a record",
            )
            require(
                any(
                    x["id"] == c["id"] and x["body"] == c["body"] and x["user"]["id"] == c["user"]["id"]
                    for x in comments
                ),
                "comment changed or is unavailable",
            )
            if c["body"].startswith("/review"):
                require(not problem, "correct the Issue before reviewing it")
                require(event["sender"]["id"] == c["user"]["id"], "review author mismatch")
                review = review_submission(item, d, entries, comments, c) or review
            else:
                record(item, d, entries, comments, c)
                review = decision(item, comments, d, entries)
        except (ValueError, OSError, KeyError, TypeError, subprocess.SubprocessError) as e:
            reason = str(e)[:220] if isinstance(e, ValueError) else "source or permissions unavailable"
            failure = f"Comment {c['id']} not recorded. {reason}. Check existing receipts before retrying."
            write(path, {"body": failure})
    if not d:
        sync(item, comments, [problem[0]], f"**{problem[0]}** · {problem[1]}")
        return failure or problem[1]
    labels, text = assessment(item, d, entries, review)
    if problem:
        labels.append(problem[0])
        text = f"**{problem[0]}** · {problem[1]} Checks still use the last saved report.\n\n" + text
    elif match:
        text += f"\n\nCompare with #{match} before treating this as a distinct finding."
    text += (
        f"\n\n`{identity(item)['id']}` · revision `{revision(d)}` · record `{digest(d)}`"
        f"\n\nReview key `{review_key(item, comments, d, entries)}`"
        "\n\nUse `/verify` to add evidence. A receipt records a submission. Only explicit reviews decide its use."
    )
    if labels[0] in ("resolved", "withdrawn"):
        state = "closed"
    elif review or saved != d or (c and not failure and action == "created"):
        state = "open"
    else:
        state = item["state"]
    if not sync(item, comments, labels, text, state):
        return "The Issue changed during intake. Check the newer status."
    if item["state"] != state:
        write(f"issues/{n}", {"state": state}, "PATCH")
    save_report(item, comments, labels, state)
    remember(known, n, d)
    print(n, labels)
    return failure or (problem[1] if problem and not c else None)


def check_pr(n, description, files=None):
    if files is None:
        files = read(f"pulls/{n}/files?per_page=100", True)
    if not pr_touches_archive(files):
        return
    require(len(files) == 1 and files[0]["status"] in ("added", "modified"), "one archive at a time")
    f = files[0]
    m = re.fullmatch(r"findings/([1-9]\d*)\.json", f["filename"])
    require(m, "use findings/<issue-number>.json")
    num = int(m[1])
    require(re.search(rf"(?:#|/issues/){num}\b", description), "link the source Issue")
    require(
        not re.search(
            r"(?i)\b(?:clos(?:e[sd]?|ing)|fix(?:e[sd])?|resolv(?:e[sd]?|ing))\s*:?[ \t]+(?:\S*/issues/|[\w.-]+/[\w.-]+)?#?\d+",
            description,
        ),
        "remove automatic Issue closing keywords",
    )
    item = read(f"issues/{num}")
    require("pull_request" not in item, "expected Issue")
    english(item["title"], "Issue title", required=True)
    d = parse(item["body"])
    comments = read(f"issues/{num}/comments?per_page=100", True)
    entries = receipts(comments, num, d)
    expected = archive(item, d, entries, comments)
    labels, _ = assessment(item, d, entries, expected["review"])
    require(not {"source-hold", "recheck"} & set(labels), "upstream must be rechecked before a new archive")
    require(
        not any(
            l["name"] in {"audit:needs-format", "audit:duplicate", "audit:objection"}
            for l in item["labels"]
        ),
        "open evidence gap",
    )
    if set(labels) & {"disputed", "manual-source", "manual-paper"}:
        print(
            "::warning::Archive includes an unresolved objection or requires manual source review. Do not present it as confirmed."
        )
    # Compare Git's blob ID for the exact CLI output without downloading a supplied archive.
    raw = json.dumps(expected, ensure_ascii=False, indent=2) + "\n"
    expected_sha = (
        subprocess.check_output(["git", "hash-object", "--stdin"], input=raw.encode()).decode().strip()
    )
    require(f["sha"] == expected_sha, "regenerate with record.py archive and preserve the final newline")
    print("Matches the reviewed evidence. Check for updates before merging.")


def overview(dashboard, report_items):
    # Escape formatting without dropping comparison signs, exponents or units.
    def plain(text, limit=220):
        text = " ".join(text.split())
        if len(text) > limit:
            excerpt = text[:limit]
            sentence = excerpt.rpartition(". ")[0]
            text = (
                sentence + "." if sentence else (excerpt.rpartition(" ")[0] or excerpt).rstrip(",;") + "…"
            )
        value = html.escape(text, quote=False)
        return re.sub(r"[\\|`*_@\[\]#!~]", lambda m: f"&#{ord(m[0])};", value)

    def comparison(pair):
        result = f"{pair['observed']} vs {pair['control']}"
        if "metric" in pair:
            result = f"{pair['metric']} · {result} {pair['unit']} (n={pair['n']})"
        return plain(result, 200)

    states = {
        "disputed": "Disputed",
        "source-hold": "Source check pending",
        "recheck": "Recheck current version",
        "evidence-pending": "Checks awaiting review",
        "needs-repro": "Awaiting replication",
        "manual-source": "Check source manually",
        "manual-paper": "Check paper manually",
    }
    prior = {
        "known": "Reported known",
        "related": "Reported related",
        "not-found": "No match reported",
        "unchecked": "Search incomplete",
    }
    rows = []
    for item in report_items:
        n = item["issue"]
        d = item["finding"]
        url = f"https://github.com/{REPO}/issues/{n}"
        link = f"{url}#issuecomment-{item['snapshot_id']}"
        review = item["review"]
        if final(item, review):
            continue
        entries = item["verifications"]
        labels = set(item["labels"])
        status = [s for k, s in states.items() if k in labels]
        if labels & {"needs-format", "duplicate"}:
            status.insert(0, "Edit rejected, showing last saved report")
        if item["state"] == "closed":
            status.insert(0, "Closed without confirmed resolution")
        if review:
            status.insert(0, f"[Decision · {review['action']}]({url}#issuecomment-{review['comment']})")
        checks = active(entries)
        now = [e for e in checks if current(e, d)]
        past = sum(not current(e, d) and e["verification"]["verdict"] == "refuted" for e in checks)
        if past:
            status.append(f"Earlier counterevidence · {past}")
        last = ""
        if checks:
            e = (now or checks)[-1]
            v = e["verification"]
            who = "Self-check" if e["author"] == item["reporter"] else "Other account"
            label = (
                f"{who} reported {v['verdict']} ({v.get('scope', 'unspecified')})"
                if now
                else "Earlier claim only"
            )
            receipt = item["receipt_ids"][str(e["comment"])]
            last = f"<br>[{label}]({url}#issuecomment-{receipt})"
            if now and "comparison" in v:
                last += "<br>Compare with " + comparison(v["comparison"])
        category = prior[d["prior"]]
        if d["prior"] == "not-found" and not selected_check(entries, d, review):
            category = "Search unreviewed"
        when = d["search"]["date"] if d.get("search") else "No search"
        source = family(d["source"]).removeprefix("https://").removeprefix("github.com/")
        rows.append(
            f"| #{n} [{plain(source, 55)}]({link})<br>{item['id']}<br>{plain(d['location'].split(';')[0], 100)}"
            f"<br>**{category}** · {when} "
            f"| **{comparison(d['comparison'])}**<br>{plain(d['contribution'], 260)} "
            f"| {plain(d['impact'], 210)}<br>**Limit** · {plain(d['limits'], 175)} "
            f"| {'<br>'.join(status) or 'Processing'}{last} |"
        )
    publish_index(dashboard, rows)


def publish_index(dashboard, rows):
    # Keep whole rows together; continuations live as comments on the same index Issue.
    header = (
        "| Report and prior work | Observed vs control | Impact and limits | Follow-up |\n|---|---|---|---|"
    )
    pages = [header]
    for row in rows:
        if len(pages[-1]) + len(row) > 61000:
            pages.append(header)
        pages[-1] += "\n" + row
    title = "Open reports and impact"
    require(is_index(dashboard), "check the reports index before publishing")
    n = dashboard["number"]
    marker = "<!-- papercve:page -->"
    more = []
    if len(pages) > 1 or marker in dashboard["body"]:
        more = [
            c
            for c in read(f"issues/{n}/comments?per_page=100", True)
            if c["user"]["login"] == "github-actions[bot]" and c["body"].startswith(marker)
        ]
    for i in range(1, max(len(pages), len(more) + 1)):
        body = (
            marker
            + "\n"
            + (
                f"Page {i + 1} of {len(pages)}\n\n{pages[i]}"
                if i < len(pages)
                else f"See the current index in #{n}."
            )
        )
        if i > len(more):
            more.append(write(f"issues/{n}/comments", {"body": body}))
        elif more[i - 1]["body"] != body:
            write(f"issues/comments/{more[i - 1]['id']}", {"body": body}, "PATCH")
    nav = ""
    if len(pages) > 1:
        nav = (
            marker
            + "\n"
            + " · ".join(f"[Page {i + 2}]({c['html_url']})" for i, c in enumerate(more[: len(pages) - 1]))
            + "\n\n"
        )
    noun = "report" if len(rows) == 1 else "reports"
    text = (
        f"{INDEX}\n**{len(rows)} unresolved {noun}** · Measurements, search coverage and independence are self-reported. "
        "Follow each report link for the evidence, search terms and coverage. No match does not establish novelty.\n\n"
        + nav
        + pages[0]
    )
    if dashboard["body"] != text or dashboard["title"] != title:
        write(f"issues/{n}", {"title": title, "body": text}, "PATCH")


def main():
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    event_name = os.getenv("GITHUB_EVENT_NAME") or ""
    if event_name in ("pull_request_review", "pull_request_review_comment"):
        pr = event.get("pull_request")
        if not pr:
            return
        files = read(f"pulls/{pr['number']}/files?per_page=100", True)
        if not pr_touches_archive(files):
            return
        text = (event.get("review") or event.get("comment") or {}).get("body")
        if text:
            english(text, "review")
        return
    target = os.getenv("CASE_NUMBER") or (event.get("issue") or event.get("pull_request") or {}).get(
        "number"
    )
    item = read(f"issues/{int(target)}") if target else None
    if event.get("action") in {"labeled", "unlabeled"} and not event.get("label", {}).get(
        "name", ""
    ).startswith("audit:"):
        return
    if item and "pull_request" in item:
        if item["state"] != "open":
            return
        files = read(f"pulls/{item['number']}/files?per_page=100", True)
        if not pr_touches_archive(files):
            return
        if "comment" in event:
            c = event["comment"]
            if event["action"] != "deleted":
                try:
                    english(c.get("body"), "comment")
                except ValueError as e:
                    write(f"issues/{item['number']}/comments", {"body": f"{e} Comment not accepted."})
                    raise
            return
        try:
            pr_language(item)
        except ValueError as e:
            write(
                f"issues/{item['number']}/comments",
                {"body": f"{e} Edit the PR in English to retry."},
            )
            raise
        return check_pr(item["number"], item["title"] + "\n" + (item.get("body") or ""), files=files)
    if item and is_index(item):
        return
    comments = None
    if item:
        if not is_papercve_issue(item):
            if item.get("comments", 0):
                comments = read(f"issues/{item['number']}/comments?per_page=100", True)
            if not is_papercve_issue(item, comments):
                return
        if "comment" in event:
            c = event["comment"]
            if not (c.get("body") or "").startswith(("/verify", "/review")):
                if event["action"] != "deleted":
                    try:
                        english(c.get("body"), "comment")
                    except ValueError as e:
                        write(f"issues/{item['number']}/comments", {"body": f"{e} Comment not accepted."})
                        raise
                return
    if not RECORDS.is_dir():
        if item:
            if comments is None:
                comments = read(f"issues/{item['number']}/comments?per_page=100", True)
            notify_uninitialized(item, comments)
        require(False, "check out the records branch before intake")
    known = {}
    rejection = None
    if item:
        for data in reports():
            remember(known, data["issue"], data["finding"])
        rejection = handle(item, known, event, comments=comments)
    else:
        cases = read("issues?state=all&per_page=100&sort=created&direction=asc", True)
        grouped = group_comments(read("issues/comments?per_page=100", True))
        for row in cases:
            try:
                row_comments = grouped.get(row["number"], [])
                if is_papercve_issue(row, row_comments):
                    handle(row, known, event, row_comments)
            except (ValueError, KeyError, TypeError, RecursionError, OSError, subprocess.SubprocessError) as exc:
                print(f"::warning::Skipping Issue #{row.get('number')}: {exc}")
    init_index = (os.getenv("PAPERCVE_INIT_INDEX") or "").strip().lower() == "true"
    dashboard = find_index_issue(allow_create=init_index and event_name == "workflow_dispatch")
    if dashboard is not None:
        overview(dashboard, reports())
    else:
        print("PaperCVE index Issue not found; skipping dashboard update.")
    if rejection and item and event.get("action") in ("opened", "reopened", "edited", "created"):
        raise SystemExit(rejection)


if __name__ == "__main__":
    main()
