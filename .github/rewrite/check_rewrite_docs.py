#!/usr/bin/env python3
"""Check SDK rewrite documents before the review or a person reads them.

Usage: check_rewrite_docs.py DOCS [--specs SPECS_DIR]

DOCS is the rewrite's folder, ``rewrite/`` at the tracker root, with an
``assignment.md`` whose ``- Namespace:`` line names ``<ns>``, and the
rewrite's reports. With --specs the check also reads the rewrite's
architecture spec, ``<ns>-architecture.md``, and component design specs,
``<ns>-design-<area>.md``, anywhere under SPECS_DIR, and fails any spec in
an ``sdk-rewrite`` folder that isn't the rewrite's.

A tracker with no ``rewrite/`` folder and no rewrite spec passes, so the
setup PR that adds this check is green before the first epic. A
``rewrite/`` folder without an ``assignment.md`` fails. The tracker layout
is checked too: the rewrite's documents sit in ``rewrite/`` at the root,
never in a ``rewrites/`` folder, and once the assignment exists no root
folder named for a major version, such as ``v3/``, holds code: the new SDK
is built at the tracker root, beside ``legacy/`` and ``wip/``. A ``## Levels``
package path in such a folder fails as well.

The check covers what a machine can decide: required sections, leftover
placeholders, invented names for established Smithy concepts, breaking-change
entries without an ID or recommendation, a breaking-changes section that
names no ``report.md``, a ``validation/gate.md`` without one disposition,
or that doesn't quote the final assessment bar's ``Score:`` line, says
``advance`` past a failing bar, or isn't ``blocked`` with no bar result
yet, a ``validation/architecture.md`` that doesn't link the bar's result, a
``validation/process.md`` with a section's table missing or a cell empty, or
missing once the epic ticks validate's process task or the release, a breaking-change
``report.md`` that isn't the summary of the ``report.json`` beside it,
a break that needs a decision but no spec lists, a migration step that
points at a doc that doesn't exist, and a ``migration.md`` that is
missing, misses a report's break or lists one no report has, names a WIP
SDK, or, once ``validation/compatibility.md`` exists, leaves a section people
write empty. With --specs it also checks that ``migration.md``'s
generated part matches a fresh render, that each compatibility row
that moves or drops a surface has a ``New home`` and a dropped one names
a replacement, and checks
the legacy surface inventory against the architecture's compatibility table
and ``report.json``, that each report records its spec as it is now, that
each ``AR<n>.<m>`` and task ``§D<n>`` citation names something, each
design's ``## Files`` table, the stubs and models it lands and the task
whose ``- Replaces`` bullet names each stub file, once the integration
report exists, that no stub body is left, and that no SDK source file
names a rewrite-process thing, such as a level, a task or spec ID, a
requirement, clause or guide rule ID, a take, a checkpoint or Avoozl. It
checks the architecture's coverage record: each scope item of the assignment's
``## Scope`` and each scored invariant and capability has one row,
with one owner row, an acceptance, tasks of the rewrite and its
acceptance test IDs, or is excluded with its reason, a cut scope item in
``## Open decisions``, and each landed owner design names the task and
test of each of its rows in a ``- Covers`` line. Each checkpoint report
and ``validation/tests.md`` hold ``## Coverage tests``: for each coverage
row due there, one row with all its obligations, exactly the tests the
record names, each with its result, and a ``Result`` that is the worst
of them. A checkpoint names each row that isn't ``pass`` in a revision,
and the gate isn't ``advance`` while a row of ``tests.md`` isn't
``pass`` by its tests' results. ``## Quality gates`` holds the release
criteria table. Each behavior a design hands off, in a line that starts
``Not designed here:`` or an ``## Open items`` item, one per
``;``-separated part or sentence, names a task of the rewrite or cites
its ``Open items`` entry, and no behavior, by its backticked name, is
handed around a loop of designs. Its task lint checks that each criterion
of an architecture requirement is named in a task's ``- Implements:``
bullet, and each requirement or criterion of a design's has a task
citing it, that tasks that can run side by side change different
files, that each module a design adds is in the foundation's module
list, that each task uses only what its ``Uses:`` bullet names and an
earlier task, a spec it depends on or the head provides, that no
acceptance line names what a later task adds, that no task title carries
requirement IDs, and that each component, role and oracle row of the
architecture names one owner spec. Its graph lint checks that each open
task names the files it writes, that no two tasks that can run at the same
time, in one spec or two, write the same file or both need the module list,
the dependency rules file or a module's build file, that a task that uses
an architecture component waits on the task that owns it, and that a task
that adds a public package or a module has a one-way ``Door:`` bullet and,
when the architecture names a dependency rules file, a line in it. Each ``## Component specs`` row needs a
kind, a ``Level`` and a ``Reads`` cell, and each row but a ``validate`` row a ``keep``,
``adapt`` or ``rewrite`` verdict with evidence; a ``design`` or ``note`` row's ``Reads`` names
a Smithy-Java ``.java`` path, and each row follows the specs it reads. A
design row's levels sit in one finish band, and its writing task waits on
the stubs below it through task order, never on code; a build or note
row's task waits on its design parents' code. The architecture stays
under 1,000 lines, and its ``## Levels`` table gives each package the
level that follows from its imports and a side, and no import crosses
from the client side to the server side or back; only a mock package
imports both. No public package reuses a standard library name of the
assignment's language, has its one importer in its own row or is always
imported with another public package of its row, no ``## Decisions`` row
gives a level number as a package's reason, no
package's path names an algorithm (``bdd``, ``bytecode``, ``vm``), and
``## One-way doors`` lists every public package. A coherence report also needs
``## Revisions``, and a checkpoint's report (``segment.md`` or ``aws-slice.md``)
a review wave record beside it that ``review_split.py`` passes, each
leftover finding naming an open task; ``validation/review.md`` needs
``validation/review/``, the last wave's one-round record. A design task
that two or more build tasks use, by their ``Uses:`` bullets naming a
package its ``Adds:`` bullet adds, writes a component design spec from a
writer band, and a design-note task sits in a level's phase; a design-note
phase of its own still passes, with a warning. A writer band, a phase whose
every leaf has a ``Writes spec:`` bullet, sits right after the last phase
that adds what its writers use, never before the level phase two before the
first level phase that waits on its specs, and shares a ``Uses:`` edge with
a band right before it. Two design-note phases in a row with no such edge
print a warning, since they could have been one band. Each ``### R<n>`` section of ``reuse/verdicts.md`` has a
``- Clauses:`` bullet that names the current assessment's period and clause
IDs, or ``none`` and why, and the file has a ``## Rechecked clauses``
section; with no current assessment it says so. A codec or schema
design's ``## Tests``, in a design spec or a design note under
``<docs>/design/``, names round trips of ``-0``, ``NaN``, infinity and a
nested union, a design that holds secrets a test that prints each under
every format verb, and a design with a ``Clone`` a deep-clone test. Whether the content
is right is for the review.

``summarize_report`` is the one renderer of that summary: the rewrite
guide's ``breaking_changes.py render`` calls it to write ``report.md``.

This file is copied from the rewrite guide into each tracker and
uses only the Python standard library.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, NamedTuple

BREAKING = "Breaking changes from previous version"
REQUIRED = {
    "assignment": ["Guide", "Scope", "Platform floor", "Authorizations"],
    "architecture": [
        "Requirements",
        "Scope",
        "Implementation language",
        "Platform floor",
        "Compatibility policy",
        BREAKING,
        "Repositories and packages",
        "Components",
        "Dependency direction",
        "Runtime schemas",
        "Schema extensions and HTTP bindings",
        "Endpoint resolution",
        "Client pipeline and runtime roles",
        "Transport",
        "Invocation model",
        "Code generation",
        "Major component contracts",
        "Smithy-Java reference mappings",
        "Idiom profile",
        "Flows",
        "Decisions",
        "Quality gates",
        "Migration increments",
        "Levels",
        "Interfaces",
        "One-way doors",
        "Cross-layer needs",
        "Segment",
        "AWS slice",
        "Component specs",
        "Rollback",
        "Open decisions",
        "Tasks",
    ],
    "design": [
        "Requirements",
        "Scope",
        "Files",
        "Symbols and signatures",
        "Contracts",
        "Lifecycle and failure",
        "Integration",
        "Tests",
        "Oracles",
        "Commands",
        "Decisions implemented",
        "Task order",
        BREAKING,
        "Tasks",
    ],
    "validation": ["Commits", "Commands", "Results", "Limitations"],
    "coherence": ["Commits", "Commands", "Results", "Hosted minutes", "CI legs", "Revisions", "Limitations"],
    "tests": ["Commits", "Commands", "Results", "Hosted minutes", "CI legs", "Limitations"],
    "review": ["Commits", "Commands", "Results", "Revisions", "Limitations"],
    "gate": ["Criteria", "Disposition", "Follow-up"],
    "process": ["Timeline", "Waits", "Review rounds", "Late finds", "Proposed fixes"],
}
# The process report's table in each section, by its columns. A section in
# PROCESS_NONE may instead say ``None.`` and why.
PROCESS_TABLES = {
    "timeline": ("phase or pr", "started", "landed", "working hours", "waits", "review rounds"),
    "waits": ("wait", "hours", "rule or step", "earned the time"),
    "review rounds": ("pr", "rounds", "failed rounds found"),
    "late finds": ("problem", "found at", "earlier check"),
    "proposed fixes": ("fix", "target", "evidence"),
}
PROCESS_NONE = ("waits", "late finds", "proposed fixes")
# A UTC time, as process_timeline.py prints it or with ``UTC``, a closed
# PR's, or a time marked estimated.
PROCESS_TIME = re.compile(
    r"^(?:closed\s+)?\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}(?::\d{2})?(?:Z|\s+UTC)(?:\s|$)"
    r"|\bestimated\b|^not landed$",
    re.I,
)
PLACEHOLDER = re.compile(r"\b(?:TBD|TODO|FIXME|XXX)\b")
INVENTED = re.compile(
    r"\b(?:PipelineMachine|EndpointProgram|CompiledEndpointResolver|"
    r"HttpBindingPlan|"
    r"SchemaExtensionCache)\b"
)
BREAK_ID = re.compile(r"^###\s+`(?P<id>[A-Za-z0-9][A-Za-z0-9._-]*)`")
SUBHEADING = re.compile(r"^###\s")
RECOMMENDATION = re.compile(r"^-\s+Recommendation:\s+(?:keep|soften)\b", re.I)
DISPOSITION = re.compile(r"^Disposition:\s+(advance|rework|blocked)\s*$")
INLINE_CODE = re.compile(r"`[^`\n]*`")
# Documents that choose names. Diagnosis and reports may quote legacy code.
NAMED = ("architecture", "design")
# The reports of the coherence checks, each the last task of a finish.
COHERENCE = ("segment", "aws-slice")
# Validation reports with their own sections: the full suite and the last
# review wave, which run the coherence check's parts over every level, the
# gate, which reads the others, and the process report after it.
VALIDATION_KINDS = {"tests": "tests", "review": "review", "gate": "gate", "process": "process"}
# The architecture spec's line cap.
ARCHITECTURE_LINES = 1000


def kind(folder: Path, path: Path) -> str | None:
    relative = path.relative_to(folder)
    if relative.parts[0] == "validation" and len(relative.parts) == 2:
        if path.stem in COHERENCE:
            return "coherence"
        return VALIDATION_KINDS.get(path.stem, "validation")
    if len(relative.parts) == 1 and path.stem == "assignment":
        return path.stem
    return None


def check(path: Path, document: str | None, problems: list[str]) -> list[str]:
    """Check one document and return the IDs of the breaks it lists."""
    lines = path.read_text(encoding="utf-8").splitlines()
    headings: list[str] = []
    section = ""
    fence: tuple[str, int] | None = None
    entry_line = 0
    entry_ok = True
    dispositions = 0
    listed: list[str] = []
    report_named = False

    def close_entry() -> None:
        if entry_line and not entry_ok:
            problems.append(
                f"{path}:{entry_line}: give this break a "
                "'- Recommendation: keep' or '- Recommendation: soften' line"
            )

    for number, line in enumerate(lines, start=1):
        stripped = line.lstrip()
        if fence:
            marker, length = fence
            if re.fullmatch(rf"{re.escape(marker)}{{{length},}}\s*", stripped):
                fence = None
            continue
        opening = re.match(r"(?P<marker>`{3,}|~{3,})", stripped)
        if opening:
            value = opening.group("marker")
            fence = (value[0], len(value))
            continue
        if line.startswith("## "):
            close_entry()
            entry_line = 0
            section = line[3:].strip()
            headings.append(section.lower())
        elif section.lower() == BREAKING.lower() and SUBHEADING.match(line):
            close_entry()
            entry_line, entry_ok = number, False
            if heading := BREAK_ID.match(line):
                listed.append(heading["id"])
            else:
                problems.append(
                    f"{path}:{number}: start each break heading with its ID, as "
                    "'### `id`: Title'"
                )
        elif entry_line and RECOMMENDATION.match(line):
            entry_ok = True
        if section.lower() == BREAKING.lower() and (
            "report.md" in line or stripped.startswith("None")
        ):
            report_named = True
        if DISPOSITION.match(line):
            dispositions += 1
        prose = INLINE_CODE.sub("", line)
        if document and PLACEHOLDER.search(prose):
            problems.append(f"{path}:{number}: replace the placeholder")
        if document in NAMED and "rejected" not in section.lower():
            invented = INVENTED.search(line)
            if invented:
                problems.append(
                    f"{path}:{number}: {invented.group(0)} is not an established "
                    "Smithy name; use the Smithy-Java term, or move it under a "
                    "rejected-alternatives section"
                )
    close_entry()
    for heading in REQUIRED.get(document or "", []):
        if heading.lower() not in headings:
            problems.append(f"{path}: add a '## {heading}' section")
    if document == "assignment" and not scope_items("\n".join(lines)):
        problems.append(
            f"{path}: list what the first release delivers in '## Scope', "
            "one '- `SC<n>`' line each"
        )
    if document == "gate":
        if dispositions != 1:
            problems.append(
                f"{path}: state exactly one 'Disposition: advance', "
                "'Disposition: rework' or 'Disposition: blocked' line"
            )
    if document in NAMED and BREAKING.lower() in headings and not report_named:
        problems.append(
            f"{path}: in '## {BREAKING}', name the breaking-change report's "
            "report.md, or write 'None.' and why"
        )
    return listed


BREAK_KINDS = ("source", "behavior", "binary")
CRITICALITIES = ("critical", "high", "medium", "low", "unknown")
RECOMMENDATIONS = ("keep", "soften", "avoid")
DESIGN_AREA = re.compile(r"-design-(?P<area>[A-Za-z0-9._-]+)\.md$")


def break_area(entry: dict[str, Any]) -> str:
    """The area of a break: the design that declares it, else the architecture."""
    paths = [str(path) for path in entry["declared_in"]]
    for path in paths:
        if match := DESIGN_AREA.search(path):
            return match["area"]
    if not paths:
        return "undeclared"
    if any(path.endswith("-architecture.md") for path in paths):
        return "architecture"
    return Path(paths[0]).stem


def decision_reasons(entry: dict[str, Any]) -> list[str]:
    """Why a break needs a person's decision; empty when it needs none."""
    reasons = []
    if entry["recommendation"] == "soften":
        reasons.append(f"the report recommends soften: {entry['softening']}")
    if entry["recommendation"] == "avoid":
        reasons.append("the report recommends avoid: keep the legacy behavior")
    if entry["agrees"] is False:
        reasons.append(
            f"its spec recommends {entry['record_recommendation']}, "
            f"the report {entry['recommendation']}"
        )
    if entry["origin"] == "undeclared":
        reasons.append("no spec declares it")
    if entry["status"] == "not-present":
        reasons.append("a spec declares it, but the new code doesn't have it")
    if entry["criticality"] == "critical":
        reasons.append("critical: it changes behavior silently for many callers")
    return reasons


def _line(value: Any) -> str:
    return " ".join(str(value).split())


def _row(values: list[Any]) -> str:
    return "| " + " | ".join(_line(value).replace("|", "\\|") for value in values) + " |"


def summarize_report(report: dict[str, Any]) -> str:
    """Render ``report.md``: counts, then only the breaks that need a decision."""
    inputs = report["inputs"]
    legacy, new, run = inputs["legacy"], inputs["new"], inputs["run"]
    breaks = report["breaks"]
    lines = [
        f"# Breaking-change summary: {_line(report['report_id'])}",
        "",
        "Generated from `report.json`, which lists every break in full, by the",
        "rewrite guide's `scripts/rewrite/breaking_changes.py render`. Don't edit it by hand.",
        "",
        f"- Generated: {report['generated_at']}",
        f"- Legacy: `{legacy['path']}` at `{legacy['head']}`",
        f"- New: `{new['path']}` at `{new['head']}`" if new else "- New: none",
        f"- Specs: `{run['run_id']}` at `{run['path']}`" if run else "- Specs: none",
    ]
    for source in report["sources"]:
        state = (
            "searched"
            if source["status"] == "searched"
            else f"not searched ({_line(source['reason'])})"
        )
        lines.append(f"- Source {source['source']}: {state}")
    areas: dict[str, dict[str, int]] = {}
    for entry in breaks:
        counts = areas.setdefault(break_area(entry), dict.fromkeys(BREAK_KINDS, 0))
        counts[entry["kind"]] += 1
    lines.extend(
        [
            "",
            "## Counts",
            "",
            _row(["Area", *BREAK_KINDS, "Total"]),
            _row(["---"] * (len(BREAK_KINDS) + 2)),
        ]
    )
    for area in sorted(areas):
        counts = areas[area]
        lines.append(_row([area, *counts.values(), sum(counts.values())]))
    totals = [sum(1 for entry in breaks if entry["kind"] == kind) for kind in BREAK_KINDS]
    lines.extend(
        [
            _row(["Total", *totals, len(breaks)]),
            "",
            _row(["Criticality", *CRITICALITIES]),
            _row(["---"] * (len(CRITICALITIES) + 1)),
            _row(
                [
                    "Breaks",
                    *(
                        sum(1 for entry in breaks if entry["criticality"] == level)
                        for level in CRITICALITIES
                    ),
                ]
            ),
            "",
            _row(["Recommendation", *RECOMMENDATIONS]),
            _row(["---"] * (len(RECOMMENDATIONS) + 1)),
            _row(
                [
                    "Breaks",
                    *(
                        sum(1 for entry in breaks if entry["recommendation"] == choice)
                        for choice in RECOMMENDATIONS
                    ),
                ]
            ),
            "",
            "## Breaks that need a decision",
        ]
    )
    decisions = [(entry, decision_reasons(entry)) for entry in breaks]
    decisions = [(entry, reasons) for entry, reasons in decisions if reasons]
    if not decisions:
        lines.extend(["", "None."])
    for entry, reasons in decisions:
        declared = ", ".join(f"`{path}`" for path in entry["declared_in"]) or "none"
        lines.extend(
            [
                "",
                f"### `{entry['id']}`: {_line(entry['title'])}",
                "",
                f"- Area: {break_area(entry)}; kind: {entry['kind']}; "
                f"criticality: {entry['criticality']}; "
                f"recommendation: {entry['recommendation']}",
                f"- Needs a decision: {'; '.join(_line(reason) for reason in reasons)}",
                f"- Declared in: {declared}",
                f"- Assessment: {_line(entry['assessment'])}",
            ]
        )
    return "\n".join(lines) + "\n"


