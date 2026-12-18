#!/usr/bin/env python3
"""Check the imports of the legacy code a rewrite spec moves.

Usage: check_moved_imports.py --legacy LEGACY_DIR [SPEC... | --specs SPECS_DIR]
                              [--root ROOT [--allow FOLDER]...]
       check_moved_imports.py --legacy LEGACY_DIR --specs SPECS_DIR --moves BASE

With --moves, it reads each file added outside LEGACY_DIR since the commit
BASE, from the top of the checkout or ROOT, and prints whether it is a
pure move the review skips. A file is one only when a spec moves a legacy
file of the same name and the two match byte for byte, but that a Go file
may rename its package clause, ``package <name>`` alone on its line, and
rewrite an import path, on an import spec line, from the legacy module to
the same path under the root ``go.mod``'s module, or to the new path its
``### Moved code`` row gives in a code span, one per import. Any other
difference, a line added or dropped among them, sends the file to review.
It always exits 0: its output is the review's input.

With --wip WIP_DIR, the tracker's ``wip/`` folder, a spec may also move
code from the WIP SDK, which carries no compatibility promise but follows
the same rules: a ``keep`` or ``adapt`` row's ``Reads`` cell names its
paths as ``WIP `a` at `<commit>```, and a ``Moves`` bullet says ``from the
WIP commit``. Its imports of the WIP module count like legacy imports, the
``### Moved code`` table names that module in full, a pure move may rewrite
them to the new module, and with --root new code never imports it.

LEGACY_DIR holds the legacy SDK at the legacy commit the spec cites: the
tracker's ``legacy/`` folder. With --specs the check reads every
``sdk-rewrite/*.md`` spec under SPECS_DIR, as the ``rewrite-docs`` check
does.

With --root, it also reads every source file under ROOT outside
LEGACY_DIR, dot folders, installed third-party code (``vendor/``,
``node_modules/``, a virtual environment) and each --allow folder (relative to ROOT, or a
pattern such as ``**/legacydiff``), and
fails each import of a module whose ``go.mod`` sits under LEGACY_DIR:
new code never imports the legacy SDK. An import under both a legacy
module and a new one, such as ``<legacy>/v3/x`` for the new module
``<legacy>/v3``, belongs to the longer module path.

A spec moves legacy code in two places:

- each ``keep`` or ``adapt`` row of its ``## Component specs`` table, whose
  ``Reads`` cell names the legacy paths as ``Legacy `a`, `b/` at `<commit>```;
  and
- each ``Moves`` bullet of its tasks, which names the legacy paths before
  ``from`` and what it leaves out after ``leaving out``, up to the next ``;``.

A path is a file or a folder; a folder moves every file under it, test files
and build-tagged files included. The check reads every import in those
files and keeps each one that points at the legacy module or at a package
the spec's legacy surface table removes (a ``remove`` row, with ``<pkg>.*``
for one package and ``<pkg>/*`` or ``<prefix>*`` for a tree).

The spec's ``### Moved code`` section holds the import table. Its first
column names the imports in code spans: the first row names the legacy
module in full, and later rows write ``.../<path>`` or ``<dir>/<path>`` for
a path under it, with ``{a,b}`` for several. A span with no ``/``, such as
a row ID, is not an import. Its second column starts with the
file counts, one per import in the row, such as ``24 and 10``; a row with
no counts handles its imports without a count.

Ruby and Python have no module path, so a ``.rb`` or ``.py`` import counts
when it resolves to a file of the legacy or WIP tree's own gems or
distributions: a Ruby ``require``, ``require_relative`` or ``autoload``
feature such as ``seahorse/client/base``, or a Python module such as
``botocore.client``, absolute or relative. The table names it under the
first row's name, ``.../seahorse/client/base`` or ``.../botocore.client``,
and a WIP one as ``wip/<feature>``. With --root, a Ruby or Python import of
a legacy or WIP feature that the new code's own packages don't define fails,
the longer module owning a Python import, as the longer path owns a Go one,
as does a ``require_relative`` into ``legacy/`` or ``wip/``. A pure move of
a Ruby or Python file is byte for byte.

It prints, for each import, the moved files that import it and the count
the table must state, and fails when a moved path is missing from the
legacy tree, an import has no row, or a stated count differs. A spec that
moves no legacy code passes.

This file is copied from the rewrite guide into each tracker and uses only the
Python standard library.
"""
from __future__ import annotations

import argparse
import ast
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

INLINE_CODE = re.compile(r"`([^`\n]+)`")
LEGACY_READS = re.compile(r"Legacy\s+(?P<paths>.*?)\s+at\s+`(?P<commit>[0-9a-f]{7,40})`")
WIP_READS = re.compile(r"WIP\s+(?P<paths>.*?)\s+at\s+`(?P<commit>[0-9a-f]{7,40})`")
# A Moves bullet that moves code from the WIP SDK rather than the legacy SDK.
FROM_WIP = re.compile(r"\bfrom the WIP\b")
WIP_DIR = "wip"
LEGACY_DIR = "legacy"
MOVES = re.compile(r"^\s*- Moves\b(?P<text>.*)$")
COUNTS = re.compile(r"^\s*(\d+)((?:\s*(?:,|and|, and)\s*\d+\b)*)")
GO_BLOCK = re.compile(r"^import\s*\((?P<body>.*?)^\)", re.M | re.S)
GO_SINGLE = re.compile(r'^import\s+(?:[\w.]+\s+)?"(?P<path>[^"]+)"', re.M)
GO_SPEC = re.compile(r'^\s*(?:[\w.]+\s+)?"(?P<path>[^"]+)"', re.M)


