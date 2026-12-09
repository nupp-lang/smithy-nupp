#!/usr/bin/env python3
"""Check SDK rewrite documents before the review or a person reads them.

Usage: check_rewrite_docs.py DOCS_ROOT [--specs SPECS_DIR]

DOCS_ROOT holds one folder per rewrite, each with an ``assignment.md`` and the
rewrite's reports. With --specs the check also reads each rewrite's
architecture spec, ``<ns>-architecture.md``, and component design specs,
``<ns>-design-<area>.md``, anywhere under SPECS_DIR, and fails any spec in
an ``sdk-rewrite`` folder whose rewrite has no ``assignment.md``.

A tracker with no rewrite folder and no rewrite spec passes, so the setup
PR that adds this check is green before the first epic. A folder under
DOCS_ROOT without an ``assignment.md`` fails.

The check covers what a machine can decide: required sections, leftover
placeholders, invented names for established Smithy concepts, breaking-change
entries without an ID or recommendation, a breaking-changes section that
names no ``report.md``, a gate without one disposition, a breaking-change
``report.md`` that isn't the summary of the ``report.json`` beside it, and
a break that needs a decision but no spec lists. With --specs it also checks
the legacy surface inventory against the architecture's compatibility table
and ``report.json``, that each report records its spec as it is now, that
each ``AR<n>.<m>`` and task ``§D<n>`` citation names something, each
design's ``## Files`` table and the stubs and models it lands, and, once
the integration report exists, that no stub body is left. Whether the
content is right is for the review.

``summarize_report`` is the one renderer of that summary: the rewrite
guide's ``breaking_changes.py render`` calls it to write ``report.md``.

This file is copied from the rewrite guide into each tracker and
uses only the Python standard library.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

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
        "Segment",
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
        "Algorithms",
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
    "gate": ["Criteria", "Disposition", "Follow-up"],
}
PLACEHOLDER = re.compile(r"\b(?:TBD|TODO|FIXME|XXX)\b")
INVENTED = re.compile(
    r"\b(?:PipelineMachine|EndpointProgramVm|EndpointProgram|"
    r"EndpointBytecodeCompiler|CompiledEndpointResolver|HttpBindingPlan|"
    r"SchemaExtensionCache)\b"
)
BREAK_ID = re.compile(r"^ {0,3}###\s+`(?P<id>[A-Za-z0-9][A-Za-z0-9._-]*)`")
SUBHEADING = re.compile(r"^ {0,3}###\s")
ATX_HEADING = re.compile(
    r"^(?P<indent> {0,3})(?P<marks>#{1,6})(?P<body>(?:[ \t]+.*)?)$"
)
FENCE_OPEN = re.compile(r"^(?P<indent>[ \t]*)(?P<marker>`{3,}|~{3,})(?P<info>.*)$")
BLOCK_BOUNDARY = "\0block-boundary"
THEMATIC_BREAK = re.compile(
    r"^ {0,3}(?:(?:\*[ \t]*){3,}|(?:-[ \t]*){3,}|(?:_[ \t]*){3,})$"
)
BLOCK_QUOTE = re.compile(r"^ {0,3}>")
RECOMMENDATION = re.compile(r"^-\s+Recommendation:\s+(?:keep|soften)\b", re.I)
DISPOSITION = re.compile(r"^Disposition:\s+(advance|rework|blocked)\s*$")
INLINE_CODE = re.compile(r"`[^`\n]*`")
# Documents that choose names. Diagnosis and reports may quote legacy code.
NAMED = ("architecture", "design")


def atx_heading(line: str) -> tuple[int, str] | None:
    """Return a CommonMark ATX heading's level and text."""
    match = ATX_HEADING.match(line)
    if not match:
        return None
    title = match["body"].lstrip(" \t").rstrip(" \t")
    title = re.sub(r"[ \t]+#+[ \t]*$", "", title).rstrip(" \t")
    return len(match["marks"]), title