def check_breaking_reports(
    folder: Path, listed: set[str] | None, problems: list[str]
) -> None:
    """Check each report.md, and with ``listed`` that specs list its decisions."""
    for path in sorted(folder.rglob("report.json")):
        summary = path.with_name("report.md")
        try:
            expected = summarize_report(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            problems.append(f"{path}: can't summarize this report ({error!r})")
            continue
        if not summary.is_file():
            problems.append(
                f"{path}: add report.md, generated by the rewrite guide's "
                "'scripts/rewrite/breaking_changes.py render'"
            )
        elif summary.read_text(encoding="utf-8") != expected:
            problems.append(
                f"{summary}: doesn't match report.json; regenerate it with the "
                "rewrite guide's 'scripts/rewrite/breaking_changes.py render'"
            )
        if listed is None:
            continue
        for entry in json.loads(path.read_text(encoding="utf-8"))["breaks"]:
            if decision_reasons(entry) and entry["id"] not in listed:
                problems.append(
                    f"{summary}: break `{entry['id']}` needs a decision; list it "
                    f"under '## {BREAKING}' in its spec"
                )


# The migration guide, ``<docs>/migration.md``: a customer's guide from the
# legacy SDK to the rewrite. A script writes the part between the markers
# from the breaking-change reports and the compatibility table; people write
# the sections in HAND_WRITTEN, finished by ``<ns>-validate-compatibility``.
MIGRATION_FILE = "migration.md"
GENERATED_START = (
    "<!-- Generated from the breaking-change reports by the rewrite guide's "
    "scripts/rewrite/breaking_changes.py migration. Don't edit it by hand. -->"
)
GENERATED_END = "<!-- End of the generated part. -->"
HAND_WRITTEN = (
    "Overview",
    "Install and module paths",
    "Client construction",
    "Configuration",
    "Credentials",
    "Errors",
    "Paginators and waiters",
)
MIGRATION_BREAK = re.compile(r"^####\s+`(?P<id>[A-Za-z0-9][A-Za-z0-9._-]*)`")
NOTICED = {
    "compile": "the build fails",
    "runtime": "the call returns an error",
    "silent": "the call behaves differently, with no error",
}
VEHICLES = {
    "manual": "by hand",
    "adapter": "with the adapter, or by hand",
    "automated": "with the migration tool",
}
NOT_PRESENT = {
    "not-yet-implemented": "planned; the new SDK doesn't have it yet",
    "not-present": "planned, but the new SDK doesn't make this change",
}


def breaking_report_paths(folder: Path) -> list[Path]:
    """The architecture's report first, then each design's, by area."""
    root = folder / "breaking-changes" / "report.json"
    designs = sorted((folder / "breaking-changes").glob("designs/*/report.json"))
    return [*([root] if root.is_file() else []), *designs]


def migration_breaks(
    folder: Path, problems: list[str] | None = None
) -> dict[str, tuple[Path, dict[str, Any]]]:
    """Each break of every report by ID, with its report. A design report
    that repeats an architecture break is the more specific, so it wins;
    two design reports with one ID is a problem. Each problem, such as a
    report that can't be read, goes in ``problems``, or raises without it."""
    found: dict[str, tuple[Path, dict[str, Any]]] = {}

    def problem(message: str) -> None:
        if problems is None:
            raise ValueError(message)
        problems.append(message)

    architecture = folder / "breaking-changes" / "report.json"
    for path in breaking_report_paths(folder):
        try:
            breaks = json.loads(path.read_text(encoding="utf-8"))["breaks"]
            if not isinstance(breaks, list):
                raise TypeError("breaks is not a list")
        except (OSError, ValueError, KeyError, TypeError) as error:
            problem(f"{path}: can't read its breaks for {MIGRATION_FILE} ({error!r})")
            continue
        for entry in breaks:
            if not isinstance(entry, dict) or not isinstance(entry.get("id"), str):
                continue
            earlier = found.get(entry["id"])
            if earlier and earlier[0] != architecture:
                problem(f"{path}: break `{entry['id']}` is also in {earlier[0]}; give one "
                        "of them another ID")
            found[entry["id"]] = (path, entry)
    return found


class SurfaceRow(NamedTuple):
    """One row of the architecture's compatibility table."""

    path: Path
    number: int
    id: str
    patterns: list[str]
    category: str
    new_home: str


def compatibility_rows(folder: Path, specs: Path) -> list[SurfaceRow]:
    """The rows of the architecture's compatibility table, in order."""
    architectures = sorted(specs.rglob(f"{namespace_of(folder)}-architecture.md"))
    if len(architectures) != 1:
        return []
    lines = prose_lines(architectures[0].read_text(encoding="utf-8"))
    rows = table_with(lines, "compatibility policy", ("id", "legacy surface", "category")) or []
    return [
        SurfaceRow(
            architectures[0],
            number,
            (code_spans(row["id"]) or [row["id"]])[0],
            code_spans(row["legacy surface"]),
            row["category"].strip("`* ").lower(),
            row.get("new home", "").strip(),
        )
        for number, row in rows
    ]


def _fenced(snippet: Any) -> list[str]:
    if not isinstance(snippet, dict) or not snippet.get("content"):
        return []
    content = str(snippet["content"]).rstrip("\n")
    runs = [len(run) for run in re.findall(r"`+", content)]
    fence = "`" * max(3, max(runs, default=0) + 1)
    return [f"{fence}{snippet.get('language', '')}", content, fence]


def _area_label(area: str) -> str:
    return {"architecture": "General", "undeclared": "Other changes"}.get(area, area)


def _area_order(area: str) -> tuple[int, str]:
    return ({"architecture": 0, "undeclared": 2}.get(area, 1), area)


def render_migration(folder: Path, specs: Path) -> str:
    """The generated part of ``migration.md``, markers included: every break
    of every report, grouped by area, then where each surface that moved or
    went away lives now, then the surface that didn't change.
    Raises ``ValueError`` on a report it can't read, an ID two designs
    share, or a break whose text holds a marker."""
    areas: dict[str, list[dict[str, Any]]] = {}
    for path, entry in migration_breaks(folder).values():
        if GENERATED_START in json.dumps(entry) or GENERATED_END in json.dumps(entry):
            raise ValueError(f"{path}: break `{entry['id']}` holds a {MIGRATION_FILE} marker")
        areas.setdefault(break_area(entry), []).append(entry)
    lines = [GENERATED_START, "", "## Breaking changes"]
    if not areas:
        lines.extend(["", "None."])
    for area in sorted(areas, key=_area_order):
        lines.extend(["", f"### {_area_label(area)}"])
        for entry in areas[area]:
            migration = entry.get("migration")
            migration = migration if isinstance(migration, dict) else {}
            lines.extend(["", f"#### `{entry['id']}`: {_line(entry.get('title', ''))}", ""])
            lines.append(
                f"- Kind: {entry.get('kind')}; you notice it when "
                f"{NOTICED.get(entry.get('detection'), 'unknown')}"
            )
            if (status := entry.get("status")) in NOT_PRESENT:
                lines.append(f"- Status: {NOT_PRESENT[status]}")
            if entry.get("recommendation") == "soften" and entry.get("softening"):
                lines.append(f"- Softened: {_line(entry['softening'])}")
            if before := _fenced(entry.get("before")):
                lines.extend(["", "Before:", "", *before])
            if after := _fenced(entry.get("after")):
                lines.extend(["", "After:", "", *after])
            steps = [_line(step) for step in migration.get("steps") or []]
            if steps:
                how = VEHICLES.get(migration.get("vehicle"), "by hand")
                lines.extend(["", f"Migrate {how}:", ""])
                lines.extend(f"{number}. {step}" for number, step in enumerate(steps, 1))
    table = compatibility_rows(folder, specs)
    by_surface: dict[str, list[str]] = {}
    for area in sorted(areas, key=_area_order):
        for entry in areas[area]:
            by_surface.setdefault(str(entry.get("surface")), []).append(entry["id"])
    moved = [row for row in table if row.category != "preserve"]
    lines.extend(["", "## Where the legacy surface went", ""])
    if moved:
        lines.extend(
            [
                "Each part of the legacy SDK that moved or went away, and where to go instead.",
                "",
                _row(["Surface", "Legacy symbols", "Change", "New home", "Breaks"]),
                _row(["---", "---", "---", "---", "---"]),
                *(
                    _row([
                        f"`{row.id}`",
                        ", ".join(f"`{p}`" for p in row.patterns),
                        row.category,
                        row.new_home,
                        ", ".join(f"`{b}`" for b in by_surface.get(row.id, [])),
                    ])
                    for row in moved
                ),
            ]
        )
    else:
        lines.append("The architecture's compatibility table lists no part that moved or went away.")
    lines.extend(["", "## What didn't change", ""])
    rows = [row for row in table if row.category == "preserve"]
    if rows:
        lines.extend(
            [
                "These parts of the legacy SDK work as before.",
                "",
                _row(["Surface", "Legacy symbols"]),
                _row(["---", "---"]),
                *(
                    _row([f"`{row.id}`", ", ".join(f"`{p}`" for p in row.patterns)])
                    for row in rows
                ),
            ]
        )
    else:
        lines.append("The architecture's compatibility table lists no part as unchanged.")
    lines.extend(["", GENERATED_END])
    return "\n".join(lines) + "\n"


def migration_skeleton() -> str:
    """A new ``migration.md``: the title and the sections people write."""
    sections = "".join(
        f"## {heading}\n\nTBD: written by the validate-compatibility task.\n\n"
        for heading in HAND_WRITTEN
    )
    return "# Migrating from the legacy SDK\n\n" + sections


def _markers(text: str) -> tuple[int, int]:
    return text.count(GENERATED_START), text.count(GENERATED_END)


def update_migration(text: str | None, generated: str) -> str:
    """``text`` with its generated part replaced, or a new guide. Raises
    ``ValueError`` unless ``text`` has each marker once, in order, or none."""
    if text is None:
        return migration_skeleton() + generated
    markers = _markers(text)
    if markers == (0, 0):
        return text.rstrip("\n") + "\n\n" + generated
    if markers != (1, 1) or text.find(GENERATED_END) < text.find(GENERATED_START):
        raise ValueError(
            f"{MIGRATION_FILE}: expected each generated-part marker once, start before end; "
            "put them back around the generated part by hand"
        )
    head, rest = text.split(GENERATED_START, 1)
    tail = rest.split(GENERATED_END, 1)[1]
    return head + generated.rstrip("\n") + tail


def _generated_part(text: str) -> str | None:
    start, end = text.find(GENERATED_START), text.find(GENERATED_END)
    if _markers(text) != (1, 1) or end < start:
        return None
    return text[start : end + len(GENERATED_END)] + "\n"


WIP_PATH = re.compile(r"(?<![\w.-])wip/", re.I)
STEP_LINK = re.compile(r"\]\((?P<target>[^)\s]+)\)")
URL = re.compile(r"^[a-z][a-z0-9+.-]*:", re.I)
# A New home that drops a surface still names what callers use instead.
DROPPED = re.compile(r"^\W*dropped\b", re.I)
REPLACEMENT = re.compile(r"\buse\s+\S", re.I)


def check_step_docs(
    folder: Path, breaks: dict[str, tuple[Path, dict[str, Any]]], problems: list[str]
) -> None:
    """Each doc a migration step points at exists. A Markdown link resolves
    from ``migration.md``'s folder, as a reader's click does; a ``.md``
    path in code resolves from there or from the repository root."""
    repository = folder.resolve().parent
    for break_id, (report, entry) in breaks.items():
        migration = entry.get("migration")
        steps = migration.get("steps") if isinstance(migration, dict) else None
        for number, step in enumerate(steps if isinstance(steps, list) else [], start=1):
            step = str(step)
            targets = [(m["target"], (folder,)) for m in STEP_LINK.finditer(step)]
            targets += [
                (span, (folder, repository))
                for span in code_spans(step)
                if re.fullmatch(r"[\w./-]+\.md(?:#[\w-]*)?", span)
            ]
            for target, bases in targets:
                relative = target.split("#", 1)[0]
                if not relative or URL.match(target):
                    continue
                if not any((base / relative).exists() for base in bases):
                    problems.append(
                        f"{report}: break `{break_id}` step {number} points at "
                        f"`{relative}`, which doesn't exist; fix the path or write the doc"
                    )


def check_new_homes(folder: Path, specs: Path, problems: list[str]) -> None:
    """Each compatibility table row that moves or removes a surface says in
    ``New home`` where its symbols live now, or that they are dropped and
    what to use instead, so the guide's table maps every legacy package."""
    for row in compatibility_rows(folder, specs):
        if row.category == "preserve":
            continue
        if not row.new_home:
            problems.append(
                f"{row.path}:{row.number}: give `{row.id}` a New home: where its symbols "
                "live now, or 'dropped' and what to use instead"
            )
        elif DROPPED.match(row.new_home):
            if not REPLACEMENT.search(row.new_home):
                problems.append(
                    f"{row.path}:{row.number}: `{row.id}` is dropped; say what to use "
                    "instead, as 'dropped; use <replacement>'"
                )
        elif not code_spans(row.new_home):
            problems.append(
                f"{row.path}:{row.number}: `{row.id}`'s New home names no package or "
                "symbol in code; name where its symbols live now, or say "
                "'dropped; use <replacement>'"
            )


def check_migration(folder: Path, specs: Path | None, problems: list[str]) -> None:
    """``migration.md`` lists every break of every report and no other, its
    generated part matches a fresh render with --specs, it names nothing of
    a WIP SDK, and once ``validation/compatibility.md`` exists each
    section people write is filled in. With a legacy SDK it exists by then
    even with no break."""
    path = folder / MIGRATION_FILE
    breaks = migration_breaks(folder, problems)
    assignment = folder / "assignment.md"
    assigned = assignment.read_text(encoding="utf-8").splitlines() if assignment.is_file() else []
    finished = (folder / "validation" / "compatibility.md").is_file()
    check_step_docs(folder, breaks, problems)
    if specs is not None:
        check_new_homes(folder, specs, problems)
    if not path.is_file():
        if breaks or (finished and any(LEGACY_LINE.match(line) for line in assigned)):
            problems.append(
                f"{path}: add it with the rewrite guide's "
                "'scripts/rewrite/breaking_changes.py migration'"
            )
        return
    text = path.read_text(encoding="utf-8")
    lines = prose_lines(text)
    listed = {m["id"] for _, _, line in lines if (m := MIGRATION_BREAK.match(line))}
    for break_id, (report, _) in breaks.items():
        if break_id not in listed:
            problems.append(f"{path}: break `{break_id}` from {report} isn't in the guide")
    for break_id in sorted(listed - set(breaks)):
        problems.append(f"{path}: lists `{break_id}`, which no breaking-change report has")
    generated = _generated_part(text)
    if generated is None:
        problems.append(
            f"{path}: give the generated part one start and one end marker; run the rewrite "
            "guide's 'scripts/rewrite/breaking_changes.py migration' once they're back"
        )
    elif specs is not None:
        try:
            fresh = render_migration(folder, specs)
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            problems.append(f"{path}: can't render the generated part ({error!r})")
        else:
            if generated != fresh:
                problems.append(
                    f"{path}: the generated part doesn't match the reports; regenerate it with "
                    "the rewrite guide's 'scripts/rewrite/breaking_changes.py migration'"
                )
    wip = [line.split("`")[1] for line in assigned if WIP_PIN.match(line)]
    if wip:
        # The whole name: a sentence's full stop may follow it, a longer name may not.
        repository = re.compile(rf"(?<![\w.-]){re.escape(wip[0])}(?![\w-]|\.\w)", re.I)
        for number, line in enumerate(text.splitlines(), start=1):
            if repository.search(line) or WIP_PATH.search(line):
                problems.append(
                    f"{path}:{number}: the guide covers the legacy SDK only; drop the WIP SDK"
                )
    if not finished:
        return
    first = last = 0
    if generated is not None:
        first = text[: text.find(GENERATED_START)].count("\n") + 1
        last = first + generated.count("\n") - 1
    raw = text.splitlines()
    # Each ``##`` heading outside code and the generated part, then the
    # lines up to the next one; a section of only a code block counts.
    headings = [n for n, _, line in lines if line.startswith("## ") and not first <= n <= last]
    bodies: dict[str, list[str]] = {}
    for index, number in enumerate(headings):
        end = headings[index + 1] if index + 1 < len(headings) else len(raw) + 1
        if first > number:
            end = min(end, first)
        body = [line for line in raw[number:end - 1] if line.strip()]
        bodies.setdefault(raw[number - 1][3:].strip().lower(), body)
    for heading in HAND_WRITTEN:
        if not bodies.get(heading.lower()):
            problems.append(f"{path}: write the '## {heading}' section, or say why it doesn't apply")
    for number, _, line in lines:
        if not first <= number <= last and PLACEHOLDER.search(INLINE_CODE.sub("", line)):
            problems.append(f"{path}:{number}: replace the placeholder")


def check_specs(specs: Path, folder: Path, problems: list[str]) -> set[str]:
    """Check a rewrite's specs and return the IDs of the breaks they list."""
    namespace = namespace_of(folder)
    listed: set[str] = set()
    for path in sorted(specs.rglob(f"{namespace}-architecture.md")):
        listed.update(check(path, "architecture", problems))
        lines = path.read_text(encoding="utf-8").count("\n")
        if lines >= ARCHITECTURE_LINES:
            problems.append(
                f"{path}: the architecture has {lines} lines; keep it under "
                f"{ARCHITECTURE_LINES} and move area detail to the design spec that owns it"
            )
    for path in sorted(specs.rglob(f"{namespace}-design-*.md")):
        listed.update(check(path, "design", problems))
        check_property_tests(path, problems)
    return listed


# The property cases a design's ``## Tests`` names, by what it designs, so
# the PR fuzz leg and its tests reach the values reviews kept finding.
CODEC_AREA = re.compile(r"codec|serde|schema|document|protocol|cbor|json|xml|query|shape", re.I)
SECRET_AREA = re.compile(r"credential|identity|secret|sign|auth|token|imds", re.I)
CODEC_CASES = (
    ("round trip", re.compile(r"round[- ]trip", re.I)),
    ("`-0`", re.compile(r"`-0(?:\.0)?`|negative zero", re.I)),
    ("`NaN`", re.compile(r"\bNaN\b")),
    ("infinity", re.compile(r"\binf(?:inity)?\b", re.I)),
    ("a nested union", re.compile(r"nested unions?|union (?:nested )?in(?:side)? a union", re.I)),
)
SECRET_CASE = ("every format verb", re.compile(r"every (?:format|formatting) (?:verb|directive)|"
                                               r"every way the language formats", re.I))
CLONE_CASE = ("a deep clone", re.compile(r"deep[- ]?(?:clone|copy)", re.I))


def check_property_tests(path: Path, problems: list[str], area: str | None = None) -> None:
    """A codec or schema design names round trips of the edge values, one
    that holds secrets a test that prints each under every format verb, and
    one with a ``Clone`` a deep-clone test, in its ``## Tests``."""
    # A design spec's area follows ``-design-``; a design note's is its row.
    area = area or path.stem.split("-design-", 1)[-1]
    lines = prose_lines(path.read_text(encoding="utf-8"))
    tests = "\n".join(line for _, section, line in lines if section == "tests")
    symbols = "\n".join(line for _, section, line in lines if section == "symbols and signatures")
    need = []
    if CODEC_AREA.search(area):
        need += [name for name, pattern in CODEC_CASES if not pattern.search(tests)]
    if SECRET_AREA.search(area) and not SECRET_CASE[1].search(tests):
        need.append(SECRET_CASE[0])
    if re.search(r"\bClone\b|\bclone\(", symbols) and not CLONE_CASE[1].search(tests):
        need.append(CLONE_CASE[0])
    if need:
        problems.append(
            f"{path}: '## Tests' names no property or fuzz case for {', '.join(need)}; add "
            "each, as the guide's rules.md 'Property cases' says")


SURFACE_FILE = "legacy-surface.json"
SURFACE_FIELDS = {"schema_version", "legacy", "command", "status", "reason", "symbols"}
CATEGORIES = ("preserve", "adapt", "automate", "document", "remove")
HOLDS = ("stub", "model", "build", "generated", "oracle")
SPEC_ONLY = ("stub", "model")
LEGACY_LINE = re.compile(r"^-\s+Legacy SDK:\s+`[^`]+`\s+at\s+`[^`]+`")
NAMESPACE_LINE = re.compile(r"^-\s+Namespace:\s+`(?P<ns>[a-z0-9][a-z0-9-]*)`", re.M)
MAJOR_LINE = re.compile(r"^-\s+Major version:\s*(?P<value>.*)$", re.M)
MAJOR_VALUE = re.compile(r"`v[1-9][0-9]*`")
# The rewrite's documents folder at the tracker root, and the one it never is.
DOCS_DIR = "rewrite"
OLD_DOCS_DIR = "rewrites"
# A folder named for a major version, such as v3: never where the rewrite lives.
VERSION_FOLDER = re.compile(r"^v\d+$")


def namespace_of(folder: Path) -> str:
    """The rewrite's ``<ns>``, from the ``- Namespace:`` line of its assignment."""
    try:
        text = (folder / "assignment.md").read_text(encoding="utf-8")
    except OSError:
        return ""
    match = NAMESPACE_LINE.search(text)
    return match["ns"] if match else ""


def check_layout(docs: Path, problems: list[str]) -> None:
    """The tracker layout: the rewrite's documents in ``rewrite/`` at the
    root, no ``rewrites/`` folder, and, once the assignment exists, no root
    folder named for a major version that holds files: the new SDK is
    built at the root, the legacy SDK is in ``legacy/`` and a WIP SDK in
    ``wip/``."""
    root = docs.resolve().parent
    if docs.name != DOCS_DIR:
        problems.append(f"{docs}: keep the rewrite's documents in {DOCS_DIR}/ at the tracker root")
    if (root / OLD_DOCS_DIR).exists():
        problems.append(f"{root / OLD_DOCS_DIR}: move the rewrite's documents to {DOCS_DIR}/ "
                        f"at the tracker root, with no namespace folder")
    if not (docs / "assignment.md").is_file():
        return
    for path in sorted(root.iterdir()):
        if path.is_dir() and VERSION_FOLDER.match(path.name) and any(
            child.is_file() for child in path.rglob("*")
        ):
            problems.append(
                f"{path}: build the new SDK at the tracker root, not in {path.name}/; the "
                "major version lives only in the build file, such as Go's go.mod module path"
            )
# An optional second reference beside the legacy SDK, with no compatibility promise.
WIP_LINE = re.compile(r"^-\s+WIP SDK:")
WIP_PIN = re.compile(r"^-\s+WIP SDK:\s+`[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+`\s+at\s+`[0-9a-f]{40}`,\s+in\s+`wip/`")


def check_wip(assignment: str, legacy: bool, problems: list[str]) -> bool:
    """Whether the assignment names a WIP SDK; a ``WIP SDK:`` line pins its
    repository and commit in ``wip/`` and sits beside a legacy SDK."""
    lines = [line for line in assignment.splitlines() if WIP_LINE.match(line)]
    for line in lines:
        if not WIP_PIN.match(line):
            problems.append("assignment.md: the '- WIP SDK:' line names `OWNER/REPO` at a "
                            "40-character commit, in `wip/`")
    if lines and not legacy:
        problems.append("assignment.md: a WIP SDK sits beside a legacy SDK; add the "
                        "'- Legacy SDK:' line or drop the WIP SDK")
    return bool(lines)
TASK_SLUG = re.compile(r"^\s*- \[[ xX]\] `(?P<slug>[^`]+)`")
REQUIREMENT = re.compile(r"^###\s+Requirement\s+AR(?P<n>\d+)\b")
CRITERION = re.compile(r"^\s*\d+\.\s")
REQUIREMENT_CITE = re.compile(r"\bAR(?P<n>\d+)(?:\.(?P<m>\d+))?\b")
DESIGN_SECTION = re.compile(r"^###\s+D(?P<n>\d+)\b")
SECTION_CITE = re.compile(r"§D(?P<n>\d+)\b")
# A stub body's failure: the quoted word alone, or with a reason after a colon.
UNIMPLEMENTED = re.compile(r"""["']unimplemented(?::[^"'\n]*)?["']""")


def validate_surface(surface: Any) -> list[str]:
    """Check a ``legacy-surface.json`` value; return its problems."""
    if not isinstance(surface, dict) or set(surface) != SURFACE_FIELDS:
        return [f"expected exactly the fields {', '.join(sorted(SURFACE_FIELDS))}"]
    errors = []
    if surface["schema_version"] != 1:
        errors.append("schema_version: expected 1")
    legacy = surface["legacy"]
    if not (
        isinstance(legacy, dict)
        and set(legacy) == {"path", "head"}
        and all(isinstance(legacy[key], str) and legacy[key] for key in legacy)
    ):
        errors.append("legacy: expected a path and a head")
    symbols = surface["symbols"]
    if surface["status"] == "listed":
        if not isinstance(surface["command"], str) or not surface["command"].strip():
            errors.append("command: name the command that listed the symbols")
        if surface["reason"] is not None:
            errors.append("reason: a listed surface has none")
        if not isinstance(symbols, list) or not symbols:
            errors.append("symbols: the command listed no symbol")
        elif not all(isinstance(s, str) and s and not re.search(r"\s", s) for s in symbols):
            errors.append("symbols: each is one name with no spaces")
        elif symbols != sorted(set(symbols)):
            errors.append("symbols: sort them and list each once")
    elif surface["status"] == "not-run":
        if not isinstance(surface["reason"], str) or not surface["reason"].strip():
            errors.append("reason: say why no surface command could run")
        if symbols != []:
            errors.append("symbols: a not-run surface lists none")
    else:
        errors.append("status: expected listed or not-run")
    return errors


def prose_lines(text: str) -> list[tuple[int, str, str]]:
    """Each line outside code fences, with its number and ``##`` section."""
    result = []
    section = ""
    fence: tuple[str, int] | None = None
    for number, line in enumerate(text.splitlines(), start=1):
        stripped = line.lstrip()
        if fence:
            marker, length = fence
            if re.fullmatch(rf"{re.escape(marker)}{{{length},}}\s*", stripped):
                fence = None
            continue
        if opening := re.match(r"(?P<marker>`{3,}|~{3,})", stripped):
            fence = (opening["marker"][0], len(opening["marker"]))
            continue
        if line.startswith("## "):
            section = line[3:].strip().lower()
        result.append((number, section, line))
    return result


Row = tuple[int, dict[str, str]]


def tables(lines: list[tuple[int, str, str]], section: str) -> list[tuple[list[str], list[Row]]]:
    """The Markdown tables of one section: each header and its rows by column."""
    found: list[tuple[list[str], list[Row]]] = []
    previous = -1
    for number, name, line in lines:
        if name != section or not line.lstrip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if not found or number != previous + 1:
            found.append(([cell.lower() for cell in cells], []))
        elif not all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            header, rows = found[-1]
            rows.append((number, dict(zip(header, cells))))
        previous = number
    return found


def table_with(
    lines: list[tuple[int, str, str]], section: str, columns: tuple[str, ...]
) -> list[Row] | None:
    """Rows of the first table in ``section`` with every column, or None."""
    for header, rows in tables(lines, section):
        if all(column in header for column in columns):
            return [(n, {c: row.get(c, "") for c in header}) for n, row in rows]
    return None


def code_spans(cell: str) -> list[str]:
    return [span.strip("`") for span in INLINE_CODE.findall(cell)]


def matches(pattern: str, symbol: str) -> bool:
    return symbol.startswith(pattern[:-1]) if pattern.endswith("*") else symbol == pattern


def check_surface(
    folder: Path, architecture: Path, reports: list[dict[str, Any]], problems: list[str]
) -> None:
    """Cross-check the legacy surface, the compatibility table and report.json."""
    path = folder / "breaking-changes" / SURFACE_FILE
    if not path.is_file():
        problems.append(
            f"{path}: add it with the rewrite guide's 'scripts/rewrite/breaking_changes.py "
            "surface' and the assignment's legacy surface command"
        )
        return
    try:
        surface = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        problems.append(f"{path}: not JSON ({error})")
        return
    if errors := validate_surface(surface):
        problems.extend(f"{path}: {error}" for error in errors)
        return
    lines = prose_lines(architecture.read_text(encoding="utf-8"))
    rows = table_with(lines, "compatibility policy", ("id", "legacy surface", "category"))
    if rows is None:
        problems.append(
            f"{architecture}: under '## Compatibility policy', add the legacy surface "
            "table with ID, Legacy surface and Category columns"
        )
        return
    surfaces: dict[str, list[str]] = {}
    for number, row in rows:
        ids = code_spans(row["id"]) or [row["id"]]
        surface_id = ids[0]
        category = row["category"].strip("`* ").lower()
        if category not in CATEGORIES:
            problems.append(
                f"{architecture}:{number}: category of `{surface_id}` is one of "
                + ", ".join(CATEGORIES)
            )
        patterns = code_spans(row["legacy surface"])
        if not patterns:
            problems.append(
                f"{architecture}:{number}: name `{surface_id}`'s legacy symbols as "
                "`<symbol>` or `<prefix>*`"
            )
        surfaces[surface_id] = patterns
        if surface["status"] == "listed":
            for pattern in patterns:
                if not any(matches(pattern, symbol) for symbol in surface["symbols"]):
                    problems.append(
                        f"{architecture}:{number}: `{pattern}` matches no symbol in "
                        f"{SURFACE_FILE}"
                    )
        if category in CATEGORIES and category != "preserve":
            if not any(entry.get("surface") == surface_id for entry in reports):
                problems.append(
                    f"{architecture}:{number}: `{surface_id}` is '{category}', so "
                    "report.json needs a break whose surface is it"
                )
    for entry in reports:
        if (name := entry.get("surface")) is not None and name not in surfaces:
            problems.append(
                f"{folder}: break `{entry.get('id')}` names surface `{name}`, which "
                "no compatibility table row has"
            )
    if surface["status"] != "listed":
        return
    patterns = [pattern for found in surfaces.values() for pattern in found]
    missing = [s for s in surface["symbols"] if not any(matches(p, s) for p in patterns)]
    for symbol in missing[:20]:
        problems.append(f"{path}: `{symbol}` has no compatibility table row")
    if len(missing) > 20:
        problems.append(f"{path}: {len(missing) - 20} more symbols have no row")


def check_record(report: Path, folder: Path, specs: Path, problems: list[str]) -> None:
    """The report's own spec must still have the hash its run recorded."""
    relative = report.relative_to(folder / "breaking-changes").parts
    if relative == ("report.json",):
        name = f"{namespace_of(folder)}-architecture.md"
    elif len(relative) == 3 and relative[0] == "designs":
        name = f"{namespace_of(folder)}-design-{relative[1]}.md"
    else:
        return
    found = sorted(specs.rglob(name))
    if len(found) != 1:
        return
    try:
        run = json.loads(report.read_text(encoding="utf-8"))["inputs"]["run"] or {}
    except (OSError, ValueError, KeyError, TypeError):
        return
    digest = hashlib.sha256(found[0].read_bytes()).hexdigest()
    records = [r for r in run.get("records", []) if Path(str(r.get("path"))).name == name]
    if not records or records[0].get("sha256") != digest:
        problems.append(
            f"{report}: its run doesn't record {name} as it is now; run the rewrite "
            "guide's 'scripts/rewrite/breaking_changes.py render' with --specs again"
        )


def check_citations(
    architecture: Path | None, designs: list[Path], problems: list[str]
) -> None:
    """Each AR<n>[.<m>] names a requirement and criterion; each §D<n> a section."""
    criteria: dict[int, int] = {}
    if architecture is not None:
        current = None
        for _, _, line in prose_lines(architecture.read_text(encoding="utf-8")):
            if heading := REQUIREMENT.match(line):
                current = int(heading["n"])
                criteria[current] = 0
            elif line.startswith("#"):
                current = None
            elif current is not None and CRITERION.match(line):
                criteria[current] += 1
    for path in [*([architecture] if architecture else []), *designs]:
        lines = prose_lines(path.read_text(encoding="utf-8"))
        sections = {int(m["n"]) for _, _, line in lines if (m := DESIGN_SECTION.match(line))}
        for number, section, line in lines:
            if architecture is not None and not REQUIREMENT.match(line):
                for cite in REQUIREMENT_CITE.finditer(line):
                    n, m = int(cite["n"]), cite["m"]
                    if n not in criteria or (m and not 1 <= int(m) <= criteria[n]):
                        problems.append(
                            f"{path}:{number}: {cite[0]} names no requirement criterion "
                            f"in {architecture.name}"
                        )
            if path in designs and section == "tasks":
                for cite in SECTION_CITE.finditer(line):
                    if int(cite["n"]) not in sections:
                        problems.append(f"{path}:{number}: {cite[0]} names no '### D{cite['n']}'")


def check_files(path: Path, root: Path, problems: list[str]) -> None:
    """A design's ``## Files`` table, and the stubs and models it lands."""
    text = path.read_text(encoding="utf-8")
    lines = prose_lines(text)
    tasks = {m["slug"] for _, s, line in lines if s == "tasks" and (m := TASK_SLUG.match(line))}
    replaced = {
        span
        for _, s, line in lines
        if s == "tasks" and line.lstrip().startswith("- Replaces")
        for span in code_spans(line)
    }
    rows = table_with(lines, "files", ("path", "holds", "lands with"))
    if rows is None:
        problems.append(
            f"{path}: give '## Files' a table with Path, Holds and Lands with columns"
        )
        return
    for number, row in rows:
        files = code_spans(row["path"])
        holds = row["holds"].strip("` ").lower()
        lands = (code_spans(row["lands with"]) or [row["lands with"].strip()])[0]
        if len(files) != 1:
            problems.append(f"{path}:{number}: name one file as `path` in each row")
            continue
        if holds not in HOLDS:
            problems.append(f"{path}:{number}: Holds is one of {', '.join(HOLDS)}")
        if lands != "spec" and lands not in tasks:
            problems.append(
                f"{path}:{number}: Lands with is `spec` or a task in this spec's '## Tasks'"
            )
            continue
        if holds in SPEC_ONLY and lands != "spec":
            problems.append(f"{path}:{number}: a {holds} lands with the spec")
        if holds == "generated" and lands == "spec":
            problems.append(f"{path}:{number}: a generator task lands generated output")
        if lands != "spec":
            continue
        if holds == "stub" and files[0] not in replaced:
            problems.append(
                f"{path}:{number}: no task's '- Replaces' bullet names the stub file {files[0]}"
            )
        target = root / files[0]
        if not target.is_file():
            problems.append(f"{path}:{number}: {files[0]} lands with the spec; add it to this PR")


def check_contracts(path: Path, problems: list[str]) -> None:
    """Each rule under a design's ``## Contracts`` has a table of its cases."""
    rules: dict[int, bool] = {}
    current = None
    header = False
    for number, section, line in prose_lines(path.read_text(encoding="utf-8")):
        if section != "contracts":
            continue
        if line.startswith("### "):
            current, header = number, False
            rules[current] = False
        elif current is not None and line.lstrip().startswith("|"):
            cells = [c.strip().lower() for c in line.strip().strip("|").split("|")]
            if not header and "input" in cells and "expected" in cells:
                rules[current] = True
            header = True
        else:
            header = False
    for number, cased in rules.items():
        if not cased:
            problems.append(
                f"{path}:{number}: give this rule a table of its cases with Input and "
                "Expected columns; leave the algorithm to code"
            )


TASK_ITEM = re.compile(r"^(?P<indent>\s*)- \[(?P<box>[ xX])\] `(?P<slug>[^`]+)`(?P<title>.*)$")
BULLET = re.compile(r"^(?P<indent>\s*)- (?P<text>.*)$")
CHANGE = re.compile(r"^(?:Adds|Changes|Replaces|Removes|Deletes|Moves)\b")
LOCAL_REQUIREMENT = re.compile(r"^###\s+Requirement\s+(?P<id>[^:\s]+)")
LOCAL_ID = re.compile(r"^(?P<prefix>[A-Z][A-Za-z]*)(?P<n>\d+)$")
_ID = r"(?:§D\d+|[A-Z]{1,3}\d+(?:\.\d+)?)"
# A title's list of requirement, criterion or section IDs, such as `(AR1, §D2)`.
TITLE_IDS = re.compile(rf"\(\s*{_ID}(?:\s*,\s*{_ID})*\s*\)")
MODULE_LIST = re.compile(r"^-\s+Module list:\s+`(?P<list>[^`]+)`[^`]*`(?P<manifest>[^`]+)`")


class Task:
    def __init__(self, number: int, indent: int, match: re.Match[str]) -> None:
        self.number, self.indent = number, indent
        self.slug, self.ticked = match["slug"], match["box"] != " "
        self.parallel = "(**PARALLEL**)" in match["title"]
        self.phase = "(**PHASE**)" in match["title"]
        self.children: list[Task] = []
        self.text = [match["title"]]
        self.changes: list[str] = []
        self.bullets: list[list[Any]] = []  # [line number, text]


def parse_tasks(lines: list[tuple[int, str, str]]) -> list[Task]:
    """The ``## Tasks`` list as Avoozl's graph script reads it."""
    roots: list[Task] = []
    stack: list[Task] = []
    bullet: tuple[Task, int, bool] | None = None  # owner, indent, names a change
    for number, section, line in lines:
        if section != "tasks" or not line.strip():
            continue
        indent = len(line) - len(line.lstrip())
        if line.lstrip().startswith("#"):
            bullet = None
            continue
        if item := TASK_ITEM.match(line):
            bullet = None
            while stack and stack[-1].indent >= indent:
                stack.pop()
            task = Task(number, indent, item)
            (stack[-1].children if stack else roots).append(task)
            stack.append(task)
        elif (point := BULLET.match(line)) and stack:
            owner = next((t for t in reversed(stack) if t.indent < indent), None)
            if owner is None:
                continue
            owner.text.append(point["text"])
            owner.bullets.append([number, point["text"]])
            bullet = (owner, indent, bool(CHANGE.match(point["text"])))
            if bullet[2]:
                owner.changes.append(point["text"])
        elif bullet and indent > bullet[1]:
            owner, _, change = bullet
            owner.text[-1] += " " + line.strip()
            owner.bullets[-1][1] += " " + line.strip()
            if change:
                owner.changes[-1] += " " + line.strip()
    return roots


def leaves(tasks: list[Task]) -> list[Task]:
    return [leaf for task in tasks for leaf in (leaves(task.children) if task.children else [task])]


def waits_on(roots: list[Task]) -> dict[str, set[str]]:
    """Every leaf each leaf waits on, directly or through others."""
    direct: dict[str, set[str]] = {}

    def run(tasks: list[Task], parallel: bool, waits: set[str]) -> set[str]:
        done: set[str] = set()
        for task in tasks:
            if task.children:
                finished = run(task.children, task.parallel, waits)
            else:
                direct[task.slug] = set(waits)
                finished = {task.slug}
            if parallel:
                done |= finished
            else:
                waits = done = finished
        return done

    run(roots, False, set())
    closed: dict[str, set[str]] = {}

    def close(slug: str) -> set[str]:
        if slug not in closed:
            closed[slug] = set()
            for before in direct.get(slug, ()):
                closed[slug] |= {before, *close(before)}
        return closed[slug]

    return {slug: close(slug) for slug in direct}


def is_path(span: str) -> bool:
    """A code span that names one file, such as `src/a.py` or `.gitattributes`."""
    if re.search(r"[\s()<>*{}=:,;|'\"$]", span):
        return False
    if "/" not in span:
        # A bare name, such as `go.work`, but not a symbol, such as `client.Call`.
        return bool(re.fullmatch(r"\.?[A-Za-z0-9_-]+(?:\.[a-z0-9]{1,5})+", span))
    name = span.rstrip("/").rsplit("/", 1)[-1]
    return name.startswith(".") or "." in name


def check_tasks(path: Path, kind: str, problems: list[str]) -> dict[str, set[str]]:
    """Lint a spec's tasks: requirement coverage and side-by-side file edits.

    Returns the files each leaf adds or changes: its ``## Files`` rows and the
    paths in its bullets that start with Adds, Changes, Replaces, Removes,
    Deletes or Moves.
    """
    lines = prose_lines(path.read_text(encoding="utf-8"))
    roots = parse_tasks(lines)
    tasks = leaves(roots)

    def text(items: list[Task]) -> str:
        return " ".join(" ".join(item.text) + " " + text(item.children) for item in items)

    def implements(items: list[Task]) -> str:
        return " ".join(
            " ".join(b[1] for b in item.bullets if b[1].startswith("Implements:"))
            + " " + implements(item.children)
            for item in items
        )

    cited = implements(roots) if kind == "architecture" else text(roots)
    check_coverage(path, kind, lines, cited, problems)

    def titles(items: list[Task]) -> None:
        for item in items:
            if ids := TITLE_IDS.search(item.text[0]):
                problems.append(
                    f"{path}:{item.number}: move {ids[0]} from the title of `{item.slug}` "
                    "to an '- Implements:' bullet"
                )
            titles(item.children)

    titles(roots)
    files: dict[str, set[str]] = {
        task.slug: {s for c in task.changes for s in code_spans(c) if is_path(s)}
        for task in tasks
    }
    for _, row in table_with(lines, "files", ("path", "lands with")) or []:
        lands = (code_spans(row["lands with"]) or [""])[0]
        if lands in files:
            files[lands].update(code_spans(row["path"]))
    before = waits_on(roots)
    for i, first in enumerate(tasks):
        for second in tasks[i + 1 :]:
            if first.ticked or second.ticked or first.slug in before.get(second.slug, ()):
                continue
            if second.slug in before.get(first.slug, ()):
                continue
            for shared in sorted(files[first.slug] & files[second.slug]):
                problems.append(
                    f"{path}:{second.number}: `{first.slug}` and `{second.slug}` can run "
                    f"side by side, and both change `{shared}`; order them, or give the "
                    "edit to one of them"
                )
    return files


def check_coverage(
    path: Path, kind: str, lines: list[tuple[int, str, str]], cited: str, problems: list[str]
) -> None:
    """Every requirement, or each criterion of a design's, has a task citing it.

    In the architecture, ``cited`` is the tasks' ``- Implements:`` bullets,
    and each ``AR<n>.<m>`` criterion, or ``AR<n>`` with no criteria, must be
    named there: a task that names only ``AR<n>`` covers none of its
    criteria."""
    if kind == "architecture":
        cites = {(int(m["n"]), m["m"]) for m in REQUIREMENT_CITE.finditer(expand_ranges(cited))}
        heads: dict[int, tuple[int, list[int]]] = {}
        current = None
        for number, section, line in lines:
            if heading := REQUIREMENT.match(line):
                current = int(heading["n"])
                heads[current] = (number, [])
            elif line.startswith("#"):
                current = None
            elif current is not None and section == "requirements" and CRITERION.match(line):
                heads[current][1].append(number)
        for n, (number, criteria) in heads.items():
            if not criteria:
                if not any(cite[0] == n for cite in cites):
                    problems.append(
                        f"{path}:{number}: no task's '- Implements:' bullet names AR{n}"
                    )
                continue
            for m, line_number in enumerate(criteria, start=1):
                if (n, str(m)) not in cites:
                    problems.append(
                        f"{path}:{line_number}: no task's '- Implements:' bullet names AR{n}.{m}"
                    )
        return
    # Each design requirement ID, its heading line and its criteria's lines.
    requirements: dict[str, tuple[int, list[int]]] = {}
    current = None
    for number, section, line in lines:
        if section != "requirements":
            continue
        if heading := LOCAL_REQUIREMENT.match(line):
            match = LOCAL_ID.match(heading["id"])
            current = None
            if not match or match["prefix"] in ("AR", "D"):
                problems.append(
                    f"{path}:{number}: give this requirement an ID of letters and a "
                    "number, such as `### Requirement F1: <title>`, with letters other "
                    "than AR and D"
                )
                continue
            current = heading["id"]
            requirements[current] = (number, [])
        elif line.startswith("#"):
            current = None
        elif current is not None and CRITERION.match(line):
            requirements[current][1].append(number)
    cites = set(re.findall(r"\b[A-Z][A-Za-z]*\d+(?:\.\d+)?\b", cited))
    for name, (number, criteria) in requirements.items():
        if name in cites:
            continue
        if not criteria and not any(cite.startswith(name + ".") for cite in cites):
            problems.append(f"{path}:{number}: no task in '## Tasks' cites {name}")
        for m, line in enumerate(criteria, start=1):
            if f"{name}.{m}" not in cites:
                problems.append(
                    f"{path}:{line}: no task in '## Tasks' cites {name}.{m} or {name}"
                )


def check_module_list(
    specs: Path, namespace: str, root: Path, files: dict[Path, dict[str, set[str]]],
    problems: list[str],
) -> None:
    """A module a design adds is in the module list the foundation names."""
    found = sorted(specs.rglob(f"{namespace}-design-foundation.md"))
    if len(found) != 1:
        return
    declared = [
        match
        for _, section, line in prose_lines(found[0].read_text(encoding="utf-8"))
        if section == "files" and (match := MODULE_LIST.match(line))
    ]
    if not declared:
        return
    listing, manifest = declared[0]["list"], declared[0]["manifest"]
    target = root / listing
    listed = (
        {line.strip() for line in target.read_text(encoding="utf-8").splitlines()}
        if target.is_file()
        else set()
    )
    def manifests(path: Path) -> list[tuple[int, str, str]]:
        lines = prose_lines(path.read_text(encoding="utf-8"))
        rows = []
        for number, row in table_with(lines, "files", ("path", "lands with")) or []:
            spans = code_spans(row["path"])
            if len(spans) == 1 and spans[0].rsplit("/", 1)[-1] == manifest:
                lands = (code_spans(row["lands with"]) or [row["lands with"].strip()])[0]
                rows.append((number, spans[0], lands))
        return rows

    # A later design that changes a foundation module's build file adds no module.
    foundation = {file for _, file, _ in manifests(found[0])}
    for path, changes in files.items():
        for number, file, lands in manifests(path):
            if path != found[0] and file in foundation:
                continue
            module = file.rsplit("/", 1)[0] if "/" in file else "."
            if module in listed or listing in changes.get(lands, ()):
                continue
            where = "in this PR" if lands == "spec" else f"in `{lands}`, which adds it"
            problems.append(
                f"{path}:{number}: `{file}` adds the module `{module}`, which "
                f"`{listing}` doesn't list; add its line {where}"
            )


DECLARATION = re.compile(
    r"^(?:Adds|Changes|Replaces|Removes|Deletes|Moves|Uses|Rollback|Depends on spec|"
    r"Writes spec|Door|Refines|Implements)\b"
)
DEPENDS = re.compile(r"^Depends on spec:\s*`(?P<spec>[^`]+)`")
# `name` in `path`, or `name` <one word, such as job> in `path`.
USED_IN = re.compile(r"`(?P<name>[^`]+)`(?:\s+\w+)?\s+in\s+`(?P<path>[^`]+)`")


def declare(task: Task, rows: dict[str, set[str]]) -> None:
    """Read a leaf's ``Adds``, ``Uses`` and ``Depends on spec`` bullets.

    A task adds the files its ``## Files`` rows land with it, the paths in
    its ``Adds`` bullets, every name in an ``Adds:`` bullet, and the spec a
    ``Writes spec:`` bullet names. Each code span in a ``Uses:`` bullet is a
    name it uses; `` `name` in `path` `` uses a name an existing file holds.
    The code spans of every other acceptance bullet are its claims.
    """
    task.adds = set(rows.get(task.slug, ()))
    # What only this task may add: its rows and its ``Adds:`` names. A plain
    # ``Adds`` bullet can also say what it changes, so it claims no name alone.
    task.owns = set(task.adds)
    task.uses: list[tuple[int, str, str | None]] = []
    task.claims: list[tuple[int, str]] = []
    task.depends: set[str] = set()
    task.declares_uses = False
    for number, text in task.bullets:
        if text.startswith("Uses:"):
            task.declares_uses = True
            body = text[len("Uses:") :]
            task.uses.extend((number, m["name"], m["path"]) for m in USED_IN.finditer(body))
            task.uses.extend((number, span, None) for span in code_spans(USED_IN.sub("", body)))
        elif text.startswith(("Adds:", "Writes spec:")):
            task.adds.update(code_spans(text))
            task.owns.update(code_spans(text))
        elif text.startswith("Adds"):
            task.adds.update(span for span in code_spans(text) if is_path(span))
        elif depends := DEPENDS.match(text):
            task.depends.add(depends["spec"])
        elif not DECLARATION.match(text):
            for span in code_spans(text):
                task.claims.extend((number, token) for token in span.split())


def check_order(paths: list[Path], root: Path, problems: list[str]) -> None:
    """Each task uses only what an earlier task, a spec it depends on, or the
    head provides, and its acceptance names nothing a later task adds."""
    specs: dict[str, tuple[Path, list[Task], dict[str, set[str]]]] = {}
    for path in paths:
        lines = prose_lines(path.read_text(encoding="utf-8"))
        roots = parse_tasks(lines)
        rows: dict[str, set[str]] = {}
        for _, row in table_with(lines, "files", ("path", "lands with")) or []:
            lands = (code_spans(row["lands with"]) or [""])[0]
            rows.setdefault(lands, set()).update(code_spans(row["path"]))
        tasks = leaves(roots)
        for task in tasks:
            declare(task, rows)
        specs[path.stem] = (path, tasks, waits_on(roots))
    architecture = next((stem for stem in specs if stem.endswith("-architecture")), None)

    def reach(stems: set[str]) -> set[str]:
        seen: set[str] = set()
        while stems:
            stem = stems.pop()
            if stem in seen or stem not in specs:
                continue
            seen.add(stem)
            stems |= {d for task in specs[stem][1] for d in task.depends}
        return seen

    for stem, (path, tasks, before) in specs.items():
        adders: dict[str, list[Task]] = {}
        for task in tasks:
            for name in sorted(task.adds):
                adders.setdefault(name, []).append(task)
        for name, owners in adders.items():
            owners = [task for task in owners if name in task.owns]
            if len(owners) > 1:
                problems.append(
                    f"{path}:{owners[1].number}: `{owners[0].slug}` and `{owners[1].slug}` "
                    f"both add `{name}`; give it to one, and have the other say Changes or Uses"
                )
        for task in tasks:
            if task.ticked:
                continue
            if not task.declares_uses:
                problems.append(
                    f"{path}:{task.number}: `{task.slug}` has no '- Uses:' bullet; name "
                    "the files, jobs, symbols or modules it builds on, or write '- Uses: none'"
                )
            earlier = before.get(task.slug, set()) | {task.slug}
            provided = {name for t in tasks if t.slug in earlier for name in t.adds}

            def later(name: str) -> str | None:
                others = [t.slug for t in adders.get(name, []) if t.slug not in earlier]
                if not others:
                    return None
                when = "after it" if task.slug in before.get(others[0], ()) else "side by side with it"
                return f"`{others[0]}` adds it {when}"

            depends = {d for t in tasks if t.slug in earlier for d in t.depends}
            if architecture and stem != architecture:
                depends.add(architecture)
            chain = reach(depends) - {stem}
            outside = {name for s in chain for t in specs[s][1] for name in t.adds}
            for number, name, where in task.uses:
                if name in provided:
                    continue
                if found := later(name):
                    problems.append(
                        f"{path}:{number}: `{task.slug}` uses `{name}`, but {found}; "
                        "order that task first, or move the use"
                    )
                    continue
                if name in outside:
                    continue
                if where is not None:
                    target = root / where
                    if target.is_file() and name in target.read_text(encoding="utf-8", errors="replace"):
                        continue
                    problems.append(
                        f"{path}:{number}: `{task.slug}` uses `{name}` in `{where}`, but "
                        f"`{where}` at the head doesn't hold it, and no earlier task adds it"
                    )
                    continue
                if not name.startswith("/") and (root / name).exists():
                    continue
                other = sorted(
                    s for s in specs
                    if s != stem and s not in chain and any(name in t.adds for t in specs[s][1])
                )
                if other:
                    problems.append(
                        f"{path}:{number}: `{task.slug}` uses `{name}`, which spec "
                        f"`{other[0]}` adds; add '- Depends on spec: `{other[0]}`' to this "
                        "task or an earlier one"
                    )
                else:
                    problems.append(
                        f"{path}:{number}: `{task.slug}` uses `{name}`, which no earlier "
                        "task, no spec it depends on and no file at the head provides"
                    )
            for number, token in sorted(set(task.claims)):
                if token not in provided and (found := later(token)):
                    problems.append(
                        f"{path}:{number}: `{task.slug}`'s acceptance names `{token}`, but "
                        f"{found}, so this task's PR can't prove the line; move the line "
                        "to that task"
                    )


DEPENDENCY_RULES = re.compile(r"^-\s+Dependency rules:\s+`(?P<path>[^`]+)`")


class Component:
    """A row of the architecture's ``## Components`` table."""

    def __init__(self, number: int, label: str, spans: list[str], owner: str, internal: bool) -> None:
        self.number, self.label, self.owner, self.internal = number, label, owner, internal
        # A span that ends in `/` is the package's folder; any other names the package.
        self.folders = {s.rstrip("/") for s in spans if s.endswith("/")}
        self.names = {s for s in spans if not s.endswith("/")}

    def used_by(self, span: str) -> bool:
        """Whether a code span names this component, a symbol of it or a file in it."""
        span = span.rstrip("/")
        for name in self.names:
            if span == name or span.startswith((name + "/", name + ".")):
                return True
            if "/" not in span and name.startswith(span + "/"):
                return True
        return any(span == f or span.startswith(f + "/") for f in self.folders)

    def added_by(self, span: str) -> bool:
        """Whether an ``Adds`` span names this package itself, not a file in it."""
        span = span.rstrip("/")
        if span in self.names or span in self.folders:
            return True
        return "/" not in span and any(name.startswith(span + "/") for name in self.names)


def components(lines: list[tuple[int, str, str]]) -> list[Component]:
    found = next(
        (rows for header, rows in tables(lines, "components") if "component" in header and rows), []
    )
    result = []
    for number, row in found:
        owners = [c for c in row if c == "owner" or c.endswith(" owner")]
        owner = (code_spans(row[owners[0]]) or [""])[0] if owners else ""
        spans = [s for c in row if "package" in c or "path" in c for s in code_spans(row[c])]
        public = " ".join(row[c] for c in row if "public" in c).strip().lower()
        internal = public.startswith("internal") or any(
            "internal" in span.strip("/").split("/") for span in spans
        )
        label = (code_spans(row.get("component", "")) or [row.get("component", "")])[0]
        result.append(Component(number, label, spans, owner, internal))
    return result


def check_graph(
    architecture: Path,
    designs: list[Path],
    specs: Path,
    namespace: str,
    changes: dict[Path, dict[str, set[str]]],
    problems: list[str],
) -> None:
    """The task graph checks a script can decide across the specs.

    Each open leaf names the files it writes; a task that uses a component
    waits on the task that owns it; a task that adds a public package or a
    module has a one-way ``Door:`` bullet and, when the architecture names a
    dependency rules file, a line in it; and no two tasks that can run at the
    same time, in one spec or two, write the same file or both need a file
    only one task at a time may change.
    """
    lines = prose_lines(architecture.read_text(encoding="utf-8"))
    table = components(lines)
    rules = next(
        (m["path"] for _, s, line in lines if s == "dependency direction" and (m := DEPENDENCY_RULES.match(line))),
        None,
    )
    found = sorted(specs.rglob(f"{namespace}-design-foundation.md"))
    listing = manifest = None
    if len(found) == 1:
        declared = [
            m
            for _, section, line in prose_lines(found[0].read_text(encoding="utf-8"))
            if section == "files" and (m := MODULE_LIST.match(line))
        ]
        if declared:
            listing, manifest = declared[0]["list"], declared[0]["manifest"]
    single = {path for path in (listing, rules) if path and not path.endswith("/")}

    def needs_alone(span: str) -> bool:
        return span in single or bool(manifest and span.rsplit("/", 1)[-1] == manifest)

    # Every spec's open leaves, what each waits on inside its spec, and its writes.
    graph: dict[Path, tuple[list[Task], dict[str, set[str]]]] = {}
    for path in [architecture, *designs]:
        roots = parse_tasks(prose_lines(path.read_text(encoding="utf-8")))
        tasks = leaves(roots)
        rows = {slug: files for slug, files in changes.get(path, {}).items()}
        for task in tasks:
            declare(task, {})
            spans = [s for c in task.changes for s in code_spans(c)]
            task.writes = set(rows.get(task.slug, set()))
            task.writes |= {s for s in spans if is_path(s) or s.endswith("/")}
            for _, text in task.bullets:
                if match := WRITES.match(text):
                    task.writes.add(code_spans(text)[0])
            task.needs = {
                s
                for _, text in task.bullets
                if not text.startswith("Uses:")
                for s in code_spans(text)
                if needs_alone(s)
            }
        graph[path] = (tasks, waits_on(roots))
    arch_tasks, arch_before = graph[architecture]
    writers = {
        m["stem"]: task
        for task in arch_tasks
        for _, text in task.bullets
        if (m := WRITES.match(text))
    }
    groups: dict[str, list[Task]] = {}

    def index(items: list[Task]) -> None:
        for item in items:
            groups[item.slug] = leaves([item]) if item.children else [item]
            index(item.children)

    index(parse_tasks(lines))

    def specs_before(path: Path, task: Task) -> set[str]:
        """The specs whose every task lands before ``task`` starts."""
        tasks, before = graph[path]
        earlier = before.get(task.slug, set()) | {task.slug}
        stems = {d for t in tasks if t.slug in earlier for d in t.depends}
        if path != architecture and (writer := writers.get(path.stem)):
            stems |= specs_before(architecture, writer)
        seen: set[str] = set()
        while stems:
            stem = stems.pop()
            if stem in seen:
                continue
            seen.add(stem)
            if stem in writers:
                writer = writers[stem]
                earlier = arch_before.get(writer.slug, set()) | {writer.slug}
                stems |= {d for t in arch_tasks if t.slug in earlier for d in t.depends}
        return seen

    def arch_before_of(path: Path, task: Task) -> set[str]:
        """The architecture tasks that land before ``task`` starts."""
        if path == architecture:
            return arch_before.get(task.slug, set())
        writer = writers.get(path.stem)
        return (arch_before.get(writer.slug, set()) | {writer.slug}) if writer else set()

    # The files each design's `## Files` rows land: with a task, or with the
    # spec, so with the architecture task that writes it.
    landed: dict[tuple[Path, str], set[str]] = {}
    for path in designs:
        for _, row in table_with(prose_lines(path.read_text(encoding="utf-8")), "files", ("path", "lands with")) or []:
            lands = (code_spans(row["lands with"]) or [row["lands with"].strip()])[0]
            owner = (architecture, writers[path.stem].slug) if lands == "spec" and path.stem in writers else (path, lands)
            landed.setdefault(owner, set()).update(code_spans(row["path"]))
    for path, (tasks, _) in graph.items():
        for task in tasks:
            task.writes |= landed.get((path, task.slug), set())
            task.needs |= {s for s in task.writes if needs_alone(s)}

    for path, (tasks, _) in graph.items():
        for task in tasks:
            if task.ticked:
                continue
            if not task.writes:
                problems.append(
                    f"{path}:{task.number}: `{task.slug}` names no file it writes; give each "
                    "path in an `Adds`, `Changes`, `Replaces`, `Removes`, `Deletes` or `Moves` "
                    "bullet, or a `## Files` row that lands with it"
                )
            added = [
                c
                for c in table
                if any(
                    c.added_by(s) for _, text in task.bullets if CHANGE.match(text) for s in code_spans(text)
                )
            ]
            new = {s for _, text in task.bullets if text.startswith("Adds") for s in code_spans(text)}
            new |= landed.get((path, task.slug), set())
            modules = sorted(s for s in new if manifest and s.rsplit("/", 1)[-1] == manifest)
            public = [f"the package `{c.label}`" for c in added if not c.internal]
            public += [f"the module `{m}`" for m in modules]
            door = any(re.match(r"Door:\s*one-way\b", text) for _, text in task.bullets)
            if public and not door:
                problems.append(
                    f"{path}:{task.number}: `{task.slug}` adds {public[0]}; give it a "
                    "'- Door: one-way: <what is exported, who consumes it, why it cannot be "
                    "undone>' bullet"
                )
            if rules and added:
                folder = rules.endswith("/")
                if not any(w == rules or (folder and w.startswith(rules)) for w in task.writes):
                    problems.append(
                        f"{path}:{task.number}: `{task.slug}` adds the package `{added[0].label}`; "
                        f"name its line in `{rules}` in an `Adds` or `Changes` bullet"
                    )
            if path != architecture:
                continue
            # A component this task uses lands before it starts.
            before = specs_before(path, task)
            earlier = arch_before.get(task.slug, set())
            spans = [s for _, s, _ in task.uses] + [token for _, token in task.claims]
            reported: set[str] = set()
            for span in spans:
                for c in table:
                    if c.label in reported or not c.used_by(span) or c.owner == task.slug:
                        continue
                    if any(c.added_by(s) for s in task.adds):
                        continue
                    if c.owner in writers and writers[c.owner] is task:
                        continue
                    providers = [t for t in arch_tasks if any(c.added_by(s) for s in t.adds)]
                    if any(t.slug not in earlier and span in t.owns for t in providers):
                        continue  # check_order already names the later task
                    stems = {stem for stem, w in writers.items() if w in providers}
                    if c.owner in writers:
                        stems.add(c.owner)
                    builds = [t for t in providers if t not in writers.values()]
                    builds += groups.get(c.owner, []) if c.owner not in writers else []
                    met = bool(stems & before) or any(t.slug in earlier for t in builds)
                    if task in writers.values():
                        # A design waits on the stubs below it: the spec PR
                        # of an earlier writing task lands them.
                        met = met or any(
                            w.slug in earlier for stem, w in writers.items() if stem in stems
                        )
                    if not met:
                        reported.add(c.label)
                        how = (
                            f"add '- Depends on spec: `{c.owner}`' to it or an earlier task"
                            if c.owner in writers or c.owner not in groups
                            else f"order it after `{c.owner}`"
                        )
                        problems.append(
                            f"{path}:{task.number}: `{task.slug}` uses `{span}` of the "
                            f"`{c.label}` component, which `{c.owner}` owns, but doesn't wait "
                            f"on it; {how}"
                        )
    # Tasks in two specs that can run at the same time.
    items = [(path, task) for path, (tasks, _) in graph.items() for task in tasks if not task.ticked]
    starts = {(p, t.slug): (specs_before(p, t), arch_before_of(p, t)) for p, t in items}

    def ordered(a: tuple[Path, Task], b: tuple[Path, Task]) -> bool:
        (pa, ta), (pb, tb) = a, b
        if pa == pb:
            before = graph[pa][1]
            return ta.slug in before.get(tb.slug, ()) or tb.slug in before.get(ta.slug, ())
        for (p1, t1), (p2, t2) in ((a, b), (b, a)):
            stems, arch = starts[(p2, t2.slug)]
            if p1 == architecture:
                if t1.slug in arch:
                    return True
            elif p1.stem in stems:
                return True
        return False

    for i, first in enumerate(items):
        for second in items[i + 1 :]:
            if ordered(first, second):
                continue
            (pa, ta), (pb, tb) = first, second
            if pa != pb:
                for shared in sorted(ta.writes & tb.writes):
                    problems.append(
                        f"{pb}:{tb.number}: `{ta.slug}` in {pa.name} and `{tb.slug}` can run at "
                        f"the same time, and both change `{shared}`; order them, or give the "
                        "edit to one of them"
                    )
            for shared in sorted((ta.needs | (ta.writes & single)) & (tb.needs | (tb.writes & single))):
                if pa == pb and shared in ta.writes and shared in tb.writes:
                    continue  # check_tasks already names it
                if pa != pb and shared in ta.writes and shared in tb.writes:
                    continue
                problems.append(
                    f"{pb}:{tb.number}: `{ta.slug}` and `{tb.slug}` can run at the same time, "
                    f"and both need `{shared}`, which one task at a time may change; order "
                    "them, or give the edit to one of them"
                )


OWNED_TABLES = (
    ("components", "component", True),
    ("quality gates", "oracle", True),
    ("client pipeline and runtime roles", "role", False),
)


def check_owners(path: Path, problems: list[str]) -> None:
    """Each component, oracle and role row of the architecture names exactly one
    owner spec, and that spec is a row of ``## Component specs``."""
    lines = prose_lines(path.read_text(encoding="utf-8"))
    order = table_with(lines, "component specs", ("spec",))
    if order is None:
        return
    known = {span for _, row in order for span in code_spans(row["spec"])}
    for section, key, required in OWNED_TABLES:
        found = next(
            (rows for header, rows in tables(lines, section) if key in header and rows), None
        )
        if found is None:
            continue
        columns = [c for c in found[0][1] if c == "owner" or c.endswith(" owner")]
        if not columns:
            if required:
                problems.append(
                    f"{path}:{found[0][0] - 2}: give the {key} table under '## "
                    f"{section.capitalize()}' an Owner column that names one spec from "
                    "'## Component specs' in each row"
                )
            continue
        for number, row in found:
            label = (code_spans(row[key]) or [row[key]])[0]
            for column in columns:
                names = code_spans(row[column])
                unknown = [name for name in names if name not in known]
                if len(names) != 1:
                    problems.append(
                        f"{path}:{number}: the {column} of `{label}` names {len(names)} "
                        f"specs ({', '.join(names) or 'none'}); name exactly one"
                    )
                elif unknown:
                    problems.append(
                        f"{path}:{number}: the {column} of `{label}` is `{unknown[0]}`, "
                        "which '## Component specs' doesn't list"
                    )


# A scope item of the assignment, `SC<n>`: a bare `S<n>` would read S3, the
# service, in an obligation cell or an open decision as a scope item.
SCOPE_ITEM = re.compile(r"^-\s+`(?P<id>SC\d+)`")
RANGE = re.compile(
    r"\b(?P<prefix>[A-Z]{1,4}(?:\d+\.)?)(?P<low>\d+)`?\s*(?:–|-|to)\s*`?(?P=prefix)(?P<high>\d+)\b"
)


def expand_ranges(text: str) -> str:
    """``AR1.1–AR1.3`` or ``MCC1`` to ``MCC19`` written out as every ID."""
    def write(m: re.Match[str]) -> str:
        low, high = int(m["low"]), int(m["high"])
        if high <= low or high - low > 100:
            return m[0]
        return ", ".join(f"{m['prefix']}{n}" for n in range(low, high + 1))

    return RANGE.sub(write, text)
# The IDs ``docs/questions/clause-map-all.json`` scores; C14 is never scored.
SCORED = (*(f"A{n}" for n in range(1, 14)), *(f"C{n}" for n in (1, 2, 3, 4, 5, 6, 7, 8, 10, 13)))
OBLIGATION_ID = re.compile(r"\b[A-Z]{1,4}\d+(?:\.\d+[a-z]?)?\b")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)+")
COVERAGE_COLUMNS = ("obligation", "owner", "acceptance", "tasks", "tests")
RELEASE_COLUMNS = ("criterion", "required", "threshold", "if skipped")
COVERS = re.compile(r"^\s*-\s+Covers\b")


