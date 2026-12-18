#!/usr/bin/env python3
"""Check a split review's record: sections, capped rounds and leftover tasks.

Every checkpoint review, and any review of more than about 10,000 changed
lines, is split. One folder holds its record:

    split.md                 the sections: | Section | Paths | Lines |
    <section>/review-N.md    each round of one fresh section reviewer
    <section>/fixes-N.md     the fix commit of each finding of round N
    aggregate/review-N.md    the aggregate reviewer's rounds: the seams
    aggregate/fixes-N.md
    blockers.md              after a cap: the check of the blocking fixes
    leftover.md              after a cap: the task of each other open finding

A review round is:

    Reviewer: <a name no other round, and no author, used>
    Verdict: pass | fail

    | ID | Kind | Class | Where | Finding |
    | --- | --- | --- | --- | --- |
    | F1 | <the kind of bug> | crash | path:line | what breaks, and the input |

Class is ``crash``, ``wire`` (a wrong result on the wire), ``security`` or
``other``. A fixes file has a row per finding, its ID first, with the fix
commit's sha in it. Each section and the aggregate get at most ``rounds``
rounds. A scope that passes is settled. A scope whose last allowed round
fails is capped: its blocking findings (crash, wire, security) each need a
fix commit and a row in ``blockers.md``, whose reviewer passes them, and
every other finding needs a row in ``leftover.md`` naming an open task:

    | Finding | Task |
    | --- | --- |
    | core/F3, aggregate/F1 | `go-fix-retry-jitter` |

A finding is named ``<scope>/<ID>``, so one row can list duplicates.

``check`` returns the problems and the record: the sections, and the rounds
and findings of each scope. With ``fixes=False``, for the last wave, which validation runs and which
fixes nothing, each scope gets one round and needs no fixes, blocker check
or leftover tasks. A file the pure-move check proves a pure move is in no
section and counts no lines. This file is copied from the rewrite guide and
uses only the Python standard library.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

LIMITS = {"section_lines": 10000, "rounds": 3, "parallel": 4}
CLASSES = ("crash", "wire", "security", "other")
BLOCKING = ("crash", "wire", "security")
AGGREGATE = "aggregate"
SECTION = re.compile(r"^[a-z0-9][a-z0-9-]*$")
REVIEW = re.compile(r"^review-(\d+)\.md$")
FIELD = re.compile(r"^(Reviewer|Verdict):\s*(\S.*?)\s*$", re.M)
SHA = re.compile(r"\b[0-9a-f]{7,40}\b")
CODE = re.compile(r"`([^`\n]+)`")
FINDING = re.compile(r"\b([a-z0-9][a-z0-9-]*/F\d+)\b")


def _rows(text: str) -> list[list[str]]:
    """The body rows of every Markdown table in ``text``, header rows dropped."""
    rows: list[list[str]] = []
    header = True
    for line in text.splitlines():
        if not line.lstrip().startswith("|"):
            header = True
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        if header:
            header = False
            continue
        rows.append(cells)
    return rows


def _fields(text: str) -> dict[str, str]:
    return {key.lower(): value for key, value in FIELD.findall(text)}


def sections(directory: Path) -> tuple[list[dict[str, Any]], list[str]]:
    """The rows of ``split.md``: name, paths and recorded lines."""
    path = directory / "split.md"
    if not path.is_file():
        return [], [f"{path.name}: write the split, one row per section: | Section | Paths | Lines |"]
    found: list[dict[str, Any]] = []
    problems: list[str] = []
    for cells in _rows(path.read_text(encoding="utf-8")):
        if len(cells) < 3:
            problems.append(f"split.md: `{' | '.join(cells)}` needs Section, Paths and Lines")
            continue
        name = cells[0].strip("`")
        lines = cells[2].replace(",", "")
        if not SECTION.match(name) or name == AGGREGATE:
            problems.append(f"split.md: section `{name}` must be lower-case words with dashes, not `{AGGREGATE}`")
            continue
        if not lines.isdigit():
            problems.append(f"split.md: section `{name}` gives no line count")
            continue
        if any(other["name"] == name for other in found):
            problems.append(f"split.md: section `{name}` is listed twice")
            continue
        paths = [p.rstrip("/") for p in CODE.findall(cells[1])]
        if not paths:
            problems.append(f"split.md: section `{name}` names no path in a code span")
        found.append({"name": name, "paths": paths, "lines": int(lines)})
    if not found and not problems:
        problems.append("split.md lists no section")
    return found, problems


def rounds(directory: Path) -> list[dict[str, Any]]:
    """Each review round in ``directory``: number, reviewer, verdict and findings."""
    found = []
    for path in directory.glob("review-*.md"):
        match = REVIEW.match(path.name)
        if not match:
            continue
        text = path.read_text(encoding="utf-8")
        fields = _fields(text)
        findings = [{"id": cells[0].strip("`"), "class": cells[2].strip("`").lower()}
                    for cells in _rows(text) if re.fullmatch(r"`?F\d+`?", cells[0]) and len(cells) >= 3]
        found.append({"round": int(match[1]), "reviewer": fields.get("reviewer", ""),
                      "verdict": fields.get("verdict", "").lower(), "findings": findings})
    return sorted(found, key=lambda item: item["round"])


def _fixed(directory: Path, number: int) -> set[str]:
    """The finding IDs ``fixes-N.md`` gives a fix commit."""
    path = directory / f"fixes-{number}.md"
    if not path.is_file():
        return set()
    return {cells[0].strip("`") for cells in _rows(path.read_text(encoding="utf-8"))
            if any(SHA.search(cell) for cell in cells[1:])}


def _owner(path: str, section_paths: list[tuple[str, str]]) -> list[str]:
    return [name for name, prefix in section_paths if path == prefix or path.startswith(prefix + "/")]


def check(directory: Path, owners: set[str] | frozenset[str] = frozenset(),
          open_tasks: set[str] | None = None, changed: dict[str, int] | None = None,
          limits: dict[str, int] | None = None, fixes: bool = True) -> tuple[list[str], dict[str, Any]]:
    """Return the problems of the split review in ``directory`` and its record.

    ``owners`` are the authors, who can't review. ``open_tasks``, when given,
    are the task IDs a leftover may name. ``changed``, when given, maps each
    changed path to its changed lines, pure moves left out; each must sit in
    one section, and each section's recorded lines must be the sum. With
    ``fixes`` false, as for the last wave in validation, which fixes
    nothing, each scope gets one round, and its findings are results: no
    fix, blocker or leftover row is needed.
    """
    limits = {**LIMITS, **(limits or {}), **({} if fixes else {"rounds": 1})}
    cap = limits["rounds"]
    split, problems = sections(directory)
    record: dict[str, Any] = {"sections": split, "scopes": {}, "leftover": [], "capped": []}

    for item in split:
        if item["lines"] > limits["section_lines"]:
            problems.append(f"split.md: section `{item['name']}` has {item['lines']} changed lines; "
                            f"split it to {limits['section_lines']} or fewer")
    if changed is not None and split:
        prefixes = [(item["name"], prefix) for item in split for prefix in item["paths"]]
        sums = {item["name"]: 0 for item in split}
        for path, count in sorted(changed.items()):
            names = sorted(set(_owner(path, prefixes)))
            if not names:
                problems.append(f"split.md: changed file `{path}` is in no section")
            elif len(names) > 1:
                problems.append(f"split.md: changed file `{path}` is in {', '.join(names)}; put it in one")
            else:
                sums[names[0]] += count
        for item in split:
            if sums[item["name"]] != item["lines"]:
                problems.append(f"split.md: section `{item['name']}` records {item['lines']} lines, "
                                f"but its paths changed {sums[item['name']]}")
            if sums[item["name"]] > limits["section_lines"] and item["lines"] <= limits["section_lines"]:
                problems.append(f"split.md: section `{item['name']}` changed {sums[item['name']]} lines; "
                                f"split it to {limits['section_lines']} or fewer")

    names = [item["name"] for item in split]
    for child in sorted(p for p in directory.iterdir() if p.is_dir()) if directory.is_dir() else []:
        if child.name not in names and child.name != AGGREGATE:
            problems.append(f"{child.name}/: no section of split.md has this name")

    reviewers: dict[str, str] = {}
    lowered = {owner.lower() for owner in owners}
    blocking: list[str] = []
    other: list[str] = []
    for scope in [*names, AGGREGATE]:
        folder = directory / scope
        items = rounds(folder) if folder.is_dir() else []
        record["scopes"][scope] = [{"round": r["round"], "reviewer": r["reviewer"], "verdict": r["verdict"],
                                    "findings": len(r["findings"])} for r in items]
        if not items:
            who = "the aggregate reviewer" if scope == AGGREGATE else "a fresh section reviewer"
            problems.append(f"{scope}/: no review round yet; start {who}")
            continue
        numbers = [r["round"] for r in items]
        if numbers != list(range(1, len(items) + 1)):
            problems.append(f"{scope}/: rounds must be numbered 1, 2, 3 in order; found {numbers}")
        if len(items) > cap:
            problems.append(f"{scope}/: {len(items)} rounds; the cap is {cap}")
        for item in items:
            label = f"{scope}/review-{item['round']}.md"
            who = item["reviewer"].lower()
            if not who:
                problems.append(f"{label} names no reviewer")
            elif who in lowered:
                problems.append(f"{label}: {item['reviewer']} wrote code under review")
            elif who in reviewers:
                problems.append(f"{label}: {item['reviewer']} already reviewed {reviewers[who]}; "
                                "each round needs a new fresh reviewer")
            else:
                reviewers[who] = label
            if item["verdict"] not in ("pass", "fail"):
                problems.append(f"{label}: the verdict must be pass or fail")
            if item["verdict"] == "pass" and item["findings"]:
                problems.append(f"{label} passes but lists findings")
            if item["verdict"] == "fail" and not item["findings"]:
                problems.append(f"{label} fails but lists no finding")
            for finding in item["findings"]:
                if finding["class"] not in CLASSES:
                    problems.append(f"{label}: {finding['id']} has class `{finding['class']}`; "
                                    f"use one of {', '.join(CLASSES)}")
        last = items[-1]
        if not fixes:
            continue
        for item in items[:-1] if last["verdict"] == "fail" and len(items) >= cap else items:
            if item["verdict"] != "fail":
                continue
            fixed = _fixed(folder, item["round"])
            for finding in item["findings"]:
                if finding["id"] not in fixed:
                    problems.append(f"{scope}/fixes-{item['round']}.md has no row with a fix commit "
                                    f"for {finding['id']}")
        if last["verdict"] == "fail" and len(items) < cap:
            problems.append(f"{scope}/: round {last['round']} failed; fix every case of each finding's "
                            "kind, then start a new fresh reviewer")
        elif last["verdict"] == "fail":
            record["capped"].append(scope)
            fixed = _fixed(folder, last["round"])
            for finding in last["findings"]:
                name = f"{scope}/{finding['id']}"
                if finding["class"] in BLOCKING:
                    blocking.append(name)
                    if finding["id"] not in fixed:
                        problems.append(f"{name} is a {finding['class']} finding after the cap: fix it and "
                                        f"give its commit in {scope}/fixes-{last['round']}.md")
                else:
                    other.append(name)

    if blocking:
        path = directory / "blockers.md"
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        fields = _fields(text)
        listed = set(FINDING.findall(text))
        who = fields.get("reviewer", "").lower()
        if not path.is_file():
            problems.append("blockers.md: the aggregate reviewer checks just the blocking fixes "
                            f"({', '.join(blocking)}) and writes Reviewer, Verdict and a row each")
        else:
            if not who or who in lowered:
                problems.append("blockers.md: name a reviewer who wrote none of the code")
            if fields.get("verdict", "").lower() != "pass":
                problems.append("blockers.md: the blocking fixes haven't passed; fix them and check again")
            for name in blocking:
                if name not in listed:
                    problems.append(f"blockers.md has no row for {name}")

    if other:
        path = directory / "leftover.md"
        rows = _rows(path.read_text(encoding="utf-8")) if path.is_file() else []
        tasks: dict[str, str] = {}
        for cells in rows:
            task = next(iter(CODE.findall(cells[-1])), "").strip() if len(cells) >= 2 else ""
            for name in FINDING.findall(cells[0]):
                tasks[name] = task
        for name in other:
            task = tasks.get(name)
            if not task:
                problems.append(f"leftover.md has no row giving {name} a task for the next level or phase")
            elif open_tasks is not None and task not in open_tasks:
                problems.append(f"leftover.md: {name} names `{task}`, which is not an open task")
            else:
                record["leftover"].append({"finding": name, "task": task})
    return problems, record