def go_imports(text: str) -> set[str]:
    found = {match["path"] for match in GO_SINGLE.finditer(text)}
    for block in GO_BLOCK.finditer(text):
        found |= {match["path"] for match in GO_SPEC.finditer(block["body"])}
    return found


# --- Ruby and Python: imports between a tree's own packages ---------------
#
# Go names an import by its full module path. Ruby and Python name one by a
# path their load path resolves, so these readers resolve each import against
# the packages of one tree, the legacy SDK, the WIP SDK or the new code, and
# name it by its feature: a Ruby ``require`` path (``seahorse/client/base``)
# or a Python dotted module (``botocore.client``). check_level_imports.py
# builds its Ruby and Python readers on the same code.
#
# Ruby: a gem is a folder with a ``*.gemspec``, and its features are the
# ``.rb`` files under its ``lib/``. ``require 'x'`` and ``autoload :X, 'x'``
# name the feature ``x``; ``require_relative`` and ``require
# File.expand_path(p, __dir__ or __FILE__)`` name a file.
# Python: a distribution is a folder with a ``pyproject.toml`` or
# ``setup.py``, its packages sit in its ``src/`` when it has one, else beside
# it, and its modules are the ``.py`` files of each top-level package (a
# folder with ``__init__.py``) or top-level module. ``import a.b`` and ``from
# a.b import c`` name the longest module of ``a.b.c`` the tree defines;
# relative imports name the module they find.
# shortcut: a require or import built at run time (a variable, an
# interpolated string, ``importlib``), a Ruby gem whose ``require_paths`` is
# not ``lib``, and a Python namespace package (no ``__init__.py``) are not
# read; read them when a rewrite has one.

RUBY_REF = re.compile(
    r"""^[ \t]*(?:(?:Kernel\.)?(?P<kind>require_relative|require)\b|(?:[\w:]+\.)?autoload\b\s*\(?\s*:?\w+\s*,)"""
    r"""\s*\(?\s*(?:(?P<q>['"])(?P<path>[^'"#\n]+)(?P=q)"""
    r"""|File\.expand_path\(\s*(?P<q2>['"])(?P<epath>[^'"#\n]+)(?P=q2)\s*,\s*(?P<base>__dir__|__FILE__)\s*\))""",
    re.M,
)
PY_FROM = re.compile(r"^[ \t]*from[ \t]+(?P<dots>\.*)(?P<module>[\w.]*)[ \t]+import[ \t]+\(?(?P<names>[\w., \t]+)", re.M)
PY_IMPORT = re.compile(r"^[ \t]*import[ \t]+(?P<names>[\w., \t]+)", re.M)
# Folders no tree search enters, beside dot folders: they hold no package of
# the tree, or only test fixtures.
TREE_SKIP = {"vendor", "node_modules", "__pycache__", "spec", "test", "tests"}
# Python top-level packages that hold tests: importable, so indexed, never a unit.
PY_TEST_PACKAGES = {"tests", "test"}


@dataclass
class Unit:
    """One package in check_level_imports' terms: its folder under the tree
    and the names a ``## Levels`` table may give it."""

    folder: str
    names: tuple[str, ...]


@dataclass
class Index:
    """The features a tree's packages define, by name and by file, and the
    unit each file belongs to."""

    features: dict[str, Path] = field(default_factory=dict)
    by_file: dict[Path, str] = field(default_factory=dict)
    unit_of: dict[Path, str] = field(default_factory=dict)
    units: list[Unit] = field(default_factory=list)


def installed(folder: Path) -> bool:
    """A folder of installed third-party code, such as a virtual environment
    or ``bundle config path vendor/bundle``: never the tree's own."""
    return folder.name in ("vendor", "node_modules") or (folder / "pyvenv.cfg").is_file()


def _walk(tree: Path, skip: set[Path]):
    for path, dirs, files in os.walk(tree):
        here = Path(path)
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in TREE_SKIP
                         and not installed(here / d) and (here / d).resolve() not in skip)
        yield here, files


def _norm(path: Path) -> Path:
    return Path(os.path.normpath(path.resolve()))


def source_index(tree: Path, suffix: str, skip: set[Path] = frozenset()) -> Index:
    """The Ruby (``.rb``) or Python (``.py``) features of every gem or
    distribution under ``tree``, outside ``skip``."""
    tree = _norm(tree)
    skip = {_norm(p) for p in skip}
    index = Index()
    for here, files in _walk(tree, skip):
        if suffix == ".rb":
            gemspecs = sorted(f for f in files if f.endswith(".gemspec"))
            lib = here / "lib"
            if not gemspecs or not lib.is_dir():
                continue
            name = gemspecs[0][: -len(".gemspec")]
            tops = sorted({p.stem if p.is_file() else p.name for p in lib.iterdir()
                           if (p.is_dir() and not p.name.startswith(".")) or p.suffix == ".rb"})
            pairs = [(lib, top) for top in tops]
        else:
            if "pyproject.toml" not in files and "setup.py" not in files:
                continue
            root = here / "src" if (here / "src").is_dir() and not (here / "src/__init__.py").is_file() else here
            name = _python_name(here) or (here.name if here != tree else "")
            tops = sorted(p.stem if p.is_file() else p.name for p in root.iterdir()
                          if (p.is_dir() and (p / "__init__.py").is_file())
                          or (p.suffix == ".py" and p.name not in ("setup.py", "conftest.py")))
            pairs = [(root, top) for top in tops]
            # A src layout's test package sits beside src/, still importable.
            pairs += [(here, t) for t in sorted(PY_TEST_PACKAGES)
                      if root != here and (here / t / "__init__.py").is_file()]
        # One package per gem or distribution, or one per top-level name when
        # its lib/ or package root holds more than one.
        units = [t for t in tops if suffix == ".rb" or t not in PY_TEST_PACKAGES]
        for base, top in pairs:
            unit = None
            if top in units and len(units) == 1:
                relative = here.relative_to(tree).as_posix()
                unit = Unit(relative, tuple(dict.fromkeys(n for n in (relative, name, top) if n and n != ".")))
            elif top in units:
                folder = (base / top).relative_to(tree).as_posix()
                unit = Unit(folder, (folder, top))
            if unit is not None and all(u.folder != unit.folder for u in index.units):
                index.units.append(unit)
            entry = base / top
            found = sorted(entry.rglob(f"*{suffix}")) if entry.is_dir() else []
            found += [p for p in (base / f"{top}{suffix}",) if p.is_file()]
            for file in found:
                if any(part.startswith(".") for part in file.relative_to(base).parts):
                    continue
                file = _norm(file)
                parts = file.relative_to(_norm(base)).with_suffix("").parts
                if suffix == ".py":
                    parts = parts[:-1] if parts[-1] == "__init__" else parts
                    feature = ".".join(parts)
                else:
                    feature = "/".join(parts)
                index.features.setdefault(feature, file)
                index.by_file.setdefault(file, feature)
                if unit is not None:
                    index.unit_of.setdefault(file, unit.folder)
    return index


