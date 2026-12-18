#!/usr/bin/env python3
"""Check the real imports of a rewrite's built packages against its level table.

Usage: check_level_imports.py DOCS --specs SPECS_DIR [--root ROOT]
                              [--allow PATTERN]... [--fix]

When the rewrite's folder DOCS, ``rewrite/``, has an ``assignment.md``, the
check reads the architecture spec, ``<ns>-architecture.md`` under SPECS_DIR
(``<ns>`` from the assignment's ``- Namespace:`` line), and
its ``## Levels`` table, then asks the assignment's language for the real
imports of every package built under ROOT (the checkout's top, ``.`` by
default). Each import of another rewrite package must be named in the
importing package's ``Imports`` cell. Tests' imports don't count, as in the
table, and a folder of test files only is no built package. A built
package with no row is a note, so its row gets added, unless its folder
matches an --allow pattern (relative to ROOT, as in ``fnmatch``); an
import of it by a listed package fails.

For each package whose cell misses an import, it prints the row's line, the
imports to add and the whole row as it must read. When every added import
sits below the package's level, no level moves and the row fix is the
whole change; ``--fix`` appends the imports to the architecture's cell,
leaving any other text in it. When an import would move a level, the
check names the packages that move and writes no fix for that row: a
move is a decision the guide's Levels rule names. ``--specs`` may name
another worktree's specs, while ROOT is the worktree with the code.
An import that breaks the client and server split fails with no row fix.
A cell that names a package the code doesn't import is printed as a note,
not a failure: the package may not import it yet.

The language seam is ``READERS``: one function per language that returns
each built package's folder, its name in the table's terms and the
rewrite packages it imports. Go's reader runs ``go list -e -json ./...``
in ROOT. Ruby's and Python's readers parse source with no toolchain,
through check_moved_imports.py's ``source_index``, outside ``legacy/`` and
``wip/``: a Ruby package is a gem, a folder with a ``*.gemspec``, named by
its folder or gem name, or one top-level name of its ``lib/`` when that
holds more than one; a Python package is a distribution, a folder with a
``pyproject.toml`` or ``setup.py``, named by its folder, project name or
only top-level package, or one top-level package when it holds more. Spec
and test files' imports don't count; every other import does, a Python
one under ``if TYPE_CHECKING:``, in a ``try`` or in a function included.
A language with no reader fails with a message, never a guess.
shortcut: Go's reader sees the host's build tags only, so a package whose
files all build for another OS goes unchecked; list each GOOS when a
rewrite has one. The package at the checkout's top, the root package
the guide's Package boundaries rule asks for, is ``.`` in the table.
A rewrite with no architecture or no ``## Levels`` table yet passes.

This file is copied from the rewrite guide into each tracker beside
``check_rewrite_docs.py``, whose table readers it imports, and uses only
the Python standard library.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_rewrite_docs as docs  # noqa: E402
import check_moved_imports as moved  # noqa: E402


@dataclass
class Built:
    """One built package: its folder under ROOT, the names the table may
    give it, and the rewrite packages it imports, by folder."""

    folder: str
    names: tuple[str, ...]
    imports: set[str] = field(default_factory=set)


@dataclass
class Row:
    number: int
    package: str
    level: int | None
    side: str | None
    imports: list[str]
    line: str


Reader = Callable[[Path], list[Built]]


def go_packages_from(stream: str, root: Path) -> list[Built]:
    """The main module's packages in ``go list -e -json`` output: each one's
    folder under ``root``, its names (the folder, then the import path
    after the module path), and its non-test imports of other main-module
    packages, by folder."""
    decoder = json.JSONDecoder()
    found: list[dict] = []
    index = 0
    while index < len(stream):
        while index < len(stream) and stream[index].isspace():
            index += 1
        if index >= len(stream):
            break
        item, index = decoder.raw_decode(stream, index)
        found.append(item)
    folders: dict[str, str] = {}
    built: list[tuple[dict, str, tuple[str, ...]]] = []
    top = root.resolve()
    for item in found:
        module = item.get("Module") or {}
        if item.get("Standard") or not module.get("Main") or not item.get("Dir"):
            continue
        if not item.get("GoFiles") and not item.get("CgoFiles"):
            continue  # Test files only: tests' imports don't count.
        try:
            folder = Path(item["Dir"]).resolve().relative_to(top).as_posix()
        except ValueError:
            continue
        path = item.get("ImportPath", "")
        folders[path] = folder
        inside = path[len(module["Path"]):].lstrip("/") if path.startswith(module["Path"]) else ""
        # The package at the module root, such as Go's `smithy`, is `.`.
        names = tuple(dict.fromkeys(n for n in (folder, inside) if n))
        built.append((item, folder, names))
    return [
        Built(folder, names, {folders[i] for i in item.get("Imports") or [] if i in folders})
        for item, folder, names in built
    ]


def go_packages(root: Path) -> list[Built]:
    """The packages ``go list`` builds in ``root``'s module: none before the
    foundation adds the root ``go.mod``."""
    if not (root / "go.mod").is_file():
        return []
    done = subprocess.run(
        ["go", "list", "-e", "-json", "./..."], cwd=root, capture_output=True, text=True
    )
    if done.returncode:
        raise RuntimeError(f"go list failed in {root}: {done.stderr.strip()}")
    return go_packages_from(done.stdout, root)


def tree_packages(root: Path, suffix: str) -> list[Built]:
    """The gems (``.rb``) or distributions (``.py``) under ``root``, outside
    ``legacy/`` and ``wip/``, as check_moved_imports.py's ``source_index``
    finds them, each with the other packages its non-test files import."""
    skip = {root / moved.LEGACY_DIR, root / moved.WIP_DIR}
    index = moved.source_index(root, suffix, skip)
    top = moved._norm(root)
    imports: dict[str, set[str]] = {unit.folder: set() for unit in index.units}
    for file, folder in index.unit_of.items():
        if moved.is_test_file(file.relative_to(top)):
            continue  # Tests' imports don't count.
        for feature in moved.file_imports(file, index):
            other = index.unit_of.get(index.features[feature])
            if other is not None and other != folder:
                imports[folder].add(other)
    return [Built(unit.folder, unit.names, imports[unit.folder]) for unit in index.units]


def ruby_packages(root: Path) -> list[Built]:
    """Each gem, a folder with a ``*.gemspec``, or each top-level name of its
    ``lib/`` when it holds more than one, and the ``require``,
    ``require_relative`` and ``autoload`` edges between them."""
    return tree_packages(root, ".rb")


def python_packages(root: Path) -> list[Built]:
    """Each distribution, a folder with a ``pyproject.toml`` or ``setup.py``,
    or each top-level package of it when it holds more than one, and the
    absolute and relative imports between them."""
    return tree_packages(root, ".py")


# The language seam: add a reader here when a rewrite in that language
# builds its first package. Until then the check fails and says so.
READERS: dict[str, Reader] = {"go": go_packages, "ruby": ruby_packages, "python": python_packages}


def level_rows(path: Path) -> tuple[list[str], dict[str, Row]] | None:
    """The ``## Levels`` table's header and rows by package, or None."""
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    found = docs.tables(docs.prose_lines(text), "levels")
    if not found or not all(c in found[0][0] for c in docs.LEVEL_COLUMNS):
        return None
    header, rows = found[0]
    table: dict[str, Row] = {}
    for number, row in rows:
        name = (docs.code_spans(row["package"]) or [row["package"]])[0].rstrip("/")
        level = row["level"].strip("` ")
        cell = row["imports"].strip("` ").lower()
        imports = [] if cell in ("", "none", "-") else [
            span.rstrip("/") for span in docs.code_spans(row["imports"])
        ]
        table[name] = Row(number, name, int(level) if level.isdigit() else None,
                          docs.side_of(row["side"]), imports, lines[number - 1])
    return header, table