def scope_items(assignment: str) -> list[str]:
    """The scope item IDs of the assignment's ``## Scope``."""
    return [m["id"] for _, section, line in prose_lines(assignment)
            if section == "scope" and (m := SCOPE_ITEM.match(line))]


def task_slugs(specs: Path, namespace: str) -> set[str]:
    """Every task of the rewrite's epic, architecture and designs, ticked or not."""
    found: set[str] = set()

    def walk(tasks: list[Task]) -> None:
        for task in tasks:
            found.add(task.slug)
            walk(task.children)

    for path in sorted(specs.rglob("*.md")):
        if owns(namespace, path.stem):
            walk(parse_tasks(prose_lines(path.read_text(encoding="utf-8"))))
    return found


def section_text(lines: list[tuple[int, str, str]], section: str) -> str:
    return " ".join(line for _, name, line in lines if name == section)


def check_coverage_record(
    architecture: Path, assignment: str, folder: Path, designs: list[Path], slugs: set[str],
    problems: list[str],
) -> None:
    """The architecture's coverage record: one table under ``## Component
    specs`` with Obligation, Owner, Acceptance and Tasks columns. Each
    scope item of the assignment and each scored invariant and capability has
    a row, or, for a cut scope item, a line in ``## Open decisions``. A row
    names one owner row and the tasks that deliver it, each a task of the
    rewrite, or is ``excluded`` with its reason, and an excluded scope item,
    invariant or capability is in ``## Open decisions``. Once the owner's
    design note or spec exists, its ``## Tests`` has a ``- Covers`` line for
    each of the row's obligations that names a task of the rewrite."""
    lines = prose_lines(architecture.read_text(encoding="utf-8"))
    rows = table_with(lines, "component specs", COVERAGE_COLUMNS)
    if rows is None:
        problems.append(
            f"{architecture}: add the coverage record under '## Component specs', a table "
            "with Obligation, Owner, Acceptance, Tasks and Tests columns"
        )
        return
    order = table_with(lines, "component specs", ("spec",)) or []
    known = {span for _, row in order for span in code_spans(row["spec"])}
    decided = section_text(lines, "open decisions")
    covered: set[str] = set()
    namespace = namespace_of(folder)
    for number, row in rows:
        ids = OBLIGATION_ID.findall(expand_ranges(row["obligation"]))
        for key in sorted(set(ids) & covered):
            problems.append(
                f"{architecture}:{number}: `{key}` has a row already; give each obligation "
                "one row"
            )
        covered.update(ids)
        label = ids[0] if ids else row["obligation"]
        owners = code_spans(row["owner"])
        if row["owner"].strip().strip("`").strip().lower() == "excluded":
            if not row["acceptance"].strip():
                problems.append(f"{architecture}:{number}: give excluded `{label}` its reason")
            for key in ids:
                if re.fullmatch(r"(?:SC|A|C)\d+", key) and not re.search(rf"\b{key}\b", decided):
                    problems.append(
                        f"{architecture}:{number}: `{key}` is excluded, so '## Open decisions' "
                        "names it with the owner's sign-off"
                    )
            continue
        if len(owners) != 1 or owners[0] not in known:
            problems.append(
                f"{architecture}:{number}: the Owner of `{label}` names one row of "
                "'## Component specs', or says `excluded`"
            )
        if not row["acceptance"].strip():
            problems.append(f"{architecture}:{number}: give `{label}` its planned acceptance")
        tasks = code_spans(row["tasks"])
        unknown = [task for task in tasks if task not in slugs]
        if not tasks or unknown:
            problems.append(
                f"{architecture}:{number}: the Tasks of `{label}` name "
                f"{'`' + unknown[0] + '`, which no task of the rewrite has' if unknown else 'no task'}"
            )
        if not code_spans(row["tests"]):
            problems.append(
                f"{architecture}:{number}: name the acceptance tests of `{label}` in Tests, "
                "each a test name or case ID the SDK's test command selects"
            )
        if len(owners) == 1 and owners[0].startswith(f"{namespace}-design-"):
            check_covers(folder, designs, owners[0], ids, slugs, problems)
    for key in scope_items(assignment):
        if key not in covered and not re.search(rf"\b{key}\b", decided):
            problems.append(
                f"{architecture}: scope item `{key}` has no coverage row; cut it only in "
                "'## Open decisions' with the owner's sign-off"
            )
    for key in SCORED:
        if key not in covered:
            problems.append(f"{architecture}: give `{key}` a row in the coverage record")