def _python_name(folder: Path) -> str | None:
    """The distribution name in a ``pyproject.toml``'s ``[project]`` table."""
    text = (folder / "pyproject.toml").read_text(encoding="utf-8", errors="replace") \
        if (folder / "pyproject.toml").is_file() else ""
    project = re.search(r"(?ms)^\[project\]\s*$(.*?)(?=^\[|\Z)", text)
    found = re.search(r"""(?m)^name\s*=\s*["']([^"']+)["']""", project[1]) if project else None
    return found[1] if found else None


def _without_ruby_docs(text: str) -> str:
    """Ruby source without ``=begin``/``=end`` blocks and what follows ``__END__``."""
    text = re.split(r"(?m)^__END__\s*$", text, maxsplit=1)[0]
    return re.sub(r"(?ms)^=begin\b.*?^=end\b[^\n]*", "", text)


def ruby_refs(file: Path, text: str) -> list[tuple[str, str | Path]]:
    """Each ``("name", feature)`` or ``("file", path)`` a Ruby file requires."""
    refs: list[tuple[str, str | Path]] = []
    for match in RUBY_REF.finditer(_without_ruby_docs(text)):
        if match["epath"]:
            base = file.parent if match["base"] == "__dir__" else file
            refs.append(("file", base / match["epath"]))
        elif match["kind"] == "require_relative":
            refs.append(("file", file.parent / match["path"]))
        else:
            refs.append(("name", match["path"].removesuffix(".rb")))
    return refs


def python_refs(file: Path, text: str) -> list[tuple[str, str | Path]]:
    """Each ``("name", dotted)`` or ``("file", path)`` a Python file imports,
    a ``from`` import naming its module and each name it imports from it, so
    a submodule counts. A file ``ast`` can't parse is read line by line."""
    refs: list[tuple[str, str | Path]] = []

    def relative(level: int, module: str, names: list[str]) -> None:
        base = file.parent
        for _ in range(level - 1):
            base = base.parent
        parts = [p for p in module.split(".") if p]
        # Each name, a submodule or else a name of its module: resolve
        # falls back to the module.
        refs.extend(("file", base.joinpath(*parts, name if name != "*" else "__init__"))
                    for name in names)

    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        for match in PY_IMPORT.finditer(text):
            refs += [("name", n.split()[0]) for n in match["names"].split(",") if n.strip()]
        for match in PY_FROM.finditer(text):
            names = [n.split()[0] for n in match["names"].split(",") if n.strip()]
            if match["dots"]:
                relative(len(match["dots"]), match["module"], names)
            else:
                refs += [("name", f"{match['module']}.{n}") for n in names]
        return refs
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            refs += [("name", alias.name) for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [alias.name for alias in node.names]
            if node.level:
                relative(node.level, node.module or "", names)
            else:
                refs += [("name", f"{node.module}.{n}") for n in names]
    return refs


SOURCE_REFS = {".rb": ruby_refs, ".py": python_refs}
RUBY_PYTHON_TEST = re.compile(r"(?:_spec\.rb|_test\.rb|(?:^|/)test_[^/]*\.(?:rb|py)|_test\.py|(?:^|/)conftest\.py)$")


def is_test_file(file: Path) -> bool:
    """A Ruby or Python test file: by its name, or in a ``spec``, ``test`` or ``tests`` folder."""
    return bool(RUBY_PYTHON_TEST.search(file.as_posix())) or bool(
        {"spec", "test", "tests"} & set(file.parts[:-1]))


def resolve(ref: tuple[str, str | Path], suffix: str, index: Index) -> str | None:
    """The feature of ``index`` that one ref names, or None."""
    kind, value = ref
    if kind == "file":
        path = _norm(Path(value))
        candidates = [path, path.with_name(path.name + suffix)]
        if suffix == ".py":
            # A Python ref names a submodule or a name of its module.
            candidates += [path / "__init__.py", path.parent.with_name(path.parent.name + suffix),
                           path.parent / "__init__.py"]
        return next((index.by_file[c] for c in candidates if c in index.by_file), None)
    if suffix == ".rb":
        return value if value in index.features else None
    parts = str(value).split(".")
    for end in range(len(parts), 0, -1):
        name = ".".join(parts[:end])
        if name in index.features:
            return name
    return None


def file_imports(file: Path, index: Index, text: str | None = None) -> set[str]:
    """The features of ``index`` a Ruby or Python ``file`` imports."""
    suffix = file.suffix
    text = file.read_text(encoding="utf-8", errors="replace") if text is None else text
    found = {resolve(ref, suffix, index) for ref in SOURCE_REFS[suffix](_norm(file), text)}
    found.discard(None)
    return found  # type: ignore[return-value]


# A moved source file with no reader fails, and new code with none is named,
# so no language is skipped in silence. Go names imports by module path;
# Ruby and Python by feature, through SOURCE_REFS above.
IMPORT_READERS = {".go": go_imports}
SOURCE_SUFFIXES = (".py", ".java", ".kt", ".ts", ".js", ".mjs", ".rs", ".php", ".cs", ".swift",
                   ".rb", ".c", ".cc", ".cpp", ".h", ".hpp", ".scala", ".ex", ".erl", ".abap")


@dataclass
class Row:
    line: int
    names: list[str]
    counts: list[int]


@dataclass
class Result:
    commits: set[str] = field(default_factory=set)
    files: list[str] = field(default_factory=list)
    imports: dict[str, list[str]] = field(default_factory=dict)
    removed: dict[str, str] = field(default_factory=dict)
    module: str | None = None
    rows: list[Row] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)


