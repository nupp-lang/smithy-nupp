#!/usr/bin/env python3
"""Fail a PR whose text names a term the tracker keeps out of its files.

Usage: check_hygiene.py --base SHA --head SHA

The terms come from two repository secrets that the workflow passes in the
environment, never from a file in the repository. ``HYGIENE_PATTERNS``
holds one case-insensitive regular expression per line, and
``HYGIENE_ALLOWED`` one per line for text to let through; a blank line or
one starting with ``#`` is skipped. The check scans each line and file
path that the diff from BASE to HEAD adds, each commit message in
BASE..HEAD, and the ``PR_TITLE`` and ``PR_BODY`` variables.

It fails when ``HYGIENE_PATTERNS`` is empty or unset, so a tracker without
the secret never passes. A finding names its place and the line of the
secret that matched, never the matched text, because the job log may be
read by anyone who can read the repository.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from collections.abc import Callable, Iterable, Iterator, Mapping

HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")
Pattern = tuple[int, "re.Pattern[str]"]


class HygieneError(ValueError):
    pass


def patterns(name: str, text: str | None) -> list[Pattern]:
    """Each non-blank, non-comment line of a secret, with its line number."""
    found: list[Pattern] = []
    for number, line in enumerate((text or "").splitlines(), start=1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            found.append((number, re.compile(line, re.I)))
        except re.error as error:
            raise HygieneError(f"{name} line {number}: not a regular expression ({error})") from None
    return found


def hits(text: str, banned: list[Pattern], allowed: list[Pattern]) -> list[int]:
    """The secret line numbers of the banned patterns ``text`` matches."""
    for _, pattern in allowed:
        text = pattern.sub(lambda m: " " * len(m[0]), text)
    return [number for number, pattern in banned if pattern.search(text)]


def added_lines(diff: str, label: Callable[[str], str]) -> Iterator[tuple[str, str]]:
    """(place, text) for each file path and line a ``git diff -U0`` adds."""
    path, line, header = "", 0, False
    for row in diff.splitlines():
        if row.startswith("diff --git "):
            path, header = "", True
        elif header and row.startswith("+++ "):
            target = row[4:]
            path = target[2:] if target.startswith("b/") else ""
            if path:
                yield f"{label(path)} (its path)", path
        elif row.startswith("@@"):
            header = False
            match = HUNK.match(row)
            line = int(match[1]) if match else 0
        elif not header and path and row.startswith("+"):
            yield f"{label(path)}:{line}", row[1:]
            line += 1


def messages(log: str) -> Iterator[tuple[str, str]]:
    """(place, text) for each line of ``git log --format=%h%x00%B%x01``."""
    for entry in log.split("\x01"):
        sha, _, body = entry.strip("\n").partition("\x00")
        for number, text in enumerate(body.splitlines(), start=1):
            yield f"commit {sha} message line {number}", text


def scan(
    sources: Iterable[tuple[str, str]], banned: list[Pattern], allowed: list[Pattern]
) -> tuple[int, list[str]]:
    count, findings = 0, []
    for place, text in sources:
        count += 1
        for number in hits(text, banned, allowed):
            findings.append(f"{place}: matches line {number} of HYGIENE_PATTERNS")
    return count, findings


def run_git(*args: str) -> str:
    return subprocess.run(
        ["git", "-c", "core.quotePath=false", *args],
        capture_output=True,
        text=True,
        errors="replace",
        check=True,
    ).stdout


def main(
    argv: list[str] | None = None,
    env: Mapping[str, str] = os.environ,
    git: Callable[..., str] = run_git,
) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", required=True)
    args = parser.parse_args(argv)
    try:
        banned = patterns("HYGIENE_PATTERNS", env.get("HYGIENE_PATTERNS"))
        allowed = patterns("HYGIENE_ALLOWED", env.get("HYGIENE_ALLOWED"))
    except HygieneError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    if not banned:
        print(
            "error: the HYGIENE_PATTERNS secret is empty or unset. Set it with "
            "gh secret set HYGIENE_PATTERNS from a list kept outside the repository.",
            file=sys.stderr,
        )
        return 1
    files: dict[str, str] = {}

    def label(path: str) -> str:
        # A path that matches would leak its term into the log, so number it.
        if hits(path, banned, allowed):
            return files.setdefault(path, f"changed file {len(files) + 1}")
        return path

    # --text also scans the files .gitattributes marks -diff.
    diff = git(
        "diff", "--text", "--no-color", "--no-ext-diff", "--no-renames", "-U0", f"{args.base}...{args.head}"
    )
    log = git("log", "--format=%h%x00%B%x01", f"{args.base}..{args.head}")
    sources: list[tuple[str, str]] = [*added_lines(diff, label), *messages(log)]
    sources.append(("PR title", env.get("PR_TITLE", "")))
    sources += [
        (f"PR body line {n}", text) for n, text in enumerate(env.get("PR_BODY", "").splitlines(), 1)
    ]
    count, findings = scan(sources, banned, allowed)
    for finding in findings:
        print(finding)
    if findings:
        print(f"hygiene: {len(findings)} findings; describe each in general terms instead")
        return 1
    print(f"hygiene: no banned term in {count} lines")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