# The last level each check holds the coverage record to: a checkpoint
# counts the rows its levels own, validation every row.
DUE_BY = {"segment": 4, "aws-slice": 6, "tests": None}
RESULTS = ("pass", "fail", "skipped", "missing")
RESULT_COLUMNS = ("obligation", "tests", "result")


def coverage_rows(architecture: Path) -> list[dict[str, Any]] | None:
    """The coverage record's rows, each with its obligation IDs, its key
    (those IDs, or the cell's text when it names none), the cell a report
    writes for it, its tests, whether it is excluded and the highest level
    of its owner row."""
    lines = prose_lines(architecture.read_text(encoding="utf-8"))
    rows = table_with(lines, "component specs", COVERAGE_COLUMNS)
    if rows is None:
        return None
    order = table_with(lines, "component specs", ("spec",)) or []
    levels = {span: level_range(row.get("level", "")) for _, row in order
              for span in code_spans(row["spec"])}
    found = []
    for number, row in rows:
        ids = list(dict.fromkeys(OBLIGATION_ID.findall(expand_ranges(row["obligation"]))))
        owners = code_spans(row["owner"])
        level = levels.get(owners[0]) if len(owners) == 1 else None
        found.append({
            "number": number,
            "label": ids[0] if ids else row["obligation"].strip(),
            "ids": ids,
            "key": obligation_key(row["obligation"]),
            "cell": ", ".join(f"`{key}`" for key in ids) or row["obligation"].strip(),
            "excluded": row["owner"].strip().strip("`").strip().lower() == "excluded",
            "tests": code_spans(row["tests"]),
            "high": level[1] if level else None,
        })
    return found