def open_fence(
    line: str,
    list_content_indents: list[int],
    content_start: int | None = None,
) -> tuple[str, int, int] | None:
    """Return a fenced-code opener's marker, length and container indent."""
    offset = content_start or 0
    match = FENCE_OPEN.match(line[offset:])
    absolute_indent = offset + indent_columns(match["indent"])[0] if match else -1
    if not match:
        return None
    containers = [0, *list_content_indents]
    eligible = [
        indent
        for indent in containers
        if indent <= absolute_indent <= indent + 3
    ]
    if not eligible:
        return None
    container_indent = max(eligible)
    marker = match["marker"]
    if marker[0] == "`" and "`" in match["info"]:
        return None
    return marker[0], len(marker), container_indent


def list_prefixes(
    line: str, active_content_indents: list[int]
) -> list[tuple[int, str, str, int]]:
    """List-marker prefixes on a line, including nested markers."""
    leading = len(line) - len(line.lstrip(" "))
    bases = [0, *active_content_indents]
    eligible = [base for base in bases if base <= leading <= base + 3]
    offset = max(eligible) if eligible else 0
    prefixes: list[tuple[int, str, str, int]] = []
    while item := LIST_ITEM.match(line[offset:]):
        marker_indent = offset + len(item["indent"])
        marker = item["ordered"] or item["bullet"]
        raw_spacing = item["spacing"] or ""
        padding = len(raw_spacing) if 1 <= len(raw_spacing) <= 4 else 1
        spacing = " " * padding
        content_indent = marker_indent + len(marker) + padding
        prefixes.append((marker_indent, marker, spacing, content_indent))
        offset = content_indent
        if len(raw_spacing) > 4 or not raw_spacing:
            break
    return prefixes


def closes_fence(line: str, fence: tuple[str, int, int]) -> bool:
    """Whether ``line`` closes ``fence`` under CommonMark's indentation rules."""
    marker, length, container_indent = fence
    match = re.fullmatch(
        rf"(?P<indent>[ \t]*){re.escape(marker)}{{{length},}}[ \t]*", line
    )
    indent = indent_columns(match["indent"])[0] if match else -1
    return bool(
        match
        and container_indent <= indent <= container_indent + 3
    )


def block_boundary_indent(line: str) -> int | None:
    """Return the indent when a block ends a surrounding list item."""
    if (
        BLOCK_BOUNDARY in line
        or THEMATIC_BREAK.match(line)
        or BLOCK_QUOTE.match(line)
    ):
        return len(line) - len(line.lstrip(" "))
    return None


def indent_columns(line: str) -> tuple[int, int]:
    """Return CommonMark indentation columns and the first content offset."""
    columns = 0
    offset = 0
    while offset < len(line) and line[offset] in " \t":
        if line[offset] == "\t":
            columns += 4 - columns % 4
        else:
            columns += 1
        offset += 1
    return columns, offset


def block_quote_line(
    line: str, active_content_indents: list[int]
) -> tuple[int, str] | None:
    """Return a block quote's indent and content in an active container."""
    indent, offset = indent_columns(line)
    if offset >= len(line) or line[offset] != ">":
        return None
    containers = [0, *active_content_indents]
    if not any(base <= indent <= base + 3 for base in containers):
        return None
    return indent, line[offset + 1 :].lstrip(" \t")


def quote_allows_lazy(content: str) -> bool:
    """Whether quote content starts a paragraph that can continue lazily."""
    if not content:
        return False
    indent, _ = indent_columns(content)
    return not (
        indent >= 4
        or atx_heading(content)
        or block_boundary_indent(content) is not None
        or open_fence(content, [])
        or list_prefixes(content, [])
    )