def levels_of(table: dict[str, list[str]]) -> dict[str, int | None]:
    """Each package's level from its imports: 0 with none, else one more
    than the highest; None on a cycle or an unknown import."""
    computed: dict[str, int | None] = {}

    def depth(name: str, seen: tuple[str, ...]) -> int | None:
        if name in seen or name not in table:
            return None
        if name not in computed:
            levels = [depth(i, (*seen, name)) for i in table[name]]
            computed[name] = None if None in levels else (1 + max(levels) if levels else 0)
        return computed[name]

    return {name: depth(name, ()) for name in table}


def on_cycle(name: str, table: dict[str, list[str]]) -> bool:
    """Whether ``name`` reaches itself through ``table``'s imports, so only
    a cycle's members are named, never the packages that import one."""
    seen: set[str] = set()
    todo = list(table.get(name, []))
    while todo:
        current = todo.pop()
        if current == name:
            return True
        if current not in seen:
            seen.add(current)
            todo.extend(table.get(current, []))
    return False


def with_imports(line: str, header: list[str], add: list[str]) -> str:
    """The table row ``line`` with ``add`` appended to its Imports cell, or
    in place of a ``none`` cell; any other text in the cell stays."""
    cells = line.strip().strip("|").split("|")
    column = header.index("imports")
    cell = cells[column].strip()
    spans = ", ".join(f"`{i}`" for i in add)
    empty = cell.strip("` ").lower() in ("", "none", "-")
    cells[column] = " " + (spans if empty else f"{cell}, {spans}") + " "
    indent = line[: len(line) - len(line.lstrip())]
    return indent + "|" + "|".join(cells) + "|"