def prose_lines(text: str) -> list[tuple[int, str, str]]:
    """Each line outside code fences, with its number and nearest heading."""
    result, heading, fence = [], "", None
    for number, line in enumerate(text.splitlines(), start=1):
        stripped = line.lstrip()
        if fence:
            if re.fullmatch(rf"{re.escape(fence)}{{3,}}\s*", stripped):
                fence = None
            continue
        if opening := re.match(r"`{3,}|~{3,}", stripped):
            fence = opening[0][0]
            continue
        if heading_match := re.match(r"^#{2,}\s+(.+?)\s*$", line):
            heading = heading_match[1].lower()
        result.append((number, heading, line))
    return result


def tables(lines: list[tuple[int, str, str]], heading: str) -> list[list[tuple[int, list[str]]]]:
    """The tables under one heading, each as its header then its rows."""
    found: list[list[tuple[int, list[str]]]] = []
    previous = -1
    for number, name, line in lines:
        if name != heading or not line.lstrip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if not found or number != previous + 1:
            found.append([(number, cells)])
        elif not all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            found[-1].append((number, cells))
        previous = number
    return found


def is_path(span: str) -> bool:
    return bool(span) and " " not in span and not span.startswith("-")


def expand(span: str) -> list[str]:
    braces = re.search(r"\{([^{}]+)\}", span)
    if not braces:
        return [span]
    head, tail = span[: braces.start()], span[braces.end():]
    return [name for part in braces[1].split(",") for name in expand(head + part.strip() + tail)]


def moved_paths(lines: list[tuple[int, str, str]], result: Result) -> tuple[list[tuple[str, str]], set[str]]:
    """The (source, path) pairs the spec moves, the source ``legacy`` or
    ``wip``, and the paths its bullets leave out."""
    moved: list[tuple[str, str]] = []
    left_out: set[str] = set()
    for table in tables(lines, "component specs"):
        header = [cell.lower() for cell in table[0][1]]
        if "verdict" not in header or "reads" not in header:
            continue
        for _, cells in table[1:]:
            row = dict(zip(header, cells))
            if row.get("verdict", "").strip("`").lower() not in ("keep", "adapt"):
                continue
            for source, reads in (("legacy", LEGACY_READS), ("wip", WIP_READS)):
                for match in reads.finditer(row.get("reads", "")):
                    result.commits.add(match["commit"])
                    moved += [(source, s) for s in INLINE_CODE.findall(match["paths"]) if is_path(s)]
    for _, heading, line in lines:
        bullet = MOVES.match(line)
        if not bullet:
            continue
        text = bullet["text"]
        before, _, after = text.partition(" from ")
        source = "wip" if FROM_WIP.match("from " + after) else "legacy"
        moved += [(source, s) for s in INLINE_CODE.findall(before) if is_path(s)]
        if "leaving out" in text:
            segment = text.split("leaving out", 1)[1].split(";", 1)[0]
            left_out |= {s.rstrip("/") for s in INLINE_CODE.findall(segment) if is_path(s)}
    return list(dict.fromkeys(moved)), left_out


def removed_patterns(lines: list[tuple[int, str, str]]) -> list[tuple[str, str]]:
    """Each package pattern a ``remove`` row of the legacy surface table names."""
    found = []
    for heading in {name for _, name, _ in lines}:
        for table in tables(lines, heading):
            header = [cell.lower() for cell in table[0][1]]
            if "legacy surface" not in header or "category" not in header:
                continue
            for _, cells in table[1:]:
                row = dict(zip(header, cells))
                if row.get("category", "").strip("`").lower() != "remove":
                    continue
                row_id = row.get("id", "").strip("`") or "remove"
                found += [(s, row_id) for s in INLINE_CODE.findall(row.get("legacy surface", ""))]
    return found


def removes(pattern: str, path: str) -> bool:
    if pattern.endswith(".*"):
        return path == pattern[:-2]
    if pattern.endswith("*"):
        return path.startswith(pattern[:-1])
    return path == pattern