def obligation_key(cell: str) -> tuple[str, ...]:
    """An Obligation cell's IDs, in order, or its text when it names none,
    so a report row matches exactly one coverage row."""
    ids = tuple(dict.fromkeys(OBLIGATION_ID.findall(expand_ranges(cell))))
    return ids or (cell.strip(),)


def due_rows(rows: list[dict[str, Any]], limit: int | None) -> list[dict[str, Any]]:
    """The rows a check holds: every row not excluded at validation, and at a
    checkpoint each row whose owner's levels all sit at or below ``limit``."""
    return [row for row in rows if not row["excluded"]
            and (limit is None or (row["high"] is not None and row["high"] <= limit))]


WORST = ("fail", "missing", "skipped")
TEST_RESULT = re.compile(r"`(?P<test>[^`]+)`\s+(?P<result>pass|fail|skipped|missing)\b")


def worst(results: list[str]) -> str:
    """A row's result from its tests' results: ``fail``, then ``missing``,
    then ``skipped``, else ``pass``; ``missing`` with no test."""
    if not results:
        return "missing"
    return next((kind for kind in WORST if kind in results), "pass")


def check_coverage_results(folder: Path, architecture: Path, problems: list[str]) -> None:
    """Each checkpoint report and ``validation/tests.md`` holds ``## Coverage
    tests``, ``run_coherence.py``'s result for each coverage row due there:
    the row's obligations and exactly the tests the record names, each with
    its own result, and a ``Result`` that is the worst of them. A checkpoint
    names each row that didn't pass, by a backticked obligation ID, under
    ``## Revisions``; and a gate never says ``advance`` while a row in
    ``tests.md`` didn't pass."""
    rows = coverage_rows(architecture)
    if rows is None:
        return
    results: dict[str, dict[tuple[str, ...], str]] = {}
    for stem, limit in DUE_BY.items():
        report = folder / "validation" / f"{stem}.md"
        if not report.is_file():
            continue
        lines = prose_lines(report.read_text(encoding="utf-8"))
        table = table_with(lines, "coverage tests", RESULT_COLUMNS)
        if table is None:
            problems.append(
                f"{report}: add '## Coverage tests', as run_coherence.py writes it: each due "
                "coverage row's tests and result"
            )
            continue
        found: dict[tuple[str, ...], tuple[int, str, list[tuple[str, str]]]] = {}
        for number, row in table:
            result = row["result"].strip().strip("`")
            if result not in RESULTS:
                problems.append(f"{report}:{number}: a result is pass, fail, skipped or missing")
            key = obligation_key(row["obligation"])
            if key in found:
                problems.append(f"{report}:{number}: {row['obligation']} has a second row")
            found[key] = (number, result, TEST_RESULT.findall(row["tests"]))
        results[stem] = {}
        revisions = {span for span in code_spans(section_text(lines, "revisions"))}
        for row in due_rows(rows, limit):
            if row["key"] not in found:
                problems.append(f"{report}: '## Coverage tests' has no result for {row['cell']}")
                continue
            number, result, pairs = found[row["key"]]
            if sorted(test for test, _ in pairs) != sorted(row["tests"]):
                named = ", ".join(f"`{test}`" for test in row["tests"]) or "none"
                problems.append(
                    f"{report}:{number}: the tests of {row['cell']} aren't the coverage "
                    f"record's ({named}); rerun run_coherence.py"
                )
                actual = "missing"
            else:
                actual = worst([word for _, word in pairs])
                if result != actual:
                    problems.append(
                        f"{report}:{number}: {row['cell']} reads '{result}', but its tests "
                        f"give '{actual}'"
                    )
            results[stem][row["key"]] = actual
            if actual != "pass" and stem != "tests" and not revisions & set(row["key"]):
                problems.append(
                    f"{report}: {row['cell']}'s tests are {actual}; name it in a revision "
                    "under '## Revisions' with its fix task"
                )
    gate = folder / "validation" / "gate.md"
    if gate.is_file() and any(DISPOSITION.match(line) and line.split()[1] == "advance"
                              for _, _, line in prose_lines(gate.read_text(encoding="utf-8"))):
        unmet = [", ".join(key) for key, result in results.get("tests", {}).items()
                 if result != "pass"]
        if "tests" not in results or unmet:
            problems.append(
                f"{gate}: a coverage test in validation/tests.md didn't pass "
                f"({'; '.join(unmet) or 'no results'}), so the disposition can't be 'advance'"
            )


def check_covers(
    folder: Path, designs: list[Path], owner: str, ids: list[str], slugs: set[str],
    problems: list[str],
) -> None:
    """A landed design note or spec names the task and test of each obligation
    its row owns in a ``- Covers`` line under ``## Tests``."""
    row = owner.split("-design-", 1)[1]
    found = [folder / "design" / f"{row}.md", *(path for path in designs if path.stem == owner)]
    note = next((path for path in found if path.is_file()), None)
    if note is None:
        return
    covers = [(number, line) for number, section, line in
              prose_lines(note.read_text(encoding="utf-8"))
              if section == "tests" and COVERS.match(line)]
    for key in ids:
        if not any(re.search(rf"\b{re.escape(key)}\b", line) for _, line in covers):
            problems.append(
                f"{note}: under '## Tests', add a '- Covers' line for `{key}` naming its task "
                "and test"
            )
    for number, line in covers:
        if not any(span in slugs for span in code_spans(line)):
            problems.append(f"{note}:{number}: name the task of the rewrite that delivers it")


def check_release_criteria(architecture: Path, problems: list[str]) -> None:
    """``## Quality gates`` holds the release criteria the gate applies: a
    table with Criterion, Required, Threshold and If skipped, no cell empty."""
    lines = prose_lines(architecture.read_text(encoding="utf-8"))
    rows = table_with(lines, "quality gates", RELEASE_COLUMNS)
    if not rows:
        problems.append(
            f"{architecture}: add the release criteria under '## Quality gates', a table "
            "with Criterion, Required, Threshold and If skipped columns"
        )
        return
    for number, row in rows:
        empty = [column for column in RELEASE_COLUMNS if not row.get(column, "").strip()]
        if empty:
            problems.append(f"{architecture}:{number}: fill the {', '.join(empty)} cell(s)")


HANDOFF_LINE = re.compile(r"^(?:[-*]\s+)?Not designed here:\s*(?P<text>.*)$")
OPEN_ITEM = re.compile(r"^(?:[-*]|\d+\.)\s+")
OPEN_ITEMS_CITE = re.compile(r"\bOpen items?\s+\d+", re.I)


def handoffs(lines: list[tuple[int, str, str]]) -> list[tuple[int, str]]:
    """The handoffs of one design: each line that starts ``Not designed
    here:``, after any list marker, and each top-level item under ``## Open
    items``, with its wrapped lines joined. A table row, a heading or a
    blank line ends one."""
    found: list[list[Any]] = []
    open_block = False
    for number, section, line in lines:
        stripped = line.strip()
        if not stripped or line.startswith("#") or stripped.startswith("|"):
            open_block = False
            continue
        top = not line[:1].isspace()
        match = HANDOFF_LINE.match(stripped) if top else None
        if match:
            found.append([number, match["text"]])
            open_block = True
        elif top and section == "open items" and OPEN_ITEM.match(line):
            found.append([number, OPEN_ITEM.sub("", stripped, count=1)])
            open_block = True
        elif open_block and not (top and OPEN_ITEM.match(line)):
            found[-1][1] += " " + stripped
        else:
            open_block = False
    return [(number, text) for number, text in found]


def duties(text: str) -> list[str]:
    """One handoff's text cut into the behaviors it hands off: at each ``;``
    and each sentence end outside parentheses."""
    parts: list[str] = []
    current, depth = "", 0
    for at, char in enumerate(text):
        current += char
        if char == "(":
            depth += 1
        elif char == ")" and depth:
            depth -= 1
        elif not depth and (char == ";" or char == "." and re.match(r"\s+[A-Z`]", text[at + 1:])):
            parts.append(current[:-1])
            current = ""
    parts.append(current)
    return [part.strip(" ,.;") for part in parts if re.search(r"[A-Za-z]{3}", part)]


def check_handoffs(
    folder: Path, designs: list[Path], slugs: set[str], problems: list[str]
) -> None:
    """Each behavior a design hands off, in a ``Not designed here:`` line or
    an ``## Open items`` item, names a task of the rewrite, open or landed,
    or cites the ``Open items`` entry that does; and no behavior is handed
    around a loop of designs: the same backticked name handed from A to B
    and on back to A."""
    namespace = namespace_of(folder)
    notes = {path.stem: path for path in sorted((folder / "design").glob("*.md"))}
    for path in designs:
        notes.setdefault(path.stem.split("-design-", 1)[1], path)

    def note_of(slug: str) -> str | None:
        prefix = f"{namespace}-design-"
        if not slug.startswith(prefix):
            return None
        row = slug[len(prefix):]
        while row and row not in notes:
            row = row.rsplit("-", 1)[0] if "-" in row else ""
        return row or None

    # Each backticked name a duty hands off, and the notes it goes between.
    # shortcut: a loop is seen only through a backticked name both handoffs
    # use; a loop of unnamed prose is left to the review, until handoffs
    # carry an ID of their own.
    carried: dict[str, dict[str, set[str]]] = {}
    for row, path in notes.items():
        for number, text in handoffs(prose_lines(path.read_text(encoding="utf-8"))):
            untasked: list[str] = []
            for duty in duties(text):
                spans = [span for span in code_spans(duty) if SLUG.fullmatch(span)]
                named = [span for span in spans if span in slugs]
                unknown = [span for span in spans if span.startswith(f"{namespace}-")
                           and span not in slugs]
                for span in unknown:
                    problems.append(f"{path}:{number}: `{span}` is no task of the rewrite")
                if not named and not unknown and not OPEN_ITEMS_CITE.search(duty):
                    untasked.append(f"\"{duty[:60]}\"")
                names = {span for span in code_spans(duty) if span not in slugs}
                for span in named:
                    if (target := note_of(span)) and target != row:
                        for name in names:
                            carried.setdefault(name, {}).setdefault(row, set()).add(target)
            if untasked:
                problems.append(
                    f"{path}:{number}: name the task that delivers {'; '.join(untasked)}: an "
                    "open task, or the landed task that delivered it; work no task does by "
                    "decision goes on an 'Out of scope:' line"
                )
    looped: dict[tuple[str, ...], list[str]] = {}
    for name, edges in sorted(carried.items()):
        for group in loops(edges):
            looped.setdefault(tuple(group), []).append(f"`{name}`")
    for group, names in sorted(looped.items()):
        chain = ", ".join(f"{notes[member].name}" for member in group)
        problems.append(
            f"{notes[group[0]]}: {', '.join(names)} handed around a loop of designs "
            f"({chain}); give each to one task"
        )


def loops(edges: dict[str, set[str]]) -> list[list[str]]:
    """The groups of two or more notes that reach each other, each sorted."""
    def reach(start: str) -> set[str]:
        seen, todo = set(), [start]
        while todo:
            for target in edges.get(todo.pop(), ()):
                if target not in seen:
                    seen.add(target)
                    todo.append(target)
        return seen

    reached = {node: reach(node) for node in edges}
    groups: list[list[str]] = []
    for node in sorted(edges):
        if node in reached[node] and not any(node in group for group in groups):
            groups.append(sorted(other for other in reached[node]
                                 if node in reached.get(other, set())))
    return groups


KINDS = ("design", "note", "build", "validate")
VERDICTS = ("keep", "adapt", "rewrite")
WRITES = re.compile(r"^Writes spec:\s*`(?:[^`]*/)?(?P<stem>[^`/]+)\.md`")


class ComponentRow:
    def __init__(self, number: int, row: dict[str, str]) -> None:
        self.number = number
        self.spec = (code_spans(row["spec"]) or [row["spec"]])[0]
        self.kind = row.get("kind", "").strip("` ").lower()
        self.reads = row.get("reads", "")
        self.verdict = row.get("verdict", "").strip("` ").lower()
        self.evidence = row.get("evidence", "").strip()
        self.columns = row


def component_rows(path: Path) -> list[ComponentRow] | None:
    """The rows of the architecture's ``## Component specs`` table, or None."""
    lines = prose_lines(path.read_text(encoding="utf-8"))
    rows = table_with(lines, "component specs", ("spec",))
    return None if rows is None else [ComponentRow(n, row) for n, row in rows]


def band(level: int) -> int:
    """The finish band of a level: 0 to 2, 3 and 4, 5 and 6, or 7 and up."""
    return 0 if level <= 2 else (level - 1) // 2


