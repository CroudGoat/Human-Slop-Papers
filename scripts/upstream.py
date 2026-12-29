"""Query known metadata services only without fetching arbitrary URLs or running code."""

import json
import os
import re
import sys
from functools import cache
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, unquote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
_SKILL_SCRIPTS = str(ROOT / ".agents/skills/papercve/scripts")
if _SKILL_SCRIPTS not in sys.path:
    sys.path.insert(0, _SKILL_SCRIPTS)

from paper import lookup  # noqa: E402
from record import family, manual, require, version  # noqa: E402


def get(url, *, raw=False):
    req = Request(url)
    if url.startswith("https://api.github.com/") and os.getenv("GH_TOKEN"):
        req.add_unredirected_header("Authorization", "Bearer " + os.environ["GH_TOKEN"])
    with urlopen(req, timeout=20) as r:
        if raw:
            return r.read(500000).decode()
        return json.load(r)


def github(base):
    return "https://api.github.com/repos/" + base.removeprefix("https://github.com/")


@cache
def release(base):
    api = github(base)
    try:
        tag = get(api + "/releases/latest")["tag_name"]
    except HTTPError as e:
        if e.code != 404:
            raise
        tag = "HEAD"
    return tag, get(api + "/commits/" + quote(tag, safe=""))["sha"]


def pypi(base):
    return "https://pypi.org/pypi/" + base.split("/")[-1]


def hf(base):
    path = base.removeprefix("https://huggingface.co/")
    return "https://huggingface.co/api/" + (path if path.startswith("datasets/") else "models/" + path)


def arxiv(url):
    page = get(url, raw=True)
    active = re.search(r"<strong>\[v(\d+)\]</strong>", page)
    require(active, "arXiv version unavailable")
    return active[1]


@cache
def exists(source):
    if manual(source):
        return
    base, rev = family(source), version(source)
    if base.startswith("https://github.com/"):
        api = github(base)
        require(get(api + "/commits/" + rev)["sha"] == rev, "commit mismatch")
        if "/blob/" in source or "/tree/" in source:
            path = unquote(source.partition("/" + rev)[2].split("#")[0].lstrip("/"))
            require(".." not in path, "invalid source path")
            if path:
                get(api + "/contents/" + quote(path) + "?ref=" + rev)
    elif base.startswith("https://huggingface.co/"):
        meta = get(hf(base) + "/revision/" + rev)
        require(meta["sha"] == rev, "dataset/model version mismatch")
        if "/blob/" in source:
            path = unquote(source.split("/" + rev + "/")[-1])
            require(any(f["rfilename"] == path for f in meta["siblings"]), "file not found")
    elif base.startswith("https://pypi.org/"):
        data = get(pypi(base) + "/" + rev + "/json")
        require(data["info"]["version"] == rev and data["urls"], "release unavailable")
        return data["info"]
    else:
        state, _ = lookup(source)
        require(state == "matched" and arxiv(source) == rev, "publication check failed")


@cache
def latest(source):
    if manual(source):
        return None
    exists(source)
    base = family(source)
    if base.startswith("https://github.com/"):
        return release(base)[1]
    if base.startswith("https://huggingface.co/"):
        return get(hf(base))["sha"]
    if base.startswith("https://pypi.org/"):
        return get(pypi(base) + "/json")["info"]["version"]
    return arxiv(base)


def package_version(base, info):
    # A project URL in arbitrary package metadata is not enough; cross-check the repository.
    try:
        import tomllib
    except ImportError as exc:
        raise RuntimeError("PyPI pyproject.toml verification requires Python 3.11+") from exc
    tag, sha = release(base)
    links = info.get("project_urls") or {}
    require(
        any(str(url).lower().rstrip("/").removesuffix(".git") == base for url in links.values()),
        "PyPI repository mismatch",
    )
    path = base.removeprefix("https://github.com/")
    project = tomllib.loads(
        get(f"https://raw.githubusercontent.com/{path}/{sha}/pyproject.toml", raw=True)
    )["project"]

    def name(x):
        return re.sub(r"[-_.]+", "-", x).lower()

    require(name(project["name"]) == name(info["name"]), "package does not match pyproject.toml")
    # A release match says nothing about binary equivalence.
    return sha if tag.removeprefix("v") == info["version"] else "pypi:" + info["version"]


@cache
def newer(base, old, new):
    if base.startswith("https://github.com/"):
        require(
            get(github(base) + f"/compare/{old}...{new}")["status"] == "ahead",
            "change is not a descendant",
        )
    elif base.startswith("https://arxiv.org/"):
        require(int(new) > int(old), "older paper revision")
    elif base.startswith("https://pypi.org/"):

        def uploaded(rev):
            return min(f["upload_time_iso_8601"] for f in get(pypi(base) + "/" + rev + "/json")["urls"])

        require(uploaded(old) < uploaded(new), "older distribution")
    else:
        require(
            get(hf(base) + "/revision/" + old)["lastModified"]
            < get(hf(base) + "/revision/" + new)["lastModified"],
            "older dataset/model",
        )


def check_version(finding, v):
    """Return a comparable version only for a source checked against the project's metadata."""
    source = v["source"]
    if manual(source):
        return None
    base = family(finding["source"])
    info = exists(source)
    if family(source) != base:
        require(
            source.startswith("https://pypi.org/") and base.startswith("https://github.com/"),
            "project mismatch",
        )
        return package_version(base, info)
    if v["verdict"] == "fixed":
        exists(v["fix"])
        change = version(v["fix"])
        newer(base, version(finding["source"]), change)
        if version(source) != change:
            newer(base, change, version(source))
    return version(source)