def import_rows(lines: list[tuple[int, str, str]], result: Result) -> None:
    found = tables(lines, "moved code")
    if not found:
        return
    for number, cells in found[0][1:]:
        spans = [s for s in INLINE_CODE.findall(cells[0]) if is_path(s)]
        if result.module is None and spans:
            result.module = spans[0].rstrip("/")
        # Other spans in the cell, such as a row ID, are not imports.
        spans = [s for s in spans if "/" in s or s == result.module]
        if not spans:
            continue
        names = []
        for span in spans:
            for name in expand(span):
                name = name.rstrip("/")
                if name.startswith(".../"):
                    name = f"{result.module}/{name[4:]}"
                elif (name != result.module and not name.startswith(result.module + "/")
                      and not name.startswith(WIP_DIR + "/") and "." not in name.split("/")[0]):
                    # A full path of another module, such as the WIP SDK's, stays
                    # whole, and so does a Ruby or Python WIP feature, wip/<feature>.
                    name = f"{result.module}/{name}"
                names.append(name)
        counts_match = COUNTS.match(cells[1] if len(cells) > 1 else "")
        counts = [int(n) for n in re.findall(r"\d+", counts_match[0])] if counts_match else []
        result.rows.append(Row(number, names, counts))


def module_of(folder: Path | None) -> str | None:
    """The module path of ``folder``'s own ``go.mod``, or None."""
    mod = folder / "go.mod" if folder is not None else None
    found = GO_MODULE.search(mod.read_text(encoding="utf-8", errors="replace")) if mod and mod.is_file() else None
    return found[1].strip('"') if found else None


def under(name: str, module: str | None) -> bool:
    return module is not None and (name == module or name.startswith(module + "/"))


def scan(spec: Path, legacy: Path, wip: Path | None = None) -> Result:
    """Every import that the legacy and WIP files ``spec`` moves make, by import path."""
    lines = prose_lines(spec.read_text(encoding="utf-8"))
    result = Result()
    moved, left_out = moved_paths(lines, result)
    import_rows(lines, result)
    patterns = removed_patterns(lines)
    wip_module = module_of(wip)
    files: list[tuple[Path, Path, str]] = []
    for source, path in moved:
        tree = wip if source == "wip" else legacy
        if tree is None:
            result.problems.append(f"{spec}: moves WIP `{path}`; pass --wip with the tracker's wip/ folder")
            continue
        target = tree / path.rstrip("/")
        if target.is_dir():
            files += [(tree, p, source) for p in sorted(p for p in target.rglob("*") if p.is_file())]
        elif target.is_file():
            files.append((tree, target, source))
        else:
            name = "WIP" if source == "wip" else "legacy"
            result.problems.append(f"{spec}: moves `{path}`, which the {name} tree lacks")
    indexes: dict[tuple[Path, str], Index] = {}
    for tree, file, source in dict.fromkeys(files):
        relative = file.relative_to(tree).as_posix()
        if relative in left_out or any(relative.startswith(p + "/") for p in left_out):
            continue
        reader = IMPORT_READERS.get(file.suffix)
        if reader is None and file.suffix not in SOURCE_REFS:
            if file.suffix in SOURCE_SUFFIXES:
                result.problems.append(
                    f"{spec}: moves `{relative}`, and the check reads no {file.suffix} imports; "
                    "add a reader to IMPORT_READERS in check_moved_imports.py")
            continue
        shown = f"{WIP_DIR}/{relative}" if source == "wip" else relative
        result.files.append(shown)
        if reader is None:
            # A Ruby or Python import names a feature of its own tree: the
            # table writes it under the legacy module's name, or under wip/.
            key = (tree, file.suffix)
            if key not in indexes:
                indexes[key] = source_index(tree, file.suffix)
            prefix = WIP_DIR if source == "wip" else result.module
            found = [(f"{prefix}/{f}" if prefix else f, f, True)
                     for f in sorted(file_imports(file, indexes[key]))]
        else:
            found = [(n, n, False) for n in reader(file.read_text(encoding="utf-8", errors="replace"))]
        for name, feature, own in found:
            row_id = next((row_id for p, row_id in patterns
                           if removes(p, name) or removes(p, feature)), None)
            legacy_import = own or under(name, result.module) or under(name, wip_module)
            if row_id is None and not legacy_import:
                continue
            if row_id is not None:
                result.removed[name] = row_id
            result.imports.setdefault(name, []).append(shown)
    if result.files and result.module is None:
        result.problems.append(f"{spec}: moves legacy code and has no `### Moved code` import table")
    return result


def report(spec: Path, result: Result) -> list[str]:
    """The printed lines for one spec; ``result.problems`` gains each failure."""
    if not result.files:
        return [f"{spec}: moves no legacy code"]
    commits = ", ".join(sorted(result.commits)) or "none cited"
    out = [
        f"{spec}: {len(result.files)} moved files read, legacy commit {commits}, "
        f"module {result.module or 'unknown'}",
        "| Import | Files | Table | Result |",
        "| --- | --- | --- | --- |",
    ]
    stated: dict[str, tuple[Row, int | None]] = {}
    for row in result.rows:
        for index, name in enumerate(row.names):
            count = row.counts[index] if len(row.counts) == len(row.names) else None
            stated.setdefault(name, (row, count))
    module = result.module or ""
    for name in sorted(set(result.imports) | set(stated)):
        files = result.imports.get(name, [])
        short = "..." + name[len(module):] if module and name.startswith(module + "/") else name
        if name in result.removed:
            short += f" (removed, {result.removed[name]})"
        if name not in stated:
            verdict = "unhandled: " + ", ".join(files)
            result.problems.append(f"{spec}: `{name}` has no row in the `### Moved code` table")
            out.append(f"| `{short}` | {len(files)} | none | {verdict} |")
            continue
        row, count = stated[name]
        if count is None:
            verdict, table = "handled, no count", "-"
        elif count == len(files):
            verdict, table = "match", str(count)
        else:
            verdict, table = "differs", str(count)
            result.problems.append(
                f"{spec}:{row.line}: `{name}`: the table says {count}, the scan finds "
                f"{len(files)} moved files"
            )
        out.append(f"| `{short}` | {len(files)} | {table} | {verdict} |")
    return out