def level_range(cell: str) -> tuple[int, int] | None:
    """A ``Level`` cell, such as ``3`` or ``3-4``, as its lowest and highest level."""
    match = re.fullmatch(r"`?(\d+)(?:\s*[-–]\s*(\d+))?`?", cell.strip())
    if not match:
        return None
    low = int(match[1])
    high = int(match[2]) if match[2] else low
    return (low, high) if low <= high else None


def check_component_specs(path: Path, specs: Path, problems: list[str]) -> None:
    """Each ``## Component specs`` row has a kind, a level, a ``Reads`` cell
    and, unless it is a ``validate`` row, a verdict with evidence, and comes
    after the specs it reads.

    A ``design`` row is written by the architecture task whose ``Writes
    spec:`` names it. That task waits on the stubs of the design rows it
    reads, by following their writing tasks in task order, and never on
    code: it has no ``Depends on spec:`` bullet. A design row's levels sit
    in one finish band. A ``build`` or ``note`` row is the architecture
    task of that ID, or tasks whose IDs start with it, and has no spec
    file; each such leaf waits, through ``Depends on spec:``, directly or
    through a leaf it follows, on the code of each design parent its row
    reads, other than the foundation, which has no public API. A
    ``validate`` row is an epic task.
    """
    rows = component_rows(path)
    if rows is None:
        return
    if rows and not {"kind", "reads", "level"} <= set(rows[0].columns):
        problems.append(
            f"{path}:{rows[0].number - 2}: give '## Component specs' a Kind column "
            f"({', '.join(KINDS)}), a Level column and a Reads column"
        )
        return
    verdicts = bool(rows) and {"verdict", "evidence"} <= set(rows[0].columns)
    if rows and not verdicts:
        problems.append(
            f"{path}:{rows[0].number - 2}: give '## Component specs' a Verdict column "
            f"({', '.join(VERDICTS)}) and an Evidence column"
        )
    lines = prose_lines(path.read_text(encoding="utf-8"))
    roots = parse_tasks(lines)
    phased = any(root.phase for root in roots)
    tasks = leaves(roots)
    for task in tasks:
        declare(task, {})
    before = waits_on(roots)
    by_slug = {task.slug: task for task in tasks}
    groups: dict[str, list[Task]] = {}

    def index(items: list[Task]) -> None:
        for item in items:
            groups[item.slug] = leaves([item]) if item.children else [item]
            index(item.children)

    index(roots)
    writers = {
        m["stem"]: task for task in tasks for _, text in task.bullets if (m := WRITES.match(text))
    }
    position = {row.spec: i for i, row in enumerate(rows)}
    kinds = {row.spec: row.kind for row in rows}
    foundation = path.stem.removesuffix("-architecture") + "-design-foundation"
    for i, row in enumerate(rows):
        where = f"{path}:{row.number}"
        if row.kind not in KINDS:
            problems.append(f"{where}: the kind of `{row.spec}` is one of {', '.join(KINDS)}")
            continue
        if verdicts and row.kind != "validate":
            if row.verdict not in VERDICTS:
                problems.append(
                    f"{where}: the verdict of `{row.spec}` is one of {', '.join(VERDICTS)}"
                )
            elif row.evidence.strip("` ").lower() in ("", "none", "-"):
                problems.append(
                    f"{where}: give in Evidence what the `{row.verdict}` verdict of "
                    f"`{row.spec}` rests on"
                )
        levels = level_range(row.columns.get("level", ""))
        if row.kind != "validate" and levels is None:
            problems.append(
                f"{where}: give `{row.spec}` a Level, the level of its packages or a range "
                "such as `3-4`, from '## Levels'"
            )
        elif row.kind == "design" and levels and band(levels[0]) != band(levels[1]):
            problems.append(
                f"{where}: the levels of design row `{row.spec}` span two finish bands "
                "(0-2, 3-4, 5-6, 7); split it into one row per band"
            )
        if not row.reads.strip() or row.reads.strip().lower() == "none":
            problems.append(
                f"{where}: name in Reads the architecture headings, Smithy-Java modules, "
                f"oracle suites and parent specs the author of `{row.spec}` reads"
            )
        elif row.kind in ("design", "note") and not any(
            "/" in span and span.endswith(".java") for span in code_spans(row.reads)
        ):
            problems.append(
                f"{where}: name in Reads the path of at least one Smithy-Java class that "
                f"informs `{row.spec}`, such as `client/client-core/src/main/java/software/"
                "amazon/smithy/java/client/core/ClientPipeline.java`"
            )
        parents = [s for s in code_spans(row.reads) if s in position and s != row.spec]
        for parent in parents:
            if position[parent] > i:
                problems.append(
                    f"{where}: `{row.spec}` reads `{parent}`, which comes after it; "
                    "order the rows by level, as the specs are written"
                )
        if row.kind != "design" and any(specs.rglob(f"{row.spec}.md")):
            problems.append(f"{where}: a {row.kind} row has no spec file; drop `{row.spec}.md`")
        if row.kind == "validate":
            continue
        designs = [p for p in parents if kinds.get(p) == "design" and p != foundation]
        if phased:
            # A PR-tracked architecture: a design row's note, stubs and code
            # are tasks of its level's phase, and a row builds after the
            # tasks of each design it reads, in task order.
            own = groups.get(row.spec) or [t for t in tasks if t.slug.startswith(row.spec + "-")]
            if not own:
                problems.append(
                    f"{where}: a {row.kind} row is an architecture task; add `{row.spec}` to "
                    "its level's phase in '## Tasks'"
                )
                continue
            for leaf in own:
                for parent in designs:
                    for other in groups.get(parent) or []:
                        if other.slug not in before.get(leaf.slug, ()) and other is not leaf:
                            problems.append(
                                f"{path}:{leaf.number}: `{leaf.slug}` builds on `{parent}`, "
                                f"which `{row.spec}` reads; put it after `{other.slug}`"
                            )
                            break
            continue
        if row.kind == "design":
            writer = writers.get(row.spec)
            if writer is None:
                problems.append(
                    f"{where}: no task in '## Tasks' has '- Writes spec:' naming `{row.spec}.md`"
                )
                continue
            if writer.depends:
                problems.append(
                    f"{path}:{writer.number}: `{writer.slug}` writes a design, which waits on "
                    "the stubs below it, never on code; drop its '- Depends on spec:' bullets "
                    "and order it after the designs it reads"
                )
            for parent in designs:
                other = writers.get(parent)
                if other is not None and other.slug not in before.get(writer.slug, ()):
                    problems.append(
                        f"{path}:{writer.number}: `{writer.slug}` designs on `{parent}`'s "
                        f"stubs, which `{row.spec}` reads; put it in a design group after "
                        f"`{other.slug}`'s"
                    )
            continue
        leaves_of = groups.get(row.spec) or [
            task for task in tasks if task.slug.startswith(row.spec + "-")
        ]
        if not leaves_of:
            problems.append(
                f"{where}: a {row.kind} row is an architecture task; add `{row.spec}` to '## Tasks'"
            )
            continue
        for leaf in leaves_of:
            waits = set(leaf.depends)
            for slug in before.get(leaf.slug, ()):
                waits |= by_slug[slug].depends if slug in by_slug else set()
            for parent in designs:
                if parent not in waits:
                    problems.append(
                        f"{path}:{leaf.number}: `{leaf.slug}` builds on `{parent}`'s code, "
                        f"which `{row.spec}` reads; add '- Depends on spec: `{parent}`'"
                    )


LEVEL_COLUMNS = ("package", "level", "row", "side", "imports")
# The client and server split: the sides each side's packages may import.
SIDE_IMPORTS = {
    "shared": {"shared"},
    "client": {"shared", "client"},
    "server": {"shared", "server"},
    "mock": {"shared", "client", "server", "mock"},
}


def side_of(cell: str) -> str | None:
    """The side a ``Side`` cell names, or None when it names none."""
    side = cell.strip("` ").lower()
    return side if side in SIDE_IMPORTS else None


def check_levels(path: Path, problems: list[str], owners: bool = True) -> None:
    """The architecture's ``## Levels`` table: each package's level is 0
    when it imports no other listed package and one more than the highest
    level it imports otherwise, every import is a listed package, imports
    have no cycle, each package's row is one ``## Component specs`` row,
    each row's ``Level`` cell spans exactly its packages' levels, and each
    package has a side whose imports keep the client and server split.
    With ``owners`` off, as for a saved ``levels.md``, which has no
    ``## Component specs``, the two row checks are skipped.
    """
    lines = prose_lines(path.read_text(encoding="utf-8"))
    found = tables(lines, "levels")
    if not found:
        return
    header, rows = found[0]
    missing = [c for c in LEVEL_COLUMNS if c not in header]
    if missing:
        problems.append(
            f"{path}: give the '## Levels' table the columns "
            f"{', '.join(c.capitalize() for c in LEVEL_COLUMNS)}"
        )
        return
    packages: dict[str, tuple[int, int | None, str, list[str]]] = {}
    sides: dict[str, str | None] = {}
    for number, row in rows:
        name = (code_spans(row["package"]) or [row["package"]])[0].rstrip("/")
        level = row["level"].strip("` ")
        imports = [] if row["imports"].strip("` ").lower() in ("", "none", "-") else [
            span.rstrip("/") for span in code_spans(row["imports"])
        ]
        packages[name] = (number, int(level) if level.isdigit() else None, row["row"], imports)
        sides[name] = side_of(row["side"])
        if VERSION_FOLDER.match(name.split("/")[0]):
            problems.append(
                f"{path}:{number}: `{name}` sits in a version folder; give its path from the "
                "tracker root, where the new SDK is built"
            )
        if sides[name] is None:
            problems.append(
                f"{path}:{number}: give `{name}` a Side: `shared`, `client`, `server` or `mock`"
            )
    computed: dict[str, int | None] = {}

    def depth(name: str, path_: tuple[str, ...]) -> int | None:
        if name in path_:
            return None
        if name not in computed:
            imports = [i for i in packages[name][3] if i in packages]
            levels = [depth(i, (*path_, name)) for i in imports]
            computed[name] = None if None in levels else (1 + max(levels) if levels else 0)
        return computed[name]

    for name, (number, level, _, imports) in packages.items():
        where = f"{path}:{number}"
        for unknown in [i for i in imports if i not in packages]:
            problems.append(f"{where}: `{name}` imports `{unknown}`, which '## Levels' doesn't list")
        side = sides[name]
        for imported in [i for i in imports if i in packages and side and sides[i]]:
            if sides[imported] not in SIDE_IMPORTS[side]:
                problems.append(
                    f"{where}: `{name}` ({side}) imports `{imported}` ({sides[imported]}); "
                    f"a {side} package imports only {' and '.join(sorted(SIDE_IMPORTS[side]))} "
                    "packages, and only a mock package imports both sides"
                )
        expected = depth(name, ())
        if expected is None:
            problems.append(f"{where}: `{name}` is on an import cycle; levels need a one-way graph")
        elif level is None:
            problems.append(f"{where}: give `{name}` a whole-number level")
        elif level != expected:
            problems.append(
                f"{where}: `{name}` is level {level}, but its imports make it level {expected}"
            )
    if not owners:
        return
    rows_by_spec = {row.spec: row for row in component_rows(path) or []}
    spans: dict[str, list[int]] = {}
    for name, (number, level, owner, _) in packages.items():
        spec = (code_spans(owner) or [owner.strip()])[0]
        if spec not in rows_by_spec:
            problems.append(
                f"{path}:{number}: the row of `{name}` is `{spec}`, which '## Component specs' "
                "doesn't list"
            )
        elif level is not None:
            spans.setdefault(spec, []).append(level)
    for spec, levels in spans.items():
        row = rows_by_spec[spec]
        cell = level_range(row.columns.get("level", ""))
        if cell is not None and cell != (min(levels), max(levels)):
            low, high = min(levels), max(levels)
            want = str(low) if low == high else f"{low}-{high}"
            problems.append(
                f"{path}:{row.number}: the Level of `{spec}` is `{want}`, the levels of its "
                "packages in '## Levels'"
            )


# Package boundaries: the standard library's package names, per language, that
# no public package may reuse. Go: the last element of every `go list std`
# path at go1.27 but cmd/, vendor/ and internal ones, without major-version
# elements such as v2. Another language adds its own list here.
STD_PACKAGES = {
    "go": set(
        "adler32 aes ascii85 asn1 ast atomic base32 base64 big binary bits bufio build "
        "buildinfo bytes bzip2 cgi cgo cipher cmp cmplx color comment constant constraint "
        "context cookiejar coverage crc32 crc64 crypto cryptotest csv debug des doc draw "
        "driver dsa dwarf ecdh ecdsa ed25519 elf elliptic embed encoding errors exec expvar "
        "fcgi filepath fips140 flag flate fmt fnv format fs fstest gif gob gosym gzip hash "
        "heap hex hkdf hmac hpke html http httptest httptrace httputil image importer io "
        "iotest ioutil iter jpeg json jsonrpc jsontext list log lzw macho mail maphash maps "
        "math md5 metrics mime mldsa mlkem mlkemtest multipart net netip os palette parse "
        "parser path pbkdf2 pe pem pkix plan9obj plugin png pprof printer quick "
        "quotedprintable race rand rc4 reflect regexp ring rpc rsa runtime scanner sha1 "
        "sha256 sha3 sha512 signal slices slog slogtest smtp sort sql strconv strings structs "
        "subtle suffixarray sync synctest syntax syscall syslog tabwriter tar template "
        "testing textproto time tls token trace types tzdata unicode unique unsafe url user "
        "utf16 utf8 uuid version weak x509 xml zip zlib".split()
    ),
}
LANGUAGE_LINE = re.compile(r"^-\s+Language:\s*(?P<value>.+?)\s*$")
# The invocation case setup writes from the guide's table, and the call
# form each case rules out in a public package's last path element.
INVOCATION_LINE = re.compile(r"^-\s+Invocation model:\s*(?P<case>blocking only|async only|split)\b")
RULED_OUT = {"blocking only": {"async"}, "async only": {"sync", "blocking"}, "split": set()}
# Algorithm words a package path element may not contain, matched inside a
# word so `endpointbdd` counts. shortcut: only words with no false hits in
# package names; `tree` and the like are left to the review, add one here
# when a rewrite's packages show it can be matched safely.
ALGORITHM_WORDS = ("bdd", "bytecode", "vm")
# A list item or a table row of '## One-way doors': the lines that list a door.
BULLET_OR_ROW = re.compile(r"^\s*(?:[-*]|\d+\.|\|)\s")


STD_PACKAGES["python"] = set(getattr(sys, "stdlib_module_names", ()))
# Ruby: the first element of each require path of Ruby 3.4's standard
# library, default gems and bundled gems, and each gem's own name. Ruby
# marks no internal package in a path (YARD's `@api private` is per
# symbol), so its internal packages say `(internal)` in the Package cell.
STD_PACKAGES["ruby"] = set(
    "English abbrev base64 benchmark bigdecimal bundler cgi continuation coverage csv date "
    "debug delegate did_you_mean digest drb erb error_highlight etc expect fcntl fiber fiddle "
    "fileutils find forwardable getoptlong io io-console io-nonblock io-wait ipaddr irb json "
    "logger matrix minitest mkmf monitor mutex_m net net-ftp net-http net-imap net-pop "
    "net-protocol net-smtp nkf objspace observer open-uri open3 openssl optparse ostruct "
    "pathname power_assert pp prettyprint prime prism pstore psych pty racc rake random rbs "
    "rdoc readline reline repl_type_completor resolv resolv-replace rinda ripper rss "
    "ruby2_keywords rubygems securerandom set shellwords singleton socket stringio strscan "
    "syntax_suggest syslog tempfile test-unit time timeout tmpdir tsort typeprof un "
    "unicode_normalize uri weakref win32 win32ole yaml zlib".split()
)


def package_parts(package: str) -> list[str]:
    """A package name's elements, split on ``/``, ``.`` or ``::``."""
    return [part for part in re.split(r"/|::|\.", package) if part]


def is_internal(package: str, cell: str = "", language: str = "") -> bool:
    """Whether a package is internal: its ``Package`` cell says ``(internal)``,
    for a language whose internal form isn't in the path; in Go, an element
    of its path is ``internal``; in Python, an element starts with ``_``."""
    parts = package_parts(package)
    language = language.strip("` ").lower()
    # Go and Python mark an internal package in its path, so a marker
    # there makes nothing internal.
    if language == "go":
        return "internal" in parts
    if language == "python":
        return any(part.startswith("_") for part in parts)
    return "(internal)" in cell.lower()


def check_invocation(assignment: str, problems: list[str]) -> str:
    """The assignment's invocation case, or a problem when setup wrote none,
    since a rewrite never chooses its own."""
    for line in assignment.splitlines():
        if match := INVOCATION_LINE.match(line):
            return match["case"]
    problems.append(
        "assignment.md: no '- Invocation model:' line naming blocking only, async only or "
        "split; the guide's setup writes it from its rules.md 'Invocation model' table, and "
        "refuses a language that table doesn't name"
    )
    return ""


def check_packages(path: Path, language: str, problems: list[str], case: str = "") -> None:
    """The package boundaries of the architecture's ``## Levels`` table that a
    script can see: no public package reuses a standard library package name
    of the assignment's language, no public package's only importer is a
    package of its own row, no public package is always imported with
    another public package of its row and side that it doesn't import and
    that has no more than twice its importers, no
    ``## Decisions`` row argues for a package with a level number, no
    public package's path names a call form
    the invocation ``case`` rules out, no package's path names an
    algorithm word of ``ALGORITHM_WORDS``, and ``## One-way doors`` lists
    every public package.
    """
    lines = prose_lines(path.read_text(encoding="utf-8"))
    found = tables(lines, "levels")
    if not found or not all(c in found[0][0] for c in LEVEL_COLUMNS):
        return
    rows: dict[str, tuple[int, str, list[str]]] = {}
    sides: dict[str, str | None] = {}
    internal: set[str] = set()
    for number, row in found[0][1]:
        name = (code_spans(row["package"]) or [row["package"]])[0].rstrip("/")
        imports = [] if row["imports"].strip("` ").lower() in ("", "none", "-") else code_spans(
            row["imports"]
        )
        owner = (code_spans(row["row"]) or [row["row"].strip()])[0]
        rows[name] = (number, owner, sorted({i.rstrip("/") for i in imports}))
        sides[name] = side_of(row["side"])
        # A Java rewrite's Smithy-Java module is a dependency it uses, not
        # a package it publishes.
        if "(smithy-java)" in row["package"].lower():
            if language.strip("` ").lower() == "java":
                internal.add(name)
                continue
            problems.append(
                f"{path}:{number}: `{name}` is marked (Smithy-Java), which only a Java "
                "rewrite's levels may use"
            )
        if is_internal(name, row["package"], language):
            internal.add(name)
    importers: dict[str, list[str]] = {name: [] for name in rows}
    for name, (_, _, imports) in rows.items():
        for imported in imports:
            importers.setdefault(imported, []).append(name)
    std = STD_PACKAGES.get(language.strip("` ").lower())
    if not std:
        print(
            f"note: no standard library list for {language or 'this language'}; the review "
            "checks public package names against it by hand",
            file=sys.stderr,
        )
        std = set()
    # A door is listed in a list item, its wrapped continuation lines
    # included, or in a table row.
    listed: set[str] = set()
    in_item = False
    for _, name, line in lines:
        if name != "one-way doors" or not line.strip():
            in_item = False
            continue
        if BULLET_OR_ROW.match(line):
            in_item = not line.lstrip().startswith("|")
        elif not (in_item and line[:1].isspace()):
            in_item = False
            continue
        listed.update(span.rstrip("/") for span in code_spans(line))
    for name, (number, owner, _) in rows.items():
        where = f"{path}:{number}"
        # Internal or public, a package names the capability, not the algorithm.
        named = sorted(
            {w for part in package_parts(name) for w in ALGORITHM_WORDS if w in part.lower()}
        )
        if named:
            problems.append(
                f"{where}: package `{name}` names the algorithm ({', '.join(named)}), not the "
                "capability a user sees; name it for the capability, such as `endpoints/rules`"
            )
        if name in internal:
            continue
        parts = package_parts(name) or [name]
        if len(parts) > 1 and re.fullmatch(r"v\d+", parts[-1]):
            parts = parts[:-1]  # A major-version element, such as Go's json/v2.
        last = parts[-1]
        if last in std:
            problems.append(
                f"{where}: public package `{name}` reuses the {language} standard library "
                f"name `{last}`; name it for what it holds"
            )
        # A whole word of any path element, alone or before "client", so
        # `datasync`, `appsync` and `nonblocking` aren't call forms.
        words = {w for part in package_parts(name) for w in re.split(r"[-_]", part.lower())}
        forms = {f for f in RULED_OUT.get(case, set()) if {f, f + "client"} & words}
        if forms:
            problems.append(
                f"{where}: public package `{name}` names the {', '.join(sorted(forms))} call "
                f"form, which the {case} invocation case rules out"
            )
        users = importers.get(name, [])
        if len(users) == 1 and rows[users[0]][1] == owner:
            problems.append(
                f"{where}: public package `{name}` has one importer, `{users[0]}`, in its own "
                f"row `{owner}`; fold it into that package or make it internal"
            )
        if name not in listed:
            problems.append(f"{where}: '## One-way doors' doesn't list public package `{name}`")
        # Always imported together: every importer of `name` also imports
        # a public package of its own row and side, one `name` doesn't
        # import itself (its importers need those for its signatures), and
        # one with no more than twice its importers. The row and the
        # importer count keep a package nearly everything imports, such as
        # the root, from pairing with every package.
        if len(users) >= 2:
            together = [
                other
                for other in sorted(rows)
                if other != name
                and other not in internal
                and rows[other][1] == owner
                and sides.get(other) == sides.get(name)
                and other not in rows[name][2]
                and len([u for u in importers.get(other, []) if u != name]) <= 2 * len(users)
                and all(other in rows[user][2] for user in users if user != other)
            ]
            if together:
                problems.append(
                    f"{where}: public package `{name}` is always imported with "
                    f"{', '.join(f'`{other}`' for other in together)} of its own row "
                    f"`{owner}`: all {len(users)} of its importers import "
                    f"{'it' if len(together) == 1 else 'them'} too; fold it in, or make it "
                    "internal"
                )
    check_level_reasons(lines, path, set(rows), problems)


