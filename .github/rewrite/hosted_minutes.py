#!/usr/bin/env python3
"""Count the GitHub-hosted Actions minutes an SDK rewrite's take has spent.

Usage: hosted_minutes.py DOCS

DOCS is the rewrite's reports folder, ``rewrite``. Run
it from the tracker root with ``gh`` signed in. It counts every job of
every workflow run in the tracker since ``DOCS/assignment.md`` was first
committed, reruns included. Each job counts in whole minutes, rounded up,
as GitHub bills them, with Windows counted 2x and macOS 10x. A job whose
labels include ``self-hosted`` costs no hosted minutes and is skipped.

It prints the ``## Hosted minutes`` section of a coherence report, which
``run_coherence.py`` writes, and compares the total with the assignment's
``- Hosted minutes cap:`` line. At 80% of the cap or more it prints a
``warning:`` line on stderr. It exits 2 on bad input.

This file is copied from the rewrite guide into each tracker and uses only
the Python standard library.
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Iterable

# GitHub's per-minute multipliers for its standard hosted runners.
# shortcut: larger hosted runners bill at their own rates; count them here
# when a take uses one.
WEIGHTS = {"linux": 1, "windows": 2, "macos": 10}
WARN_AT = 0.8
CAP = re.compile(r"(?m)^- Hosted minutes cap: ([\d,]+)\b")

Api = Callable[[str], list]


def gh_api(path: str) -> list:
    """Every page of one ``gh api`` list call, one JSON value per page."""
    out = subprocess.run(["gh", "api", "--paginate", path], capture_output=True,
                         text=True, check=True).stdout
    decoder, pages, index = json.JSONDecoder(), [], 0
    while index < len(out):
        value, index = decoder.raw_decode(out, index)
        pages.append(value)
        while index < len(out) and out[index].isspace():
            index += 1
    return pages


def added_at(path: Path) -> str:
    """When ``path`` was first committed, as an ISO 8601 time."""
    out = subprocess.run(["git", "log", "--diff-filter=A", "--format=%cI", "--", str(path)],
                         capture_output=True, text=True, check=True).stdout.split()
    if not out:
        raise ValueError(f"{path} is not committed yet")
    # UTC, so the time needs no escaping in a query string.
    when = datetime.fromisoformat(out[-1]).astimezone(timezone.utc)
    return when.strftime("%Y-%m-%dT%H:%M:%SZ")


def cap(assignment: str) -> int:
    match = CAP.search(assignment)
    if not match:
        raise ValueError("the assignment has no '- Hosted minutes cap: <number>' line")
    return int(match[1].replace(",", ""))


def runner_os(labels: Iterable[str]) -> str | None:
    """The hosted OS of a job's labels, or None for a self-hosted job."""
    names = [label.lower() for label in labels]
    if "self-hosted" in names:
        return None
    if any("windows" in name for name in names):
        return "windows"
    if any("macos" in name for name in names):
        return "macos"
    return "linux"


def job_minutes(job: dict) -> tuple[str, int] | None:
    """A finished hosted job's OS and billed minutes."""
    system = runner_os(job.get("labels") or [])
    start, end = job.get("started_at"), job.get("completed_at")
    if system is None or not start or not end:
        return None
    seconds = (datetime.fromisoformat(end.replace("Z", "+00:00"))
               - datetime.fromisoformat(start.replace("Z", "+00:00"))).total_seconds()
    return system, max(0, math.ceil(seconds / 60))


def totals(jobs: Iterable[dict]) -> dict[str, int]:
    """Billed minutes per hosted OS."""
    found = {name: 0 for name in WEIGHTS}
    for job in jobs:
        counted = job_minutes(job)
        if counted:
            found[counted[0]] += counted[1]
    return found


def jobs_since(repo: str, since: str, api: Api) -> list[dict]:
    runs = [run for page in api(f"repos/{repo}/actions/runs?per_page=100&created=>={since}")
            for run in page.get("workflow_runs", [])]
    return [job for run in runs
            for page in api(f"repos/{repo}/actions/runs/{run['id']}/jobs?per_page=100&filter=all")
            for job in page.get("jobs", [])]


def section(found: dict[str, int], limit: int, since: str) -> tuple[str, bool]:
    """The report section, and whether the total reached the warning line."""
    weighted = sum(found[name] * WEIGHTS[name] for name in WEIGHTS)
    rows = "".join(f"| {name} | {found[name]} | {WEIGHTS[name]}x | {found[name] * WEIGHTS[name]} |\n"
                   for name in WEIGHTS)
    warn = weighted >= WARN_AT * limit
    text = (f"\nSince {since}, counted by `.github/rewrite/hosted_minutes.py`.\n\n"
            "| OS | Minutes | Weight | Counted |\n| --- | --- | --- | --- |\n" + rows
            + f"\nTotal: {weighted} of the {limit} minute cap "
            f"({100 * weighted // limit if limit else 0}%).\n")
    if warn:
        text += (f"\nWarning: the take has used {WARN_AT:.0%} or more of its hosted "
                 "minutes cap.\n")
    return text, warn


def report(docs: Path, repo: str | None = None, api: Api = gh_api,
           since: Callable[[Path], str] = added_at) -> tuple[str, bool]:
    assignment = docs / "assignment.md"
    limit = cap(assignment.read_text(encoding="utf-8"))
    repo = repo or os.environ.get("GITHUB_REPOSITORY") or subprocess.run(
        ["gh", "repo", "view", "--json", "nameWithOwner", "--jq", ".nameWithOwner"],
        capture_output=True, text=True, check=True).stdout.strip()
    start = since(assignment)
    return section(totals(jobs_since(repo, start, api)), limit, start)


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    try:
        text, warn = report(Path(argv[0]))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 2
    print(text.strip("\n"))
    if warn:
        print("warning: the take is near its hosted minutes cap", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