GO_MODULE = re.compile(r"^module\s+(\S+)", re.M)
GO_PACKAGE = re.compile(r'package [A-Za-z_][A-Za-z0-9_]*(?P<comment>[ \t]*// import "(?P<path>[^"]+)")?\r?\n?')
# One import spec on its own line, in a block or after ``import``: what
# comes before the quoted path, the path, and what comes after it.
GO_IMPORT_LINE = re.compile(r'^(?P<head>\s*(?:import\s+)?(?:[\w.]+\s+)?)"(?P<path>[^"]+)"(?P<tail>.*)$', re.S)


@dataclass
class Move:
    path: str
    legacy: str | None
    pure: bool
    why: str
    lines: int


def moved_files(specs: list[Path], legacy: Path, wip: Path | None = None
                ) -> tuple[dict[str, list[str]], dict[str, str], list[str]]:
    """(the legacy and WIP files the specs move, by file name, each as its
    tracker path, ``wip/<path>`` for a WIP file; the import renames from the
    ``### Moved code`` tables; the modules a moved file may rewrite)."""
    by_name: dict[str, list[str]] = {}
    renames: dict[str, str] = {}
    modules = [m for m in (module_of(wip),) if m]
    for spec in specs:
        lines = prose_lines(spec.read_text(encoding="utf-8"))
        result = Result()
        paths, left_out = moved_paths(lines, result)
        import_rows(lines, result)
        if result.module and result.module not in modules:
            modules.append(result.module)
        for source, moved in paths:
            tree = wip if source == "wip" else legacy
            if tree is None:
                continue
            target = tree / moved.rstrip("/")
            files = sorted(p for p in target.rglob("*") if p.is_file()) if target.is_dir() else (
                [target] if target.is_file() else [])
            for file in files:
                relative = file.relative_to(tree).as_posix()
                if relative in left_out or any(relative.startswith(p + "/") for p in left_out):
                    continue
                shown = f"{WIP_DIR}/{relative}" if source == "wip" else relative
                by_name.setdefault(file.name, [])
                if shown not in by_name[file.name]:
                    by_name[file.name].append(shown)
        found = tables(lines, "moved code")
        for number, cells in (found[0][1:] if found else []):
            row = next((r for r in result.rows if r.line == number), None)
            targets = INLINE_CODE.findall(cells[2]) if len(cells) > 2 else []
            if row and len(targets) == len(row.names) and all(is_path(t) for t in targets):
                renames.update(zip(row.names, (t.rstrip("/") for t in targets)))
    return by_name, renames, modules


def new_import(old: str, modules: list[str], new_module: str | None, renames: dict[str, str]) -> str | None:
    """The one import path a moved file may now name in place of ``old``:
    its row's new path, or the same path under the new module for an
    import of the legacy or WIP module."""
    if old in renames and new_module:
        target = renames[old]
        return target if "." in target.split("/")[0] else f"{new_module}/{target}"
    for module in sorted(modules, key=len, reverse=True):
        if new_module and under(old, module):
            return new_module + old[len(module):]
    return None


def _comments(line: str, inside: bool) -> tuple[bool, bool]:
    """(inside a ``/* */`` comment after ``line``, whether ``line`` holds
    code outside comments), given whether it starts inside one."""
    index, code = 0, False
    while index < len(line):
        if inside:
            end = line.find("*/", index)
            if end < 0:
                return True, code
            inside, index = False, end + 2
        elif line.startswith("//", index):
            break
        elif line.startswith("/*", index):
            inside, index = True, index + 2
        else:
            code = code or not line[index].isspace()
            index += 1
    return inside, code


def package_clause(lines: list[str]) -> int | None:
    """The index of the Go file's package clause: its first line with code
    outside comments, when it starts outside a comment and is ``package
    <name>`` alone, or with its canonical ``// import`` comment; else None."""
    inside = False
    for index, line in enumerate(lines):
        after, code = _comments(line.lstrip("\ufeff") if index == 0 else line, inside)
        if code:
            return index if not inside and GO_PACKAGE.fullmatch(line.lstrip("\ufeff")) else None
        inside = after
    return None


def import_lines(lines: list[str], clause: int) -> set[int]:
    """The indexes of the lines that hold one Go import spec: in the import
    section, from the package clause to the first other top-level line."""
    found: set[int] = set()
    block = inside = False
    for index in range(clause + 1, len(lines)):
        line = lines[index]
        stripped = line.strip()
        if block:
            starts_inside = inside
            inside, code = _comments(line, inside)
            if starts_inside or "/*" in line or not code:
                block = block and not stripped.endswith(")")
                continue
            if stripped.endswith(")"):
                block = False
                if stripped == ")":
                    continue
                line = line.rstrip().removesuffix(")") + "\n"
            if GO_IMPORT_LINE.match(line) and not line.startswith("import"):
                found.add(index)
            continue
        if not stripped or stripped.startswith("//"):
            continue
        if re.fullmatch(r"import\s*\(\s*", stripped):
            block = True
        elif line.startswith("import ") and GO_IMPORT_LINE.match(line):
            found.add(index)
        else:
            break
    return found