@dataclass
class Result:
    problems: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    fixes: dict[int, str] = field(default_factory=dict)


def compare(architecture: Path, built: list[Built], allow: list[str]) -> Result:
    """The architecture's ``## Levels`` table against the built packages."""
    result = Result()
    parsed = level_rows(architecture)
    if parsed is None:
        result.notes.append(f"{architecture}: no '## Levels' table with every column yet")
        return result
    header, table = parsed
    by_folder: dict[str, str] = {}
    for package in built:
        name = next((n for n in package.names if n in table), None)
        if name is not None:
            by_folder[package.folder] = name
        elif not any(fnmatch.fnmatch(package.folder, p) for p in allow):
            result.notes.append(
                f"{architecture}: `{package.folder}` is a built package that '## Levels' "
                "doesn't list; add its row when it is a rewrite package, or --allow its folder"
            )
    # Only listed imports count toward a level, as in check_rewrite_docs.
    listed = {name: [i for i in row.imports if i in table] for name, row in table.items()}
    wanted: dict[str, list[str]] = {name: list(imports) for name, imports in listed.items()}
    missing: dict[str, list[str]] = {}
    for package in built:
        name = by_folder.get(package.folder)
        if name is None:
            continue
        row = table[name]
        real = sorted({by_folder[f] for f in package.imports if f in by_folder} - {name})
        for folder in sorted(f for f in package.imports if f not in by_folder):
            result.problems.append(
                f"{architecture}:{row.number}: `{name}` imports `{folder}`, which "
                "'## Levels' doesn't list"
            )
        broken = set()
        for imported in real:
            theirs = table[imported].side
            if row.side and theirs and theirs not in docs.SIDE_IMPORTS[row.side]:
                broken.add(imported)
                result.problems.append(
                    f"{architecture}:{row.number}: `{name}` ({row.side}) imports `{imported}` "
                    f"({theirs}), which the client and server split forbids; change the code, "
                    "not the row"
                )
        # A side break gets no row fix: the code changes instead.
        add = [i for i in real if i not in row.imports and i not in broken]
        if add:
            missing[name] = add
            wanted[name] = listed[name] + add
        unused = [i for i in row.imports if i in table and i not in real]
        if unused:
            result.notes.append(
                f"{architecture}:{row.number}: `{name}`'s Imports cell names "
                f"{', '.join(f'`{i}`' for i in unused)}, which its code doesn't import yet"
            )
    if not missing:
        return result
    before = levels_of(listed)
    after = levels_of(wanted)
    moved = sorted(n for n in table if after.get(n) != before.get(n))
    for name, add in missing.items():
        row = table[name]
        fixed = with_imports(row.line, header, add)
        # A row whose added imports all sit below its level moves no level,
        # alone or beside the other such rows, so --fix may write it.
        level = before.get(name)
        fixable = level is not None and all(
            before.get(i) is not None and before[i] < level for i in add
        )
        if fixable:
            label = "Row fix"
        elif level is None or any(before.get(i) is None for i in add):
            label = "Row (fix the table's existing cycle first)"
        else:
            label = "Row (needs a level-move decision)"
        result.problems.append(
            f"{architecture}:{row.number}: `{name}` imports "
            f"{', '.join(f'`{i}`' for i in add)}, which its Imports cell doesn't name. "
            f"{label}:\n  {fixed.strip()}"
        )
        if fixable:
            result.fixes[row.number] = fixed
    if moved:
        cycle = [n for n in moved if after.get(n) is None and on_cycle(n, wanted)]
        if cycle:
            result.problems.append(
                f"{architecture}: these imports put "
                f"{', '.join(f'`{n}`' for n in cycle)} on an import cycle; change the code"
            )
        shifts = [f"`{n}` {before.get(n)} -> {after[n]}" for n in moved if after.get(n) is not None]
        if shifts:
            result.problems.append(
                f"{architecture}: with these imports, packages move level: {', '.join(shifts)}. "
                "A package moves only with a decision, as the guide's Levels rule says; "
                "--fix writes only the rows that move no level"
            )
    return result