# A level number given as the reason a package sits where it does: "is level
# 0 so ...", "makes the model level 2", "stays level 2". shortcut: only these
# phrasings, matched in '## Decisions'; the review judges any other wording.
LEVEL_REASON = re.compile(
    r"\b(?:is|at) level \d+,? so\b|\b(?:makes?|keeps?|stays?|lowers?|raises?)\b[^.;|]{0,40}?"
    r"\blevel \d+",
    re.IGNORECASE,
)


def check_level_reasons(
    lines: list[tuple[int, str, str]], path: Path, packages: set[str], problems: list[str]
) -> None:
    """A ``## Decisions`` row that names a ``## Levels`` package and argues
    with a level number: a level number is never a reason to split."""
    for _, rows in tables(lines, "decisions"):
        for number, row in rows:
            text = " | ".join(row.values())
            named = sorted({span.rstrip("/") for span in code_spans(text)} & packages)
            reason = LEVEL_REASON.search(text)
            if named and reason:
                problems.append(
                    f"{path}:{number}: a decision about {', '.join(f'`{n}`' for n in named)} "
                    f"gives a level number as its reason (\"{reason.group(0)}\"); a level "
                    "number is never a reason to split a package, so give the dependency, "
                    "audience, feature or side that needs it, or fold it in"
                )


LEVEL_PHASE = re.compile(r"-level-(?P<low>\d+)(?:-(?P<high>\d+))?$")


def level_table(path: Path) -> dict[str, int | None]:
    """Each package of the first ``## Levels`` table in ``path``, with its level."""
    found = tables(prose_lines(path.read_text(encoding="utf-8")), "levels")
    if not found:
        return {}
    table: dict[str, int | None] = {}
    for _, row in found[0][1]:
        name = (code_spans(row.get("package", "")) or [row.get("package", "")])[0].rstrip("/")
        level = row.get("level", "").strip("` ")
        table[name] = int(level) if level.isdigit() else None
    return table


def side_table(path: Path) -> dict[str, str | None]:
    """Each package of the first ``## Levels`` table in ``path``, with its side."""
    found = tables(prose_lines(path.read_text(encoding="utf-8")), "levels")
    if not found:
        return {}
    return {
        (code_spans(row.get("package", "")) or [row.get("package", "")])[0].rstrip("/"):
        side_of(row.get("side", ""))
        for _, row in found[0][1]
    }


def check_level_phases(architecture: Path, folder: Path, problems: list[str]) -> None:
    """A PR-tracked architecture builds the level table it was given, and
    every package of it in its own level's phase.

    With a saved level table, ``<docs>/levels.md``, the architecture's
    ``## Levels`` table has the same packages at the same levels and sides.
    When the architecture's ``## Tasks`` has ``(**PHASE**)`` items, each
    package sits in a code span of a task, outside its ``- Uses:`` bullet,
    under the ``-level-N`` or ``-level-N-M`` phase that covers its level,
    the code generator's packages included, or in the component design
    spec a writer band writes for its row, or of its own design row's
    ``<row>-code`` task in a later level phase of the same finish band, so
    no package is left out of the phase that must build it.
    """
    table = level_table(architecture)
    found = tables(prose_lines(architecture.read_text(encoding="utf-8")), "levels")
    owners = {
        (code_spans(row.get("package", "")) or [row.get("package", "")])[0].rstrip("/"):
        (code_spans(row.get("row", "")) or [row.get("row", "").strip()])[0]
        for _, row in (found[0][1] if found else [])
    }
    saved = folder / "levels.md"
    if saved.is_file():
        given = level_table(saved)
        for name in sorted(set(given) - set(table)):
            problems.append(f"{architecture}: '## Levels' leaves out `{name}`, which {saved} lists")
        for name in sorted(set(table) - set(given)):
            problems.append(
                f"{architecture}: '## Levels' adds `{name}`, which {saved} doesn't list; "
                "add it to the saved table with a decision, or drop it"
            )
        for name in sorted(set(table) & set(given)):
            if table[name] != given[name]:
                problems.append(
                    f"{architecture}: `{name}` is level {table[name]}, but {saved} puts it "
                    f"at level {given[name]}"
                )
        ours, theirs = side_table(architecture), side_table(saved)
        for name in sorted(set(ours) & set(theirs)):
            if ours[name] != theirs[name]:
                problems.append(
                    f"{architecture}: `{name}` is on the {ours[name] or 'no'} side, but {saved} "
                    f"puts it on the {theirs[name] or 'no'} side"
                )
    roots = parse_tasks(prose_lines(architecture.read_text(encoding="utf-8")))
    phases = [root for root in roots if root.phase]
    if not phases or not table:
        return
    covered: set[int] = set()
    named_in: list[tuple[int, int, set[str]]] = []
    # A row a writer band's spec owns: that spec's tasks build its packages.
    specs_written = {task.slug for task in leaves(roots) if is_writer(task)} | {
        m["stem"] for task in leaves(roots) for _, text in task.bullets if (m := WRITES.match(text))
    }
    # A design phase, ``<row>`` itself, lands the stubs of the packages it adds.
    designed = {phase.slug: {span.rstrip("/") for text in phase.text
                             if not text.lstrip().startswith("Uses:") for span in code_spans(text)}
                for phase in phases if not phase.children and DESIGN_TASK.match(phase.slug)}
    for phase in phases:
        match = LEVEL_PHASE.search(phase.slug)
        if not match:
            continue
        low = int(match["low"])
        high = int(match["high"] or low)
        covered.update(range(low, high + 1))
        # What each task names, leaving out what it only uses.
        named: set[str] = set()
        code: dict[str, set[str]] = {}  # each design code task's spans, by slug
        for task in leaves([phase]):
            spans = {
                span.rstrip("/")
                for text in task.text
                if not text.lstrip().startswith("Uses:")
                for span in code_spans(text)
            }
            named |= spans
            if task.slug.endswith("-code"):
                code[task.slug] = spans
        named_in.append((low, high, named, code))
    for name, level in sorted(table.items()):
        if level is None:
            continue
        if level not in covered:
            problems.append(
                f"{architecture}: no `-level-` phase in '## Tasks' covers level {level}, "
                f"so `{name}` is in no task"
            )
            continue
        # Its own level's phase, or a later phase of its band for a design's
        # code task whose tests need packages built there.
        if any(name in named and low <= level <= high for low, high, named, _ in named_in):
            continue
        owner = owners.get(name, "")
        if name in designed.get(owner, set()) or owner in specs_written:
            continue
        if "-design-" in owner and any(
            name in code.get(f"{owner}-code", set()) and low > level and band(low) == band(level)
            for low, _, _, code in named_in
        ):
            continue
        problems.append(
            f"{architecture}: `{name}` (level {level}) is in no task of its level's phase, "
            "nor a later design code task of its band; name it in the task that builds it"
        )


# A design-note task: ``<ns>-design-<row>``, never its ``-code`` task.
DESIGN_TASK = re.compile(r"^[a-z0-9-]+-design-[a-z0-9-]+$")


def design_users(roots: list[Task]) -> dict[str, list[str]]:
    """Each open design-note task with an ``Adds:`` bullet, and the open
    build tasks that use its stubs: each leaf, other than a design-note
    task, whose ``Uses:`` bullet names a package the design adds."""
    found = [task for task in leaves(roots) if not task.ticked]
    designs = {}
    for task in found:
        if not DESIGN_TASK.match(task.slug) or task.slug.endswith("-code"):
            continue
        adds = {span.rstrip("/") for text in task.text if text.startswith("Adds:")
                for span in code_spans(text)}
        if adds:
            designs[task.slug] = adds
    users: dict[str, list[str]] = {slug: [] for slug in designs}
    for task in found:
        if task.slug in designs or (DESIGN_TASK.match(task.slug) and not task.slug.endswith("-code")):
            continue
        uses = {span.rstrip("/") for text in task.text if text.startswith("Uses:")
                for span in code_spans(text)}
        for slug, adds in designs.items():
            if uses & adds:
                users[slug].append(task.slug)
    return users


def is_writer(task: Task) -> bool:
    """A leaf that writes a component design spec."""
    return not task.children and any(WRITES.match(text) for _, text in task.bullets)


def check_design_fold(
    architecture: Path, namespace: str, problems: list[str], warnings: list[str] | None = None
) -> None:
    """A design that two or more build tasks use writes a component design
    spec, and a design note one build task or none uses sits in a level's
    phase, as the guide's "Design fold" rule says. The count reads ``Uses:``
    bullets, since the task graph's order makes every task of an ordered
    group wait on all the tasks before it.

    A design-note phase of its own that two or more use is the shape before
    writer bands: it still passes, with a warning, so a rewrite in flight
    keeps its spec. A writer, a leaf with a ``Writes spec:`` bullet, may have
    one user or none, since a design with real choices gets a spec too.
    """
    roots = parse_tasks(prose_lines(architecture.read_text(encoding="utf-8")))
    if not any(root.phase for root in roots):
        return
    own = {root.slug for root in roots if root.phase and not root.children}
    writers = {task.slug for task in leaves(roots) if is_writer(task)}
    for slug, users in design_users(roots).items():
        if slug in writers:
            continue
        named = ", ".join(f"`{user}`" for user in users) or "none"
        if len(users) >= 2 and slug not in own:
            problems.append(
                f"{architecture}: {len(users)} build tasks use `{slug}`'s stubs ({named}); write "
                "it as a component design spec from a writer band, a phase of `Writes spec:` "
                "leaves before its level's phase, so they build on fixed stubs"
            )
        elif len(users) >= 2 and warnings is not None:
            warnings.append(
                f"{architecture}: `{slug}` is a design-note phase of its own that {len(users)} build "
                f"tasks use ({named}); a new architecture writes it as a component design spec "
                "from a writer band, so it runs beside the level builds"
            )
        elif len(users) < 2 and slug in own:
            problems.append(
                f"{architecture}: `{slug}` is a phase of its own, but {len(users)} build task uses "
                f"its stubs ({named}); fold it into its level's phase with its code"
            )


def _spans(task: Task, *starts: str) -> set[str]:
    """The code spans of a leaf's bullets that start with one of ``starts``,
    each without a trailing ``/``."""
    return {span.rstrip("/") for _, text in task.bullets if text.startswith(starts)
            for span in code_spans(text)}


def writer_bands(roots: list[Task]) -> list[int]:
    """The indexes, among the top-level phases, of the writer bands: phases
    whose every leaf writes a component design spec."""
    phases = [root for root in roots if root.phase]
    return [i for i, phase in enumerate(phases) if all(is_writer(t) for t in leaves([phase]))]


def design_phases(roots: list[Task]) -> list[int]:
    """The indexes, among the top-level phases, of design-note phases: a
    design-note leaf that is a phase of its own and writes no spec."""
    phases = [root for root in roots if root.phase]
    return [
        i for i, phase in enumerate(phases)
        if not phase.children and DESIGN_TASK.match(phase.slug) and not is_writer(phase)
    ]


def band_edge(first: Task, second: Task) -> bool:
    """Whether a leaf of phase ``second`` uses a package a leaf of phase
    ``first`` adds, by their ``Uses:`` and ``Adds`` bullets."""
    adds = {span for task in leaves([first]) for span in _spans(task, "Adds")}
    return any(_spans(task, "Uses:") & adds for task in leaves([second]))


def check_writer_bands(
    architecture: Path, problems: list[str], warnings: list[str] | None = None
) -> None:
    """The architecture's writer bands follow its ``Uses:`` graph, one level
    ahead of the builds, as the guide's "Design fold" rule says.

    Each open writer sits in the first phase it can: right after the last
    phase that adds a package its ``Uses:`` bullet names, and after the level
    phase two before the first level phase it serves, never before it, so a
    design runs at most one level ahead of its builds. A writer serves a
    level phase whose tasks wait on its spec through ``Depends on spec:`` or
    use its stubs, the level phase a writer that uses its stubs serves, and
    the level phase of its design row's own ``Level`` in the
    ``## Component specs`` table. Two writer bands in a row share an edge: a
    writer of the second uses what the first adds. Two design-note phases in
    a row with no edge are the shape before writer bands, so they print a
    warning and pass.
    """
    roots = parse_tasks(prose_lines(architecture.read_text(encoding="utf-8")))
    phases = [root for root in roots if root.phase]
    if not phases:
        return
    levels = [i for i, phase in enumerate(phases) if LEVEL_PHASE.search(phase.slug)]
    adds_at: dict[str, int] = {}
    for i, phase in enumerate(phases):
        for task in leaves([phase]):
            for span in _spans(task, "Adds"):
                adds_at.setdefault(span, i)
    bands = writer_bands(roots)
    writers = [task for i in bands for task in leaves([phases[i]])]
    stem_of = {
        task.slug: next(m["stem"] for _, text in task.bullets if (m := WRITES.match(text)))
        for task in writers
    }
    # The first level phase each writer serves: one whose tasks wait on its
    # spec or use its stubs, or the one a writer that uses its stubs serves.
    waited: dict[str, int] = {}
    for i in levels:
        for task in leaves([phases[i]]):
            used = _spans(task, "Uses:")
            for writer in writers:
                depends = any(
                    (m := DEPENDS.match(text)) and m["spec"] == stem_of[writer.slug]
                    for _, text in task.bullets
                )
                if depends or used & _spans(writer, "Adds"):
                    waited.setdefault(stem_of[writer.slug], i)
    # A design row also serves the level phase of its own ``Level``, so a
    # level 2 design, such as the code generator's core, is written by level 2
    # even when its first user builds later.
    own_level: dict[str, int] = {}
    for row in component_rows(architecture) or []:
        span = level_range(row.columns.get("level", ""))
        if span is not None:
            own_level[row.spec] = span[0]
    for writer in writers:
        stem = stem_of[writer.slug]
        for i in levels:
            match = LEVEL_PHASE.search(phases[i].slug)
            low, high = int(match["low"]), int(match["high"] or match["low"])
            if stem in own_level and low <= own_level[stem] <= high:
                waited[stem] = min(waited.get(stem, i), i)
                break
    for writer in reversed(writers):
        for other in writers:
            if other is writer or not _spans(other, "Uses:") & _spans(writer, "Adds"):
                continue
            if (served := waited.get(stem_of[other.slug])) is not None:
                mine = stem_of[writer.slug]
                waited[mine] = min(waited.get(mine, served), served)
    merged: set[int] = set()
    for before, after in zip(bands, bands[1:]):
        if after != before + 1 or band_edge(phases[before], phases[after]):
            continue
        if all(task.ticked for task in leaves([phases[after]])):
            continue
        merged.add(after)
        problems.append(
            f"{architecture}:{phases[after].number}: writer bands `{phases[before].slug}` and "
            f"`{phases[after].slug}` sit in a row, but no writer of the second uses what the "
            "first adds; make them one band, so their specs are written side by side"
        )
    for i in bands:
        for task in leaves([phases[i]]):
            if task.ticked:
                continue
            stem = stem_of[task.slug]
            used = sorted(adds_at[span] for span in _spans(task, "Uses:") if span in adds_at)
            last = used[-1] if used else -1
            floor = -1
            if stem in waited:
                position = levels.index(waited[stem])
                if position >= 2:
                    floor = levels[position - 2]
                    if i < floor:
                        problems.append(
                            f"{architecture}:{task.number}: `{task.slug}` writes `{stem}`, which "
                            f"`{phases[waited[stem]].slug}` first needs, but sits before "
                            f"`{phases[floor].slug}`; move its band after that level phase, so the "
                            "design runs at most one level ahead of its builds"
                        )
                        continue
            # A band never moves before landed work: in a rewrite in flight it
            # goes after the last phase with a landed task, even one partly landed.
            landed = max((n for n, phase in enumerate(phases)
                          if any(leaf.ticked for leaf in leaves([phase]))), default=-1)
            base = max(last, floor, landed)
            earliest = base + 1
            if i > earliest and i not in merged:
                after = phases[base].slug if base >= 0 else None
                where = f"the band right after `{after}`" if after else "the first band"
                problems.append(
                    f"{architecture}:{task.number}: `{task.slug}` waits behind "
                    f"`{phases[earliest].slug}`, but uses nothing it lands; write it in {where}, "
                    "as the `Uses:` layering puts it"
                )
    if warnings is None:
        return
    notes = design_phases(roots)
    for before, after in zip(notes, notes[1:]):
        if after != before + 1 or band_edge(phases[before], phases[after]):
            continue
        if phases[after].ticked:
            continue
        warnings.append(
            f"{architecture}:{phases[after].number}: design phases `{phases[before].slug}` and "
            f"`{phases[after].slug}` run one after the other, but the second uses nothing the "
            "first adds; a new architecture writes them as one writer band of component "
            "design specs, side by side"
        )


ASSESSMENT_LINE = re.compile(r"^-\s+Current assessment:\s+(?P<value>.+?)\s*$")
ASSESSMENT_PERIOD = re.compile(r"docs/assessments/(?P<period>[^/`\s]+)/records/")
CLAUSE_ID = re.compile(r"\b[AC]\d{1,2}\.\d+[a-z]?\b")
CLAUSES = re.compile(r"^-\s+Clauses:\s*(?P<text>.*)$")
VERDICT_SECTION = re.compile(r"^###\s+R\d+\b")
NO_ASSESSMENT = re.compile(r"\bno current assessment\b", re.I)


def assessment_period(assignment: str) -> str | None:
    """The period of the assignment's current assessment, ``""`` when it
    is ``none``, or None when the assignment names neither."""
    for line in assignment.splitlines():
        if match := ASSESSMENT_LINE.match(line):
            value = match["value"]
            if value.strip("` ").lower() == "none":
                return ""
            if period := ASSESSMENT_PERIOD.search(value):
                return period["period"]
    return None


def check_verdicts(folder: Path, problems: list[str]) -> None:
    """``reuse/verdicts.md`` carries the current assessment's clause
    outcomes: a ``- Clauses:`` bullet per ``### R<n>`` section, and the
    clauses it rechecked, as the guide's "Fit from the assessment" says."""
    path = folder / "reuse" / "verdicts.md"
    if not path.is_file():
        return
    period = assessment_period((folder / "assignment.md").read_text(encoding="utf-8"))
    if period is None:
        return
    text = path.read_text(encoding="utf-8")
    sections: list[tuple[int, str, list[str]]] = []
    rechecked = False
    for number, section, line in prose_lines(text):
        if section == "rechecked clauses" and line.startswith("## "):
            rechecked = True
        if line.startswith("## "):
            sections.append((0, "", []))
        elif VERDICT_SECTION.match(line):
            sections.append((number, line[4:].strip(), []))
        elif sections and (match := CLAUSES.match(line)):
            sections[-1][2].append(match["text"])
    for number, title, bullets in sections:
        if not number:
            continue
        where = f"{path}:{number}"
        if not bullets:
            problems.append(f"{where}: give `{title}` a '- Clauses:' bullet")
            continue
        bullet = bullets[0]
        if bullet.lower().startswith("none"):
            if not re.sub(r"^none\W*", "", bullet, flags=re.I).strip():
                problems.append(f"{where}: say why `{title}` has no clauses")
        elif not period:
            problems.append(
                f"{where}: with no current assessment, `{title}`'s clauses bullet reads `none` and why"
            )
        elif period not in bullet or not CLAUSE_ID.search(bullet):
            problems.append(
                f"{where}: name the assessment period `{period}` and the clause IDs "
                f"`{title}` serves, or `none` and why"
            )
    if period and not rechecked:
        problems.append(f"{path}: add a '## Rechecked clauses' section")
    if not period and not NO_ASSESSMENT.search(text):
        problems.append(f"{path}: say there is no current assessment")


# The SDK's source files: code, test and model files by suffix, outside the
# process records, the legacy SDK, test data and tool folders.
SOURCE_SUFFIXES = frozenset(
    ".go .py .pyi .rs .java .kt .kts .scala .ts .tsx .js .mjs .cjs .rb .php .cs .swift "
    ".lua .tl .c .h .cc .cpp .hpp .ex .exs .erl .abap .ps1 .psm1 .smithy".split()
)
SKIP_FOLDERS = frozenset({"testdata", "vendor", "node_modules", "__pycache__"})


