#!/usr/bin/env python3
"""Start the process report's tables from the tracker's pull requests.

Usage: process_timeline.py DOCS

DOCS is the rewrite's reports folder, ``rewrite``. Run
it from the tracker root with ``gh`` signed in. It reads every PR open at
or after the time ``DOCS/assignment.md`` was first committed, with one
paged GraphQL query, and prints two tables for
``DOCS/validation/process.md``:

- ``## Timeline``: one row per PR, its started and landed times in UTC, as
  GitHub has them, and its review rounds. A PR closed unmerged lands
  ``closed <time>``, and an open one ``not landed``. The ``Working hours``
  and ``Waits`` cells are left empty for the author, and the
  ``rewrite-docs`` check fails an empty cell.
- ``## Review rounds``: each PR's rounds and failed rounds. A round is a
  head commit with a ``review`` status of success or failure; a failed
  round is a failure. The ``Failed rounds found`` cell is empty when a
  round failed, for the author to fill from the review comments.

The author adds the rows GitHub can't give: phases with no PR, downtime
such as a crash or a spent budget, and times read elsewhere, marked
``estimated``. It exits 2 on bad input.

This file is copied from the rewrite guide into each tracker and uses only
the Python standard library.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

# shortcut: reads the last 100 commits of each PR; a PR with more heads
# undercounts its rounds, so read its statuses by hand then.
QUERY = """
query($owner: String!, $name: String!, $endCursor: String) {
  repository(owner: $owner, name: $name) {
    pullRequests(first: 50, after: $endCursor, orderBy: {field: CREATED_AT, direction: ASC}) {
      pageInfo { hasNextPage endCursor }
      nodes {
        number title state createdAt mergedAt closedAt
        commits(last: 100) { nodes { commit { status { context(name: "review") { state } } } } }
      }
    }
  }
}
"""

Api = Callable[[str, str], list]


def gh_graphql(owner: str, name: str) -> list:
    """Every page of the query, one JSON value per page."""
    out = subprocess.run(
        ["gh", "api", "graphql", "--paginate", "-f", f"query={QUERY}",
         "-f", f"owner={owner}", "-f", f"name={name}"],
        capture_output=True, text=True, check=True).stdout
    decoder, pages, index = json.JSONDecoder(), [], 0
    while index < len(out):
        value, index = decoder.raw_decode(out, index)
        pages.append(value)
        while index < len(out) and out[index].isspace():
            index += 1
    return pages


def added_at(path: Path) -> str:
    """When ``path`` was first committed, as an ISO 8601 UTC time."""
    out = subprocess.run(["git", "log", "--diff-filter=A", "--format=%cI", "--", str(path)],
                         capture_output=True, text=True, check=True).stdout.split()
    if not out:
        raise ValueError(f"{path} is not committed yet")
    # git log lists the newest first, so the last line is the first commit.
    when = datetime.fromisoformat(out[-1]).astimezone(timezone.utc)
    return when.strftime("%Y-%m-%dT%H:%M:%SZ")


def utc(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def stamp(value: str) -> str:
    return utc(value).strftime("%Y-%m-%d %H:%MZ")


def landed(pr: dict) -> str:
    """When a PR merged, when it closed unmerged, or that it is open."""
    if pr.get("mergedAt"):
        return stamp(pr["mergedAt"])
    if pr.get("state") == "CLOSED" and pr.get("closedAt"):
        return "closed " + stamp(pr["closedAt"])
    return "not landed"


def rounds(pr: dict) -> tuple[int, int]:
    """A PR's review rounds and how many of them failed. An ``ERROR``
    status is a review run that broke, not a round, and counts as neither."""
    total = failed = 0
    for node in (pr.get("commits") or {}).get("nodes") or []:
        status = ((node.get("commit") or {}).get("status") or {}).get("context") or {}
        state = status.get("state")
        if state in ("SUCCESS", "FAILURE"):
            total += 1
            failed += state == "FAILURE"
    return total, failed


def pulls(pages: list, since: str) -> list[dict]:
    """The PRs open at or after ``since``. One opened before it counts too,
    such as the setup PR when a squash merge dates the assignment."""
    start = utc(since)

    def after(pr: dict) -> bool:
        if pr.get("state") == "OPEN":
            return True
        return any(pr.get(key) and utc(pr[key]) >= start
                   for key in ("createdAt", "mergedAt", "closedAt"))

    return [pr for page in pages
            for pr in page["data"]["repository"]["pullRequests"]["nodes"] if after(pr)]


def cell(text: str) -> str:
    # The rewrite-docs check splits rows on every pipe, escaped or not.
    return text.replace("|", "/").replace("\n", " ")


def tables(prs: list[dict]) -> str:
    timeline = ["| Phase or PR | Started | Landed | Working hours | Waits | Review rounds |",
                "| --- | --- | --- | --- | --- | --- |"]
    review = ["| PR | Rounds | Failed rounds found |", "| --- | --- | --- |"]
    for pr in prs:
        name = f"#{pr['number']} {cell(pr['title'])}"
        total, failed = rounds(pr)
        count = f"{total} ({failed} failed)"
        timeline.append(f"| {name} | {stamp(pr['createdAt'])} | {landed(pr)} |  |  | {count} |")
        review.append(f"| #{pr['number']} | {count} | {'' if failed else 'none failed'} |")
    return ("## Timeline\n\n" + "\n".join(timeline) + "\n\n## Review rounds\n\n"
            + "\n".join(review) + "\n")


def report(docs: Path, repo: str | None = None, api: Api = gh_graphql,
           since: Callable[[Path], str] = added_at) -> str:
    repo = repo or os.environ.get("GITHUB_REPOSITORY") or subprocess.run(
        ["gh", "repo", "view", "--json", "nameWithOwner", "--jq", ".nameWithOwner"],
        capture_output=True, text=True, check=True).stdout.strip()
    owner, _, name = repo.partition("/")
    if not owner or not name:
        raise ValueError(f"expected OWNER/NAME, got {repo!r}")
    return tables(pulls(api(owner, name), since(docs / "assignment.md")))


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    try:
        print(report(Path(argv[0])).strip("\n"))
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