def write_fixes(architecture: Path, fixes: dict[int, str]) -> None:
    with architecture.open(encoding="utf-8", newline="") as handle:
        lines = handle.read().splitlines(keepends=True)
    for number, line in fixes.items():
        ending = lines[number - 1][len(lines[number - 1].rstrip("\r\n")):]
        lines[number - 1] = line + ending
    with architecture.open("w", encoding="utf-8", newline="") as handle:
        handle.write("".join(lines))


def language_of(assignment: Path) -> str:
    for line in assignment.read_text(encoding="utf-8").splitlines():
        if match := docs.LANGUAGE_LINE.match(line):
            return match["value"].strip("` ").lower()
    return ""


def main(argv: list[str], readers: dict[str, Reader] | None = None) -> int:
    parser = argparse.ArgumentParser(add_help=True)
    parser.add_argument("docs", type=Path)
    parser.add_argument("--specs", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--allow", action="append", default=[])
    parser.add_argument("--fix", action="store_true")
    args = parser.parse_args(argv)
    readers = READERS if readers is None else readers
    failed = False
    for assignment in [args.docs / "assignment.md"] if (args.docs / "assignment.md").is_file() else []:
        namespace = docs.namespace_of(args.docs)
        architectures = sorted(args.specs.rglob(f"{namespace}-architecture.md"))
        if len(architectures) > 1:
            print(f"{namespace}: more than one architecture spec: "
                  f"{', '.join(map(str, architectures))}", file=sys.stderr)
            failed = True
            continue
        if not architectures:
            print(f"{namespace}: no architecture spec yet; nothing to check")
            continue
        architecture = architectures[0]
        if level_rows(architecture) is None:
            print(f"{architecture}: no '## Levels' table yet; nothing to check")
            continue
        language = language_of(assignment)
        reader = readers.get(language)
        if reader is None:
            print(
                f"{assignment}: the level-import check has no reader for "
                f"{language or 'this language'}; add one to READERS in "
                "check_level_imports.py, or keep this step off and let the rewrite's own "
                "dependency check read '## Levels'",
                file=sys.stderr,
            )
            failed = True
            continue
        try:
            built = reader(args.root)
        except (OSError, RuntimeError) as error:
            print(f"{assignment}: {error}", file=sys.stderr)
            failed = True
            continue
        result = compare(architecture, built, args.allow)
        for note in result.notes:
            print(f"note: {note}")
        for problem in result.problems:
            print(problem)
        if args.fix and result.fixes:
            write_fixes(architecture, result.fixes)
            print(f"{architecture}: wrote {len(result.fixes)} row fix(es); rerun the check")
        if result.problems:
            failed = True
        else:
            print(f"{architecture}: the real imports of {len(built)} package(s) match '## Levels'")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