def markdown_lines(text: str) -> list[tuple[int, str]]:
    """Numbered Markdown lines outside fenced code blocks."""
    result: list[tuple[int, str]] = []
    fence: tuple[str, int, int] | None = None
    indented_code_base: int | None = None
    list_content_indents: list[int] = []
    previous_blank = False
    can_start_indented = True
    lazy_quote = False
    for number, line in enumerate(text.splitlines(), start=1):
        line = line.expandtabs(4)
        indent, _ = indent_columns(line)
        if indented_code_base is not None:
            if not line.strip() or indent >= indented_code_base + 4:
                previous_blank = not line.strip()
                continue
            indented_code_base = None
        if fence:
            if closes_fence(line, fence):
                fence = None
                previous_blank = False
                can_start_indented = True
                continue
            container_indent = fence[2]
            if not line.strip() or container_indent == 0 or indent >= container_indent:
                previous_blank = not line.strip()
                continue
            fence = None
        marker_prefixes = list_prefixes(line, list_content_indents)
        marker_content_start = marker_prefixes[-1][3] if marker_prefixes else None
        quote = block_quote_line(line, list_content_indents)
        if quote is None and marker_content_start is not None:
            nested = block_quote_line(line[marker_content_start:], [0])
            if nested:
                quote = (marker_content_start + nested[0], nested[1])
        if quote:
            quote_indent, quote_content = quote
            while (
                list_content_indents
                and quote_indent < list_content_indents[-1]
            ):
                list_content_indents.pop()
            for marker_indent, marker, spacing, content_indent in marker_prefixes:
                while (
                    list_content_indents
                    and marker_indent < list_content_indents[-1]
                ):
                    list_content_indents.pop()
                list_content_indents.append(content_indent)
                result.append((number, " " * marker_indent + marker + spacing))
            result.append((number, " " * quote_indent + BLOCK_BOUNDARY))
            previous_blank = False
            can_start_indented = True
            lazy_quote = quote_allows_lazy(quote_content)
            continue
        if lazy_quote:
            lazy_prefixes = list_prefixes(line, list_content_indents)
            lazy_content_start = lazy_prefixes[-1][3] if lazy_prefixes else None
            if not line.strip():
                lazy_quote = False
            elif not (
                lazy_prefixes
                or atx_heading(line)
                or block_boundary_indent(line) is not None
                or open_fence(line, list_content_indents, lazy_content_start)
            ):
                previous_blank = False
                continue
            else:
                lazy_quote = False
        heading = atx_heading(line)
        boundary_indent = block_boundary_indent(line)
        if heading or boundary_indent is not None:
            block_indent = indent if boundary_indent is None else boundary_indent
            while list_content_indents and block_indent < list_content_indents[-1]:
                list_content_indents.pop()
        prefixes = (
            []
            if heading or boundary_indent is not None
            else list_prefixes(line, list_content_indents)
        )
        if prefixes:
            for indent, _, _, content_indent in prefixes:
                while list_content_indents and indent < list_content_indents[-1]:
                    list_content_indents.pop()
                list_content_indents.append(content_indent)
        elif line.strip() and previous_blank:
            while list_content_indents and indent < list_content_indents[-1]:
                list_content_indents.pop()
        if line.strip() and can_start_indented:
            containers = [0, *list_content_indents]
            code_base = max(base for base in containers if base <= indent)
            if indent >= code_base + 4:
                indented_code_base = code_base
                previous_blank = False
                continue
        content_start = prefixes[-1][3] if prefixes else None
        if content_start is not None:
            content_indent, _ = indent_columns(line[content_start:])
            if content_indent >= 4:
                for marker_indent, marker, spacing, _ in prefixes:
                    result.append(
                        (number, " " * marker_indent + marker + spacing)
                    )
                indented_code_base = content_start
                previous_blank = False
                can_start_indented = False
                continue
        if opening := open_fence(line, list_content_indents, content_start):
            if prefixes:
                for indent, marker, spacing, _ in prefixes:
                    result.append((number, " " * indent + marker + spacing))
            else:
                result.append((number, " " * opening[2] + BLOCK_BOUNDARY))
            fence = opening
            previous_blank = False
            can_start_indented = False
            continue
        result.append((number, line))
        previous_blank = not line.strip()
        can_start_indented = (
            previous_blank or heading is not None or boundary_indent is not None
        )
    return result


def kind(folder: Path, path: Path) -> str | None:
    relative = path.relative_to(folder)
    if relative.parts[0] == "validation" and len(relative.parts) == 2:
        return "validation"
    if len(relative.parts) == 1 and path.stem in ("assignment", "gate"):
        return path.stem
    return None


