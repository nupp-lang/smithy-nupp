#!/usr/bin/env python3
"""Check that counts, pass lists and generated reports match what made them.

Usage: check_tables.py CHECK_JSON [--specs DIR] [--docs DIR]

Three checks, each bounded by the ``"tables"`` block's ``timeout_seconds``
(60 by default) in total:

- counts: each ``<!-- count: <command> -->N`` in a Markdown file under
  SPECS or DOCS must equal the last integer its command prints. Write a
  spec's counts this way, so a changed case set fails here instead of in
  review;
- pass lists: for each ``{"file": <pass list>, "cases": <command>}``,
  every ID on the pass list must be one the command prints, once; and
  every case ID a ticked task names in a code span must be on the list;
- regenerate: each ``{"command": ..., "paths": [...]}`` runs, and any
  file under its paths that it changes, against the tree as it was before
  it ran, fails: commit the regenerated files.

A check with nothing configured passes and says so. Each problem names
the file and what to change.

Uses only the Python standard library.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Callable

# A sibling import writes no __pycache__ into the checkout.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_pr  # noqa: E402

COUNT = re.compile(r"<!--\s*count:\s*(.+?)\s*-->\s*([\d,]+)")
INTEGER = re.compile(r"\d[\d,]*")
SPAN = re.compile(r"`([^`\n]+)`")

Run = Callable[[str, float], tuple[int | None, str]]


def shell(command: str, timeout: float) -> tuple[int | None, str]:
    return check_pr.run_bounded(command, timeout)


class Budget:
    def __init__(self, seconds: float, clock: Callable[[], float]) -> None:
        self.clock, self.end = clock, clock() + seconds

    def left(self) -> float:
        return self.end - self.clock()


def markdown(root: Path, folders: list[str]) -> list[Path]:
    found: list[Path] = []
    for folder in folders:
        if (root / folder).is_dir():
            found.extend(sorted((root / folder).rglob("*.md")))
    return found


def check_counts(root: Path, files: list[Path], run: Run, budget: Budget,
                 problems: list[str]) -> int:
    seen: dict[str, tuple[int | None, str]] = {}
    checked = 0
    for path in files:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            for match in COUNT.finditer(line):
                command, written = match[1], int(match[2].replace(",", ""))
                where = f"{path.relative_to(root)}:{number}"
                if command not in seen:
                    if budget.left() <= 0:
                        problems.append(f"{where}: not checked, the tables check reached its "
                                        "time cap; make the count commands faster")
                        continue
                    seen[command] = run(command, budget.left())
                code, out = seen[command]
                checked += 1
                if code is None:
                    problems.append(f"{where}: `{command}` ran past the time cap")
                elif code != 0:
                    problems.append(f"{where}: `{command}` failed: {out.strip()[-200:]}")
                elif not (numbers := INTEGER.findall(out)):
                    problems.append(f"{where}: `{command}` printed no number")
                elif (actual := int(numbers[-1].replace(",", ""))) != written:
                    problems.append(f"{where}: the count is {written:,} but `{command}` prints "
                                    f"{actual:,}; write {actual:,}")
    return checked


def check_pass_lists(root: Path, lists: list[dict[str, Any]], specs: list[Path], run: Run,
                     budget: Budget, problems: list[str]) -> None:
    ticked = []
    for path in specs:
        for number, block in check_pr.blocks(path.read_text(encoding="utf-8")):
            ticked.append((path, number, block))
    for entry in lists:
        listing = root / entry["file"]
        code, out = run(entry["cases"], max(budget.left(), 0.001))
        if code != 0:
            problems.append(f"{entry['file']}: `{entry['cases']}` "
                            + ("ran past the time cap" if code is None else "failed")
                            + "; the pass list was not checked")
            continue
        cases = {line.split()[0] for line in out.splitlines() if line.strip()}
        if not listing.is_file():
            problems.append(f"{entry['file']}: no pass list at this path")
            continue
        on_list: dict[str, int] = {}
        for number, line in enumerate(listing.read_text(encoding="utf-8").splitlines(), start=1):
            case = line.split("#", 1)[0].strip()
            if not case:
                continue
            if case in on_list:
                problems.append(f"{entry['file']}:{number}: {case} is already on line "
                                f"{on_list[case]}; delete this line")
            elif case not in cases:
                problems.append(f"{entry['file']}:{number}: {case} names no case `{entry['cases']}` "
                                "prints; fix the ID or delete the line")
            on_list.setdefault(case, number)
        for path, number, block in ticked:
            for span in SPAN.findall(block):
                if span in cases and span not in on_list:
                    problems.append(f"{path.relative_to(root)}:{number}: a ticked task names case "
                                    f"{span}; add it to {entry['file']}")


def snapshot(root: Path, paths: list[str]) -> dict[str, str]:
    """Each file under ``paths`` and its content hash, as the tree has it now,
    so a staged commit's own regenerated files compare equal."""
    found: dict[str, str] = {}
    for path in paths:
        start = root / path
        files = [start] if start.is_file() else sorted(p for p in start.rglob("*") if p.is_file())
        for file in files:
            if ".git" not in file.relative_to(root).parts:
                found[file.relative_to(root).as_posix()] = hashlib.sha256(file.read_bytes()).hexdigest()
    return found


def check_regenerate(root: Path, entries: list[dict[str, Any]], run: Run, budget: Budget,
                     problems: list[str]) -> None:
    for entry in entries:
        paths = entry.get("paths") or ["."]
        before = snapshot(root, paths)
        code, out = run(entry["command"], max(budget.left(), 0.001))
        if code != 0:
            problems.append(f"`{entry['command']}` "
                            + ("ran past the time cap" if code is None else
                               f"failed: {out.strip()[-200:]}"))
            continue
        after = snapshot(root, paths)
        changed = sorted(p for p in before.keys() | after.keys() if before.get(p) != after.get(p))
        if changed:
            problems.append(f"`{entry['command']}` changes files; commit what it writes:\n"
                            + "\n".join(f"  {p}" for p in changed))


def main(argv: list[str], root: Path | None = None, run: Run = shell,
         clock: Callable[[], float] = time.monotonic) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("check_json")
    parser.add_argument("--specs", default="specs")
    parser.add_argument("--docs", action="append", default=[])
    args = parser.parse_args(argv)
    root = root or Path.cwd()
    started = clock()
    try:
        config = (json.loads(Path(root / args.check_json).read_text(encoding="utf-8"))
                  .get("author") or {}).get("tables") or {}
    except (OSError, ValueError) as error:
        print(f"check_tables: {error}", file=sys.stderr)
        return 2
    budget = Budget(float(config.get("timeout_seconds", 60)), clock)
    problems: list[str] = []
    files = markdown(root, [args.specs, *args.docs])
    counts = check_counts(root, files, run, budget, problems)
    lists = config.get("pass_lists") or []
    check_pass_lists(root, lists, markdown(root, [args.specs]), run, budget, problems)
    regenerate = config.get("regenerate") or []
    check_regenerate(root, regenerate, run, budget, problems)
    for problem in problems:
        print(problem)
    took = clock() - started
    summary = (f"{counts} count(s), {len(lists)} pass list(s), {len(regenerate)} generator(s) "
               f"in {took:.1f}s")
    if problems:
        print(f"{len(problems)} problem(s): {summary}.", file=sys.stderr)
        return 1
    print(f"Tables match: {summary}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
