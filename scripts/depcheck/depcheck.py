#!/usr/bin/env python3
"""The dependency check: every import between packages against the levels table.

Usage: depcheck.py [--root DIR] [--spec FILE]

It reads the `## Levels` table of the architecture spec, FILE, by default
the one *-architecture.md under DIR/specs with a `## Levels` heading, DIR
being the checkout's top. For each package folder packages/smithy-<name>/ with a src/
folder, the package is smithy.<name> with the hyphens dropped. Its rules
file, scripts/depcheck/rules/smithy-<name>.txt, may name more imports, one
per line, and "tests: <package>" lines that only its tests may import.

A require of smithy.<x>, or of a module under it, from a file under src/
must name its own package, a package its `Imports` cell names, or a plain
line of its rules file. One from a file under tests/ may also name a
"tests:" line. Files under tests/fixtures/ are data, not imports. Every
import of a file under src/ must also keep the side rule: a client package
never imports a server package, a server package never imports a client
package, a shared package imports only shared ones, and only a mock package
imports a mock package or both sides. Tests may import across sides, as
applications do, and so may an interim import the rules file lists until a
task moves the code that makes it.

The minimum install is every package the generated test clients,
services/slice and services/awsslice, reach through the Imports cells. It
may hold no generator, smithy.codegen or smithy.clientgen, and the sources
of its packages may require only smithy.* and nupp.* modules: zero
third-party modules.

It prints one line per failure and exits 1 on any, and 0 with a count
otherwise.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REQUIRE = re.compile(r'require\(\s*"(smithy\.[a-z0-9]+)(?:\.[A-Za-z0-9_.]*)?"\s*\)')
ROW = re.compile(r"^\|\s*`([^`]+)`(?:\s*\(internal\))?\s*\|\s*([0-9]+)\s*\|[^|]*\|\s*([a-z]+)\s*\|\s*(.*?)\s*\|\s*$")
NAME = re.compile(r"`([^`]+)`")
ANY_REQUIRE = re.compile(r'require\(\s*"([^"]+)"\s*\)')
# The minimum install: what the generated test clients import, through the
# Imports cells. It holds no generator, and its sources import nothing but
# SDK packages and the Nupp standard library.
MINIMUM_ROOTS = ("services/slice", "services/awsslice")
GENERATORS = ("smithy.codegen", "smithy.clientgen")
STANDARD = ("smithy.", "nupp.")


def levels(spec: Path) -> dict[str, tuple[str, set[str]]]:
    """Returns each package's side and Imports cell from `## Levels`."""
    table: dict[str, tuple[str, set[str]]] = {}
    inside = False
    for line in spec.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            inside = line.strip() == "## Levels"
            continue
        if not inside:
            continue
        match = ROW.match(line)
        if match is None:
            continue
        name, _, side, imports = match.groups()
        table[name] = (side, set(NAME.findall(imports)))
    return table


def rules(root: Path, directory: str) -> tuple[set[str], set[str]]:
    """Returns the extra source imports and the test-only imports of a rules file."""
    path = root / "scripts" / "depcheck" / "rules" / f"{directory}.txt"
    plain: set[str] = set()
    tests: set[str] = set()
    if not path.exists():
        return plain, tests
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if line.startswith("tests:"):
            tests.update(part.strip() for part in line[len("tests:"):].split(",") if part.strip())
        else:
            plain.add(line)
    return plain, tests


def side_ok(importer: str, imported: str) -> bool:
    if importer == "mock":
        return True
    if imported == "mock":
        return False
    if importer == "shared":
        return imported == "shared"
    if importer == "client":
        return imported != "server"
    if importer == "server":
        return imported != "client"
    return False


def check(root: Path, spec: Path) -> list[str]:
    table = levels(spec)
    problems: list[str] = []
    if not table:
        return [f"{spec}: no `## Levels` rows found"]
    packages = root / "packages"
    for folder in sorted(packages.glob("smithy-*")):
        if not (folder / "src").is_dir():
            continue
        name = "smithy." + folder.name[len("smithy-"):].replace("-", "")
        if name not in table:
            problems.append(f"{folder.name}: {name} has no `## Levels` row")
            continue
        side, imports = table[name]
        plain, tests = rules(root, folder.name)
        for part, allowed in (("src", imports | plain), ("tests", imports | plain | tests)):
            base = folder / part
            if not base.is_dir():
                continue
            for path in sorted(base.rglob("*.nupp")):
                if part == "tests" and "fixtures" in path.relative_to(base).parts:
                    continue
                text = path.read_text(encoding="utf-8")
                for imported in sorted(set(REQUIRE.findall(text))):
                    if imported == name:
                        continue
                    where = path.relative_to(root)
                    if imported not in allowed:
                        problems.append(f"{where}: {name} imports {imported}, which its `## Levels` row and rules file don't name")
                        continue
                    other = table.get(imported)
                    if part == "src" and imported not in plain and other is not None and not side_ok(side, other[0]):
                        problems.append(f"{where}: {name} ({side}) imports {imported} ({other[0]}), which the side rule forbids")
    problems.extend(minimum_install(root, table))
    return problems


def minimum_install(root: Path, table: dict[str, tuple[str, set[str]]]) -> list[str]:
    """The minimum install holds no generator, and each of its packages'
    sources imports only SDK packages and the Nupp standard library."""
    problems: list[str] = []
    via: dict[str, str] = {}
    queue = [name for name in MINIMUM_ROOTS if name in table]
    for name in queue:
        via.setdefault(name, name)
    while queue:
        name = queue.pop(0)
        for imported in sorted(table[name][1]):
            if imported in table and imported not in via:
                via[imported] = name
                queue.append(imported)
    for name in GENERATORS:
        if name in via:
            problems.append(f"the minimum install holds the generator {name}, which {via[name]} imports")
    for name in sorted(via):
        if not name.startswith("smithy."):
            continue
        src = root / "packages" / ("smithy-" + name[len("smithy."):]) / "src"
        if not src.is_dir():
            continue
        for path in sorted(src.rglob("*.nupp")):
            for imported in sorted(set(ANY_REQUIRE.findall(path.read_text(encoding="utf-8")))):
                if not imported.startswith(STANDARD):
                    problems.append(f"{path.relative_to(root)}: {name} is in the minimum install and imports the third-party module {imported}")
    return problems


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=".")
    parser.add_argument("--spec", default=None)
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    if args.spec:
        spec = Path(args.spec)
    else:
        found = [path for path in sorted((root / "specs").rglob("*-architecture.md"))
                 if "\n## Levels\n" in path.read_text(encoding="utf-8")]
        if len(found) != 1:
            print(f"depcheck: {len(found)} architecture specs under {root / 'specs'} have a `## Levels` table; pass --spec")
            return 1
        spec = found[0]
    problems = check(root, spec)
    for problem in problems:
        print(problem)
    if problems:
        print(f"depcheck: {len(problems)} problem(s)")
        return 1
    print("depcheck: every import keeps the levels table and the side rule")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