def check(path: Path, document: str | None, problems: list[str]) -> list[str]:
    """Check one document and return the IDs of the breaks it lists."""
    lines = path.read_text(encoding="utf-8").splitlines()
    headings: list[str] = []
    section = ""
    heading_stack: list[tuple[int, str]] = []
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

    for number, line in markdown_lines("\n".join(lines)):
        stripped = line.lstrip()
        parsed_heading = atx_heading(line)
        if parsed_heading:
            level, title = parsed_heading
            while heading_stack and heading_stack[-1][0] >= level:
                heading_stack.pop()
            heading_stack.append((level, title))
            if level == 2:
                close_entry()
                entry_line = 0
                section = title
                headings.append(section.lower())
            elif level == 1:
                close_entry()
                entry_line = 0
                section = ""
        if section.lower() == BREAKING.lower() and SUBHEADING.match(line):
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
        in_rejected = any(
            "rejected alternatives" in title.lower() for _, title in heading_stack
        )
        if document in NAMED and not in_rejected:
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
        "rewrite guide's `scripts/breaking_changes.py render`. Don't edit it by hand.",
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
    reports_root = folder / "breaking-changes"
    for summary in sorted(reports_root.rglob("report.md")):
        if not summary.with_name("report.json").is_file():
            problems.append(
                f"{summary}: has no report.json beside it; generated summaries "
                "must keep their source report"
            )
    for path in sorted(reports_root.rglob("report.json")):
        if reports_root not in path.parents:
            continue
        summary = path.with_name("report.md")
        try:
            expected = summarize_report(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            problems.append(f"{path}: can't summarize this report ({error!r})")
            continue
        if not summary.is_file():
            problems.append(
                f"{path}: add report.md, generated by the rewrite guide's "
                "'scripts/breaking_changes.py render'"
            )
        elif summary.read_text(encoding="utf-8") != expected:
            problems.append(
                f"{summary}: doesn't match report.json; regenerate it with the "
                "rewrite guide's 'scripts/breaking_changes.py render'"
            )
        if listed is None:
            continue
        for entry in json.loads(path.read_text(encoding="utf-8"))["breaks"]:
            if decision_reasons(entry) and entry["id"] not in listed:
                problems.append(
                    f"{summary}: break `{entry['id']}` needs a decision; list it "
                    f"under '## {BREAKING}' in its spec"
                )


def check_specs(specs: Path, folder: Path, problems: list[str]) -> set[str]:
    """Check a rewrite's specs and return the IDs of the breaks they list."""
    namespace = folder.name
    listed: set[str] = set()
    for path in sorted(specs.rglob(f"{namespace}-architecture.md")):
        listed.update(check(path, "architecture", problems))
    for path in sorted(specs.rglob(f"{namespace}-design-*.md")):
        listed.update(check(path, "design", problems))
    return listed


SURFACE_FILE = "legacy-surface.json"
SURFACE_FIELDS = {"schema_version", "legacy", "command", "status", "reason", "symbols"}
CATEGORIES = ("preserve", "adapt", "automate", "document", "remove")
HOLDS = ("stub", "model", "build", "generated", "oracle")
SPEC_ONLY = ("stub", "model")
LEGACY_LINE = re.compile(r"^-\s+Legacy SDK:\s+`[^`]+`\s+at\s+`[^`]+`")
TASK_SLUG = re.compile(r"^\s*- \[[ xX]\] `(?P<slug>[^`]+)`")
REQUIREMENT = re.compile(r"^ {0,3}###\s+Requirement\s+AR(?P<n>\d+)\b")
LIST_ITEM = re.compile(
    r"^(?P<indent> {0,3})(?:(?P<ordered>\d{1,9}[.)])|(?P<bullet>[-+*]))"
    r"(?P<spacing>[ \t]+|$)"
)
REQUIREMENT_CITE = re.compile(r"\bAR(?P<n>\d+)(?:\.(?P<m>\d+))?\b")
DESIGN_SECTION = re.compile(r"^ {0,3}###\s+D(?P<n>\d+)\b")
SECTION_CITE = re.compile(r"§D(?P<n>\d+)\b")
UNIMPLEMENTED = re.compile(r"unimplemented: (?P<id>[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?)")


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
    for number, line in markdown_lines(text):
        if heading := atx_heading(line):
            if heading[0] == 2:
                section = heading[1].lower()
            elif heading[0] == 1:
                section = ""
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
        cells = table_cells(line)
        if not found or number != previous + 1:
            found.append(([cell.lower() for cell in cells], []))
        elif not all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            header, rows = found[-1]
            rows.append((number, dict(zip(header, cells))))
        previous = number
    return found


def table_cells(line: str) -> list[str]:
    """Split one Markdown table row without treating an escaped pipe as a cell."""
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    cells: list[str] = []
    cell: list[str] = []
    escaped = False
    for character in text:
        if escaped:
            cell.append(character)
            escaped = False
        elif character == "\\":
            cell.append(character)
            escaped = True
        elif character == "|":
            cells.append("".join(cell).strip())
            cell = []
        else:
            cell.append(character)
    cells.append("".join(cell).strip())
    if cells and not cells[-1]:
        cells.pop()
    return cells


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
            f"{path}: add it with the rewrite guide's 'scripts/breaking_changes.py "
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
        name = f"{folder.name}-architecture.md"
    elif len(relative) == 3 and relative[0] == "designs":
        name = f"{folder.name}-design-{relative[1]}.md"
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
            "guide's 'scripts/breaking_changes.py render' with --specs again"
        )