def compare(old: str, new: str, go: bool, modules: list[str], new_module: str | None,
            renames: dict[str, str]) -> str | None:
    """None when ``new`` is ``old`` but for the rewrites a pure move allows,
    else the first difference."""
    if old == new:
        return None
    if not go:
        return "the bytes differ, and only a Go file may rewrite its imports"
    before, after = old.splitlines(keepends=True), new.splitlines(keepends=True)
    if len(before) != len(after):
        return f"{len(after) - len(before):+d} lines against the legacy file"
    clause = package_clause(before)
    imports = import_lines(before, clause) if clause is not None else set()
    for number, (a, b) in enumerate(zip(before, after), start=1):
        if a == b:
            continue
        # Only the package clause itself may take a new name, and its
        # canonical import comment only the allowed path.
        x, y = GO_PACKAGE.fullmatch(a.lstrip("\ufeff")), GO_PACKAGE.fullmatch(b.lstrip("\ufeff"))
        if (number - 1 == clause and x and y and a.endswith("\n") == b.endswith("\n")
                and a.startswith("\ufeff") == b.startswith("\ufeff")
                and (x["comment"] or "").replace(x["path"] or "", "") == (y["comment"] or "").replace(y["path"] or "", "")
                and (x["path"] == y["path"] or (
                    x["path"] and y["path"]
                    and new_import(x["path"], modules, new_module, renames) == y["path"]))):
            continue
        x, y = GO_IMPORT_LINE.match(a), GO_IMPORT_LINE.match(b)
        if (number - 1 in imports and x and y and x["head"] == y["head"] and x["tail"] == y["tail"]
                and new_import(x["path"], modules, new_module, renames) == y["path"]):
            continue
        return f"line {number} differs"
    return None


def pure_moves(root: Path, legacy: Path, specs: list[Path], added: dict[str, int],
               wip: Path | None = None, read=None) -> list[Move]:
    """Each file ``added`` names (its path and added lines), a pure move of
    the legacy or WIP file a spec moves or a file for review. ``read``, when
    given, returns a path's bytes, such as at HEAD."""
    by_name, renames, modules = moved_files(specs, legacy, wip)
    new_module = module_of(root)
    moves = []
    for path, lines in sorted(added.items()):
        if path.split("/")[0] in ("legacy", WIP_DIR):
            continue
        file = root / path
        candidates = by_name.get(Path(path).name, [])
        if not candidates:
            moves.append(Move(path, None, False, "no spec moves a legacy or WIP file of this name", lines))
            continue
        new = (read(path) if read else file.read_bytes()).decode("utf-8", errors="surrogateescape")
        first_why = None
        for candidate in candidates:
            source = wip / candidate[len(WIP_DIR) + 1:] if wip and candidate.startswith(WIP_DIR + "/") \
                else legacy / candidate
            old = source.read_bytes().decode("utf-8", errors="surrogateescape")
            why = compare(old, new, file.suffix == ".go", modules, new_module, renames)
            if why is None:
                moves.append(Move(path, candidate, True, "", lines))
                break
            first_why = first_why or why
        else:
            moves.append(Move(path, candidates[0], False, first_why or "", lines))
    return moves


def move_report(moves: list[Move]) -> list[str]:
    out = ["| File | Legacy | Result |", "| --- | --- | --- |"]
    for move in moves:
        legacy = f"`{move.legacy}`" if move.legacy else "-"
        out.append(f"| `{move.path}` | {legacy} | {'pure move' if move.pure else 'review: ' + move.why} |")
    pure = [m for m in moves if m.pure]
    out.append(f"{len(pure)} added files, {sum(m.lines for m in pure)} lines, are pure moves the review "
               f"skips; it reads the other {len(moves) - len(pure)} added files and every changed one.")
    return out


def git_added(root: Path, base: str) -> dict[str, int]:
    """Each file the PR adds since its merge base with ``base``, with its added lines."""
    out = subprocess.run(["git", "-C", str(root), "diff", "--numstat", "-z", "--no-renames",
                          "--diff-filter=A", f"{base}...HEAD"],
                         capture_output=True, text=True, check=True).stdout
    added = {}
    for record in out.split("\0"):
        if record.count("\t") < 2:
            continue
        count, _, path = record.split("\t", 2)
        added[path] = int(count) if count.isdigit() else 0
    return added


def go_modules(folder: Path, skip: set[Path]) -> list[str]:
    """The module path of every ``go.mod`` under ``folder``, outside ``skip``."""
    found = []
    for path, dirs, files in os.walk(folder):
        here = Path(path)
        dirs[:] = [d for d in dirs if here / d not in skip and not d.startswith(".")]
        if "go.mod" in files:
            match = GO_MODULE.search((here / "go.mod").read_text(encoding="utf-8", errors="replace"))
            if match:
                found.append(match[1].strip('"'))
    return found


def _tree_imports(file: Path, root: Path, trees: list[tuple[str, Path]], index) -> list[str]:
    """Each import a new Ruby or Python file makes of a legacy or WIP feature,
    or of a file under legacy/ or wip/. A feature the new code's own packages
    also define is the new code's, as for a Go module that keeps the legacy
    path."""
    found: list[str] = []
    text = file.read_text(encoding="utf-8", errors="replace")
    new = index("new", root)
    for ref in SOURCE_REFS[file.suffix](_norm(file), text):
        own = resolve(ref, file.suffix, new)
        for label, tree in trees:
            feature = resolve(ref, file.suffix, index(label, tree))
            # The longer feature owns a Python import, as the longer module
            # path owns a Go one: new code that keeps the `botocore` package
            # still may not import legacy `botocore.awsrequest`. A legacy
            # test package, such as `tests`, shares its name with the new
            # code's own and never counts.
            if feature is not None and (
                    (own is not None and len(feature) <= len(own))
                    or (file.suffix == ".py" and feature.split(".")[0] in PY_TEST_PACKAGES)):
                feature = None
            if feature is None and own is None and ref[0] == "file":
                path = _norm(Path(ref[1]))
                if path.is_relative_to(_norm(tree)):
                    feature = f"{label}/{path.relative_to(_norm(tree)).as_posix()}"
            if feature is not None:
                sdk = "WIP SDK" if label == WIP_DIR else "legacy SDK"
                found.append(f"{file.relative_to(root).as_posix()}: imports `{feature}` from the "
                             f"{sdk}; new code never imports {label}/")
                break
    return sorted(set(found))