def sdk_sources(root: Path, skip: list[Path]) -> list[Path]:
    """Each SDK source file under ``root``, skipping ``skip``, the root's
    ``legacy/`` and ``wip/`` copies, dot folders and test data."""
    skipped = {path.resolve() for path in [*skip, root / "legacy", root / "wip"]}
    found = []
    for folder, names, files in os.walk(root):
        names[:] = sorted(
            name for name in names
            if not name.startswith(".") and name not in SKIP_FOLDERS
            and (Path(folder) / name).resolve() not in skipped
        )
        found.extend(Path(folder) / name for name in sorted(files) if Path(name).suffix in SOURCE_SUFFIXES)
    return found


def check_unimplemented(root: Path, folder: Path, namespace: str, problems: list[str]) -> None:
    """Once ``validation/tests.md`` exists, no stub body of the rewrite remains."""
    hits = []
    for path in sdk_sources(root, [root / "specs", folder]):
        try:
            if UNIMPLEMENTED.search(path.read_text(encoding="utf-8", errors="replace")):
                hits.append(path)
        except OSError:
            continue
    for path in hits[:20]:
        problems.append(f"{path}: still has an 'unimplemented' stub body")


# Rewrite-process words that never belong in SDK code, comments, test names,
# messages or generated output, each with what it names. The rewrite's own
# specs add their names, task IDs and requirement and decision IDs.
PROCESS_WORDS = [
    (re.compile(r"\bAR\d+(?:\.\d+)?\b"), "an architecture requirement ID"),
    (re.compile(r"\b[AC]\d+\.\d+[a-z]?\b"), "an assessment clause ID"),
    (re.compile(r"\bCG\d+\b"), "a guide rule ID"),
    (re.compile(r"§D\d+\b"), "a design section"),
    (re.compile(r"\b\d{4}-\d{2}-r\d+\b"), "an assessment period"),
    (re.compile(r"(?i)\bavoozl\b"), "Avoozl"),
    (re.compile(r"(?i)\b(?:segment|aws slice) checkpoint\b"), "a checkpoint"),
    (re.compile(r"(?i)\brewrite (?:guide|process|package|spec|task|phase|level|take)s?\b"),
     "the rewrite"),
    (re.compile(r"(?i)\b(?:phase|spec) PRs?\b"), "a phase or spec PR"),
    (re.compile(r"(?i)\bdesign notes?\b"), "a design note"),
    (re.compile(r"(?i)\btake \d+\b(?!\s+(?:bytes?|bits?|args?|arguments?|items?|elements?|"
                r"seconds?|ms|retries|attempts|tries|chars?|characters?|runes?|values?|steps?)\b)"),
     "a take"),
]
LEVEL_WORD = re.compile(r"(?i)\blevels? \d+\b")
# The word before "level <n>" that makes it an ordinary level, such as a log level.
ORDINARY_LEVELS = frozenset(
    "log logging compression tls ssl security debug verbosity nesting indent indentation heading "
    "zoom gzip zlib zstd deflate brotli quality isolation trace tracing privilege access protection "
    "warning severity priority sampling optimization raid api".split()
)
REQUIREMENT_PREFIX = re.compile(r"^###\s+Requirement\s+(?P<prefix>[A-Z]+)\d+\b")
DECISION_ID = re.compile(r"^\|\s*`?(?P<id>[A-Z]{2,3}\d+)`?\s*\|")


class ProcessIDs:
    """The rewrite's own record names, found in a line of source.

    A name made only of word characters and hyphens matches a whole run
    of them, so it is looked up in a set rather than tried as one branch
    of an alternation at every position: with thousands of task slugs and
    decision IDs, the alternation made the check take minutes."""

    WORD_RUN = re.compile(r"[\w-]+")

    def __init__(self, plain: set[str], other: re.Pattern[str]) -> None:
        self.plain = plain
        self.other = other

    def finditer(self, line: str) -> list[str]:
        """Each name in ``line``, in the order they appear."""
        found = [(m.start(), m.end(), m[0]) for m in self.WORD_RUN.finditer(line)
                 if m[0] in self.plain]
        found += [(m.start(), m.end(), m[0]) for m in self.other.finditer(line)]
        found.sort(key=lambda hit: (hit[0], -hit[1]))
        names, end = [], -1
        for start, stop, text in found:
            if start >= end:
                names.append(text)
                end = stop
        return names


def process_ids(specs: Path, folder: Path, namespace: str) -> ProcessIDs | None:
    """One matcher for the rewrite's own records: a path into its docs
    folder, each spec's name, each task ID, each requirement criterion and
    each decision ID."""
    names, prefixes = set(), set()
    paths = [*specs.rglob(f"{namespace}.md"), *specs.rglob(f"{namespace}-*.md"),
             *(folder / "design").glob("*.md")]
    for path in paths:
        if path.stem.startswith(f"{namespace}-"):
            names.add(path.stem)
        section = ""
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("## "):
                section = line[3:].strip().lower()
            if match := TASK_SLUG.match(line):
                names.add(match["slug"])
            elif match := REQUIREMENT_PREFIX.match(line):
                prefixes.add(match["prefix"])
            elif "decision" in section and (match := DECISION_ID.match(line)):
                names.add(match["id"])
    plain = {name for name in names if ProcessIDs.WORD_RUN.fullmatch(name)}
    parts = [rf"(?<![\w-]){re.escape(name)}(?![\w-])"
             for name in sorted(names - plain, key=len, reverse=True)]
    # The docs folder, such as rewrite/, only as the start of a path into it.
    parts.append(rf"(?<![\w./-]){re.escape(folder.name)}/(?=[\w.-])")
    if prefixes:
        parts.append(rf"\b(?:{'|'.join(sorted(prefixes))})\d+\.\d+\b")
    return ProcessIDs(plain, re.compile("|".join(parts)))


def process_words(text: str, ids: ProcessIDs | None) -> list[tuple[int, str, str]]:
    """Each rewrite-process word in ``text``: its line, the word and what it names."""
    found = []
    for number, line in enumerate(text.splitlines(), start=1):
        for match in LEVEL_WORD.finditer(line):
            before = re.findall(r"[A-Za-z]+", line[: match.start()])
            if not before or before[-1].lower() not in ORDINARY_LEVELS:
                found.append((number, match[0], "a level"))
        for pattern, kind in PROCESS_WORDS:
            found.extend((number, match[0], kind) for match in pattern.finditer(line))
        if ids is not None:
            found.extend((number, name, "the rewrite's own specs") for name in ids.finditer(line))
    return found


def check_process_words(
    source: Path, specs: Path, folder: Path, namespace: str, problems: list[str],
    skip: list[Path] | None = None,
) -> int:
    """No SDK source file names how the rewrite landed it: a level, a task or
    spec of the rewrite, a requirement, clause or guide rule ID, a take, a
    checkpoint or Avoozl. Return the number of hits; list the first 50."""
    ids = process_ids(specs, folder, namespace)
    hits = []
    for path in sdk_sources(source, [specs, folder, *(skip or [])]):
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        hits.extend((path, number, word, kind) for number, word, kind in process_words(text, ids))
    for path, number, word, kind in hits[:50]:
        problems.append(
            f"{path}:{number}: '{word}' names {kind}; say what the code does and why, "
            "and keep how the rewrite landed it in the specs and PRs"
        )
    if len(hits) > 50:
        problems.append(f"{source}: {len(hits) - 50} more rewrite-process words in SDK source")
    return len(hits)


def check_machine(
    folder: Path, specs: Path, problems: list[str], warnings: list[str] | None = None
) -> None:
    """The checks a review used to do by hand: surface, records, citations,
    stubs and the task lint. ``warnings`` gathers what passes but a new
    rewrite would write otherwise."""
    namespace = namespace_of(folder)
    root = specs.resolve().parent
    architectures = sorted(specs.rglob(f"{namespace}-architecture.md"))
    architecture = architectures[0] if len(architectures) == 1 else None
    designs = sorted(specs.rglob(f"{namespace}-design-*.md"))
    reports: list[dict[str, Any]] = []
    for path in sorted((folder / "breaking-changes").rglob("report.json")):
        check_record(path, folder, specs, problems)
        try:
            breaks = json.loads(path.read_text(encoding="utf-8"))["breaks"]
            reports.extend(entry for entry in breaks if isinstance(entry, dict))
        except (OSError, ValueError, KeyError, TypeError):
            continue
    assignment = (folder / "assignment.md").read_text(encoding="utf-8")
    legacy = any(LEGACY_LINE.match(line) for line in assignment.splitlines())
    check_wip(assignment, legacy, problems)
    case = check_invocation(assignment, problems)
    if legacy and architecture is not None:
        check_surface(folder, architecture, reports, problems)
    check_citations(architecture, designs, problems)
    changes = {}
    if (folder / "levels.md").is_file():
        check_levels(folder / "levels.md", problems, owners=False)
    if architecture is not None:
        changes[architecture] = check_tasks(architecture, "architecture", problems)
        check_owners(architecture, problems)
        check_component_specs(architecture, specs, problems)
        check_levels(architecture, problems)
        language = next(
            (m["value"] for line in assignment.splitlines() if (m := LANGUAGE_LINE.match(line))),
            "",
        )
        check_packages(architecture, language, problems, case)
        check_level_phases(architecture, folder, problems)
        check_design_fold(architecture, namespace, problems, warnings)
        check_writer_bands(architecture, problems, warnings)
    for path in designs:
        check_files(path, root, problems)
        check_contracts(path, problems)
        changes[path] = check_tasks(path, "design", problems)
    check_module_list(specs, namespace, root, changes, problems)
    check_order([*([architecture] if architecture else []), *designs], root, problems)
    if architecture is not None:
        check_graph(architecture, designs, specs, namespace, changes, problems)
    slugs = task_slugs(specs, namespace)
    if architecture is not None:
        check_coverage_record(architecture, assignment, folder, designs, slugs, problems)
        check_release_criteria(architecture, problems)
        check_coverage_results(folder, architecture, problems)
    check_handoffs(folder, designs, slugs, problems)
    if (folder / "validation" / "tests.md").is_file():
        check_unimplemented(root, folder, namespace, problems)
    check_process_words(root, specs, folder, namespace, problems)
    check_case_pin(assignment, root, problems)


CASE_PIN = re.compile(r"(?m)^- Shared case suites: commit `([0-9a-f]{40})`")


def check_case_pin(assignment: str, root: Path, problems: list[str]) -> None:
    """The shared case suites' commit in ``runner.json``'s checkouts is the
    one the assignment pins, so a spec PR that moves it moves both."""
    pinned = CASE_PIN.search(assignment)
    try:
        needs = json.loads((root / ".github/rewrite/runner.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return
    if not pinned or not isinstance(needs, dict):
        return
    for item in needs.get("checkouts") or []:
        if isinstance(item, dict) and item.get("env") == "REWRITE_CASES" and item.get("commit") != pinned[1]:
            problems.append(
                f".github/rewrite/runner.json: REWRITE_CASES is at {item.get('commit')}, but the "
                f"assignment pins {pinned[1]}; move both in the same PR"
            )


# The reports with a split adversarial review wave, by stem, and the
# folder of each wave's record. The last wave, in validation, has one round.
WAVES = {"segment": "segment-review", "aws-slice": "aws-slice-review", "review": "review"}
ONE_ROUND = ("review",)


def open_task_slugs(specs: Path, namespace: str) -> set[str]:
    """The unticked leaf tasks of the rewrite's epic, architecture and designs."""
    found: set[str] = set()
    for path in sorted(specs.rglob("*.md")):
        if owns(namespace, path.stem):
            roots = parse_tasks(prose_lines(path.read_text(encoding="utf-8")))
            found.update(task.slug for task in leaves(roots) if not task.ticked)
    return found


def leftover_task_slugs(specs: Path, namespace: str, stem: str) -> set[str]:
    """The tasks the ``stem`` checkpoint's review wave may give a leftover
    finding: each open leaf task of the rewrite, and each leaf of that
    checkpoint's own fix spec, ``<namespace>-<stem>-fixes.md``, ticked or
    not. That spec holds only tasks the checkpoint's findings made, so a
    ticked one has landed since the wave closed, and the record stays true
    after it lands. A task of any other spec that was done when the wave
    closed still fails."""
    found = open_task_slugs(specs, namespace)
    for path in sorted(specs.rglob(f"{namespace}-{stem}-fixes.md")):
        roots = parse_tasks(prose_lines(path.read_text(encoding="utf-8")))
        found.update(task.slug for task in leaves(roots))
    return found


def check_review_waves(folder: Path, specs: Path | None, problems: list[str]) -> None:
    """Each checkpoint report's review wave record, ``validation/<stem>-review/``,
    passes ``review_split.check``: sections of the split, at most three rounds
    a scope by fresh reviewers, fixes between rounds, and after a cap every
    blocking finding fixed and checked and every other one an open task.
    ``validation/review.md``'s record, ``validation/review/``, holds one
    round a scope by fresh reviewers and no fixes."""
    stems = [stem for stem in WAVES if (folder / "validation" / f"{stem}.md").is_file()]
    if not stems:
        return
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import review_split

    for stem in stems:
        tasks = None if specs is None else leftover_task_slugs(specs, namespace_of(folder), stem)
        directory = folder / "validation" / WAVES[stem]
        if not directory.is_dir():
            problems.append(f"{directory}: record the checkpoint's split review wave here")
            continue
        if stem in ONE_ROUND:
            found, _ = review_split.check(directory, fixes=False)
        else:
            found, _ = review_split.check(directory, open_tasks=tasks)
        problems.extend(f"{directory}/{problem}" for problem in found)


def validate_done(specs: Path, namespace: str) -> bool:
    """Whether the epic ticks ``<ns>-validate-process`` or ``<ns>-release``."""
    done = {f"{namespace}-validate-process", f"{namespace}-release"}
    for path in sorted(specs.rglob(f"{namespace}.md")):
        roots = parse_tasks(prose_lines(path.read_text(encoding="utf-8")))
        if any(task.ticked and task.slug in done for task in leaves(roots)):
            return True
    return False


def check_process(folder: Path, specs: Path | None, problems: list[str]) -> None:
    """``validation/process.md``, once the epic ticks validate's process
    task or the release: each section holds its table with no empty cell,
    or ``None.`` and why where a take may have none; each time is UTC from
    GitHub or says ``estimated``; each proposed fix targets the guide or
    Avoozl and cites its evidence."""
    path = folder / "validation" / "process.md"
    if not path.is_file():
        if specs is not None and validate_done(specs, namespace_of(folder)):
            problems.append(
                f"{path}: write the process report; validate's process task "
                "or the release is ticked"
            )
        return
    lines = prose_lines(path.read_text(encoding="utf-8"))
    for section, columns in PROCESS_TABLES.items():
        rows = table_with(lines, section, columns)
        if rows is None or not rows:
            # ``None.`` and its reason, on one line or the next, bullet or not.
            text = " ".join(
                re.sub(r"^[-*]\s+", "", line.strip())
                for _, name, line in lines
                if name == section and line.strip() and not line.startswith("## ")
            )
            said_none = re.match(r"^None\.\s+\S", text) is not None
            if section in PROCESS_NONE and said_none:
                continue
            columns_text = " | ".join(columns)
            hint = ", or 'None.' and why" if section in PROCESS_NONE else ""
            problems.append(
                f"{path}: give '## {section.capitalize()}' a table with the columns "
                f"{columns_text} and at least one row{hint}"
            )
            continue
        for number, row in rows:
            empty = [column for column in columns if not row.get(column, "").strip()]
            if empty:
                problems.append(f"{path}:{number}: fill the {', '.join(empty)} cell(s)")
            if section == "timeline":
                for column in ("started", "landed"):
                    value = row.get(column, "").strip()
                    if value and not PROCESS_TIME.search(value):
                        problems.append(
                            f"{path}:{number}: give '{column}' a UTC time from GitHub, "
                            "or mark it 'estimated'"
                        )
            if section == "proposed fixes" and row.get("target", "").strip():
                if not re.search(r"\bguide\b|\bavoozl\b", row["target"], re.I):
                    problems.append(
                        f"{path}:{number}: name the guide or Avoozl as the fix's target"
                    )


SCORE = re.compile(r"^Score: \d+ of \d+ decided clauses conform \(.*\); \d+ Unknown left out$")


def check_gate_assessment(folder: Path, problems: list[str]) -> None:
    """The scored assessment, once validation has a gate or an
    architecture report: ``validation/architecture.md`` links the final
    bar's ``validation/assessment/validate-architecture.md``, and the gate
    quotes that file's ``Score:`` line in ``## Criteria`` and never says
    ``advance`` while it reads ``Result: fail``. A gate with no bar result
    yet can only be ``blocked``: the run hasn't finished."""
    validation = folder / "validation"
    final = validation / "assessment" / "validate-architecture.md"
    architecture = validation / "architecture.md"
    if architecture.is_file() and not any(
            name == "results" and "assessment/validate-architecture.md" in line
            for _, name, line in prose_lines(architecture.read_text(encoding="utf-8"))):
        problems.append(
            f"{architecture}: link the final assessment bar, "
            "validation/assessment/validate-architecture.md, under '## Results'"
        )
    gate = validation / "gate.md"
    if not gate.is_file():
        return
    lines = prose_lines(gate.read_text(encoding="utf-8"))
    dispositions = [m[1] for _, _, line in lines if (m := DISPOSITION.match(line))]
    disposition = dispositions[0] if len(dispositions) == 1 else None
    if not final.is_file():
        if disposition and disposition != "blocked":
            problems.append(
                f"{gate}: the final assessment bar has no result in {final}, so the "
                "disposition is 'blocked' until the owner's run finishes and 'bar' writes it"
            )
        return
    report = final.read_text(encoding="utf-8").splitlines()
    score = next((line for line in report if SCORE.match(line)), None)
    if score is None:
        problems.append(f"{final}: rerun 'assessment_bar.py bar'; it writes a 'Score:' line")
    elif not any(name == "criteria" and score in line for _, name, line in lines):
        problems.append(f"{gate}: quote the assessment bar's '{score}' under '## Criteria'")
    if disposition == "advance" and "Result: fail" in report:
        problems.append(
            f"{gate}: the final assessment bar fails ({final}), so the disposition "
            "can't be 'advance'"
        )


def owns(namespace: str, stem: str) -> bool:
    """Whether a spec named ``stem`` belongs to the rewrite ``namespace``: its
    epic, its architecture, a design spec or a fix spec, ``<ns>-<name>-fixes``,
    which holds revision tasks when the spec that owns them has no room."""
    return (
        stem == namespace
        or stem == f"{namespace}-architecture"
        or stem.startswith(f"{namespace}-design-")
        or (stem.startswith(f"{namespace}-") and stem.endswith("-fixes"))
    )


def main(argv: list[str]) -> int:
    specs = None
    if len(argv) == 3 and argv[1] == "--specs":
        specs = Path(argv[2])
    elif len(argv) != 1:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    root = Path(argv[0])
    problems: list[str] = []
    warnings: list[str] = []
    check_layout(root, problems)
    folders = [root] if (root / "assignment.md").is_file() else []
    if root.is_dir() and not folders:
        problems.append(f"{root}: add the rewrite's assignment.md")
    for folder in folders:
        if not namespace_of(folder):
            problems.append(f"{folder / 'assignment.md'}: add the '- Namespace: `<ns>`' line "
                            "that names the rewrite's specs and task IDs")
        major = MAJOR_LINE.search((folder / "assignment.md").read_text(encoding="utf-8"))
        if not major or not (MAJOR_VALUE.match(major["value"]) or PLACEHOLDER.search(major["value"])):
            problems.append(f"{folder / 'assignment.md'}: give the '- Major version:' line the new "
                            "SDK's major version, such as `v3`")
    if specs is not None:
        namespaces = [namespace_of(folder) for folder in folders]
        for path in sorted(specs.rglob("sdk-rewrite/*.md")):
            if not any(namespace and owns(namespace, path.stem) for namespace in namespaces):
                problems.append(
                    f"{path}: {root}/assignment.md doesn't name this spec's namespace"
                )
    if not root.is_dir() and not problems:
        # A setup PR lands this check before the first epic adds a rewrite.
        print(f"No rewrite folder {root} yet; nothing to check.")
        return 0
    for folder in folders:
        for path in sorted(folder.rglob("*.md")):
            check(path, kind(folder, path), problems)
        listed = None if specs is None else check_specs(specs, folder, problems)
        check_breaking_reports(folder, listed, problems)
        check_migration(folder, specs, problems)
        check_verdicts(folder, problems)
        check_review_waves(folder, specs, problems)
        check_process(folder, specs, problems)
        check_gate_assessment(folder, problems)
        for note in sorted((folder / "design").glob("*.md")):
            check_property_tests(note, problems, note.stem)
        if specs is not None:
            check_machine(folder, specs, problems, warnings)
    for warning in warnings:
        print(f"warning: {warning}")
    for problem in problems:
        print(problem)
    if problems:
        print(f"{len(problems)} problem(s) in rewrite documents.", file=sys.stderr)
        return 1
    print(f"Rewrite documents pass in {len(folders)} folder(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