def check_citations(
    architecture: Path | None, designs: list[Path], problems: list[str]
) -> None:
    """Each AR<n>[.<m>] names a requirement and criterion; each §D<n> a section."""
    criteria: dict[int, int] = {}
    if architecture is not None:
        current = None
        criterion_content_indent: int | None = None
        other_list_content_indents: list[int] = []
        previous_blank = False
        for _, _, line in prose_lines(architecture.read_text(encoding="utf-8")):
            if heading := REQUIREMENT.match(line):
                current = int(heading["n"])
                criteria[current] = 0
                criterion_content_indent = None
                other_list_content_indents = []
            elif heading := atx_heading(line):
                if heading[0] <= 3:
                    current = None
                    criterion_content_indent = None
                    other_list_content_indents = []
                elif current is not None:
                    indent = len(line) - len(line.lstrip(" "))
                    while (
                        other_list_content_indents
                        and indent < other_list_content_indents[-1]
                    ):
                        other_list_content_indents.pop()
                    if (
                        criterion_content_indent is not None
                        and indent < criterion_content_indent
                    ):
                        criterion_content_indent = None
            elif current is not None and (
                boundary_indent := block_boundary_indent(line)
            ) is not None:
                while (
                    other_list_content_indents
                    and boundary_indent < other_list_content_indents[-1]
                ):
                    other_list_content_indents.pop()
                if (
                    criterion_content_indent is not None
                    and boundary_indent < criterion_content_indent
                ):
                    criterion_content_indent = None
            elif current is not None and (
                prefixes := list_prefixes(
                    line,
                    [
                        *other_list_content_indents,
                        *(
                            [criterion_content_indent]
                            if criterion_content_indent is not None
                            else []
                        ),
                    ],
                )
            ):
                for indent, marker, _, content_indent in prefixes:
                    while (
                        other_list_content_indents
                        and indent < other_list_content_indents[-1]
                    ):
                        other_list_content_indents.pop()
                    if marker[0].isdigit():
                        if not other_list_content_indents:
                            if criterion_content_indent is None:
                                criterion_content_indent = content_indent
                            if indent < criterion_content_indent:
                                criteria[current] += 1
                                criterion_content_indent = content_indent
                    else:
                        if (
                            criterion_content_indent is not None
                            and indent < criterion_content_indent
                        ):
                            criterion_content_indent = None
                        other_list_content_indents.append(content_indent)
            elif current is not None and line.strip() and previous_blank:
                indent = len(line) - len(line.lstrip(" "))
                while (
                    other_list_content_indents
                    and indent < other_list_content_indents[-1]
                ):
                    other_list_content_indents.pop()
                if (
                    criterion_content_indent is not None
                    and indent < criterion_content_indent
                ):
                    criterion_content_indent = None
            previous_blank = not line.strip()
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
        relative = Path(files[0])
        target = (root / relative).resolve()
        try:
            target.relative_to(root.resolve())
        except ValueError:
            problems.append(
                f"{path}:{number}: {files[0]} must stay inside the repository"
            )
            continue
        if relative.is_absolute() or ".." in relative.parts:
            problems.append(
                f"{path}:{number}: {files[0]} must be repository-relative"
            )
            continue
        if lands != "spec":
            continue
        if not target.is_file():
            problems.append(f"{path}:{number}: {files[0]} lands with the spec; add it to this PR")
            continue
        if holds == "stub":
            for marker in UNIMPLEMENTED.finditer(target.read_text(encoding="utf-8", errors="replace")):
                if marker["id"] not in tasks:
                    problems.append(
                        f"{target}: 'unimplemented: {marker['id']}' names no task in {path.name}"
                    )