def legacy_imports(root: Path, legacy: Path, allow: list[Path],
                   wip: Path | None = None) -> tuple[int, list[str]]:
    """(files read, problems): each import that new code outside ``legacy``,
    ``wip`` and the ``allow`` folders makes of a legacy or WIP module. A
    path under both a reference module and a new one, such as
    ``<legacy>/v3/x`` for the new module ``<legacy>/v3``, belongs to the
    longer one."""
    root, legacy = root.resolve(), legacy.resolve()
    trees = [("legacy", legacy)] + ([(WIP_DIR, wip.resolve())] if wip is not None else [])
    skip = {tree for _, tree in trees} | {folder.resolve() for folder in allow}
    owners: list[tuple[str, str | None]] = [
        (name, label) for label, tree in trees for name in go_modules(tree, set())]
    owners += [(name, None) for name in go_modules(root, skip)]
    # The longer path owns an import; on a tie, as when the new module keeps
    # the legacy path, the new module does, since the root build resolves it.
    owners.sort(key=lambda owner: (len(owner[0]), owner[1] is None), reverse=True)
    count, problems = 0, []
    unread: dict[str, int] = {}
    indexes: dict[tuple[str, str], Index] = {}

    def index(label: str, tree: Path, suffix: str) -> Index:
        if (label, suffix) not in indexes:
            indexes[label, suffix] = source_index(tree, suffix, skip if label == "new" else set())
        return indexes[label, suffix]

    for path, dirs, files in os.walk(root):
        here = Path(path)
        dirs[:] = sorted(d for d in dirs if here / d not in skip and not d.startswith(".")
                         and not installed(here / d))
        for name in sorted(files):
            suffix = Path(name).suffix
            reader = IMPORT_READERS.get(suffix)
            if reader is None and suffix in SOURCE_REFS:
                file = here / name
                count += 1
                problems += _tree_imports(file, root, trees, lambda label, tree: index(label, tree, suffix))
                continue
            if reader is None:
                if suffix in SOURCE_SUFFIXES:
                    unread[suffix] = unread.get(suffix, 0) + 1
                continue
            file = here / name
            count += 1
            for imported in sorted(reader(file.read_text(encoding="utf-8", errors="replace"))):
                owner = next((o for o in owners if imported == o[0] or imported.startswith(o[0] + "/")), None)
                if owner is not None and owner[1]:
                    sdk = "WIP SDK" if owner[1] == WIP_DIR else "legacy SDK"
                    problems.append(
                        f"{file.relative_to(root).as_posix()}: imports `{imported}` from the "
                        f"{sdk}; new code never imports {owner[1]}/"
                    )
    for suffix, n in sorted(unread.items()):
        print(f"note: {n} new {suffix} file(s) not read for legacy imports: IMPORT_READERS has no "
              f"{suffix} reader, so the review checks their imports", file=sys.stderr)
    return count, problems


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("specs", nargs="*", type=Path)
    parser.add_argument("--specs", dest="specs_dir", type=Path)
    parser.add_argument("--legacy", type=Path, required=True)
    parser.add_argument("--root", type=Path, help="also fail new code under ROOT that imports the legacy SDK")
    parser.add_argument("--allow", type=Path, action="append", default=[],
                        help="a folder under ROOT, or a pattern such as **/legacydiff, that may import the "
                        "legacy SDK, such as the wire differential's module")
    parser.add_argument("--wip", type=Path, help="the tracker's wip/ folder, the WIP SDK at its commit")
    parser.add_argument("--moves", metavar="BASE",
                        help="print which files added since BASE are pure moves the review skips")
    args = parser.parse_args(argv)
    paths = list(args.specs)
    if args.specs_dir is not None:
        paths += sorted(args.specs_dir.rglob("sdk-rewrite/*.md"))
    if not args.legacy.is_dir():
        print(f"{args.legacy}: no legacy checkout", file=sys.stderr)
        return 2
    if args.moves is not None:
        root = args.root or Path(".")
        added = git_added(root, args.moves)
        read = lambda path: subprocess.run(  # noqa: E731  the PR's head, never the working tree
            ["git", "-C", str(root), "show", f"HEAD:{path}"], capture_output=True, check=True).stdout
        for line in move_report(pure_moves(root, args.legacy, paths, added, args.wip, read=read)):
            print(line)
        return 0
    problems: list[str] = []
    for path in paths:
        result = scan(path, args.legacy, args.wip)
        for line in report(path, result):
            print(line)
        problems += result.problems
    if args.root is not None:
        # A pattern such as **/legacydiff allows each folder it matches.
        allow = [match for folder in args.allow
                 for match in (sorted(args.root.glob(str(folder))) if "*" in str(folder)
                               else [folder if folder.is_absolute() else args.root / folder])]
        count, found = legacy_imports(args.root, args.legacy, allow, args.wip)
        print(f"{count} new source files read for legacy imports")
        problems += found
    for problem in problems:
        print(problem)
    if problems:
        print(f"{len(problems)} problem(s) in moved code.", file=sys.stderr)
        return 1
    print(f"Moved code passes in {len(paths)} spec(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