def check_unimplemented(root: Path, docs_root: Path, namespace: str, problems: list[str]) -> None:
    """Once the integration report exists, no stub body of the rewrite remains."""
    marker = f"unimplemented: {namespace}-".encode()
    skip = {(root / "specs").resolve(), docs_root.resolve(), (root / ".git").resolve()}
    hits = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or any(parent in skip for parent in path.resolve().parents):
            continue
        try:
            if marker in path.read_bytes():
                hits.append(path)
        except OSError:
            continue
    for path in hits[:20]:
        problems.append(f"{path}: still has an '{marker.decode()}' stub body")


def check_machine(folder: Path, specs: Path, docs_root: Path, problems: list[str]) -> None:
    """The checks a review used to do by hand: surface, records, citations, stubs."""
    namespace = folder.name
    root = specs.resolve().parent
    architectures = sorted(specs.rglob(f"{namespace}-architecture.md"))
    if len(architectures) > 1:
        names = ", ".join(str(path.relative_to(specs)) for path in architectures)
        problems.append(
            f"{specs}: expected at most one {namespace}-architecture.md; found "
            f"{len(architectures)} ({names})"
        )
    architecture = architectures[0] if len(architectures) == 1 else None
    designs = sorted(specs.rglob(f"{namespace}-design-*.md"))
    designs_by_name: dict[str, list[Path]] = {}
    for path in designs:
        designs_by_name.setdefault(path.name, []).append(path)
    for name, matches in designs_by_name.items():
        if len(matches) > 1:
            paths = ", ".join(str(path.relative_to(specs)) for path in matches)
            problems.append(
                f"{specs}: expected at most one {name}; found {len(matches)} "
                f"({paths})"
            )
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
    if legacy and architecture is not None:
        check_surface(folder, architecture, reports, problems)
    check_citations(architecture, designs, problems)
    for path in designs:
        check_files(path, root, problems)
    if (folder / "validation" / "integration.md").is_file():
        check_unimplemented(root, docs_root, namespace, problems)


def owns(namespace: str, stem: str) -> bool:
    """Whether a spec named ``stem`` belongs to the rewrite ``namespace``."""
    return stem == namespace or stem == f"{namespace}-architecture" or stem.startswith(
        f"{namespace}-design-"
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
    candidates = sorted(path for path in root.glob("*") if path.is_dir())
    folders = [path for path in candidates if (path / "assignment.md").is_file()]
    for path in candidates:
        if path not in folders:
            problems.append(f"{path}: add the rewrite's assignment.md")
    if specs is not None:
        namespaces = [folder.name for folder in folders]
        for path in sorted(specs.rglob("sdk-rewrite/*.md")):
            if not any(owns(namespace, path.stem) for namespace in namespaces):
                problems.append(
                    f"{path}: no rewrite folder under {root} has this spec's "
                    "assignment.md"
                )
    if not candidates and not problems:
        # A setup PR lands this check before the first epic adds a rewrite.
        print(f"No rewrite folder under {root} yet; nothing to check.")
        return 0
    for folder in folders:
        for path in sorted(folder.rglob("*.md")):
            check(path, kind(folder, path), problems)
        listed = None if specs is None else check_specs(specs, folder, problems)
        check_breaking_reports(folder, listed, problems)
        if specs is not None:
            check_machine(folder, specs, root, problems)
    for problem in problems:
        print(problem)
    if problems:
        print(f"{len(problems)} problem(s) in rewrite documents.", file=sys.stderr)
        return 1
    print(f"Rewrite documents pass in {len(folders)} folder(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
