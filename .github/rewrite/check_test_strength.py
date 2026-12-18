#!/usr/bin/env python3
"""Fail a new test that already passes on the PR's base.

Usage: check_test_strength.py CHECK_JSON --base REF

A test that passes without the change proves nothing about it. The check
finds each test the PR adds, checks out BASE in a scratch worktree, copies
the head's version of each test file with a new test into it, and runs
each new test there alone. A test that passes on the base fails the
check, unless the line above it says ``base-passes: <why>``, such as a test
that pins behavior the PR must keep; those are listed. A test that fails
or doesn't build on the base passes.

The ``"strength"`` block of ``check.json``'s ``"author"`` block:

    "strength": {
      "names": "<a regular expression whose group 1 names a test in a line>",
      "run": "<runs one test in the scratch tree: {test} and {dir} are filled in>",
      "cap_seconds": 120
    }

``names`` defaults by language for Go (``func TestX(t *testing.T)``), Ruby
(Minitest ``def test_x`` and ``test "x y" do``, run as ``test_x_y``, and
RSpec ``it "x"``, by its description; an example with no fixed name, such
as ``it { ... }``, makes the check ``not-run``) and
Python (``def test_x(``). A changed test file in another language with no
``names`` makes the check ``not-run``, naming the file. The whole check stops at ``cap_seconds``, 120 at
most, and lists each test it did not reach. With no ``run`` the check is
``not-run``, which the review covers.

Uses only the Python standard library.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Callable

# A sibling import writes no __pycache__ into the checkout.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_pr  # noqa: E402

MAX_CAP = 120
NAMES = {
    ".go": r"^func (Test\w+)\(\w+ \*testing\.T\)",
    # pytest and unittest: a test function or a method of a test class; a
    # pytest.mark.parametrize case runs under its function's name.
    ".py": r"^\s*(?:async\s+)?def (test\w*)\(",
    # Minitest's ``def test_x`` and ``test "x" do``, and RSpec's ``it "x"`` and
    # ``specify "x"``. An RSpec ``describe`` or ``context`` is a group, not a
    # test: its examples are the tests.
    # Minitest's ``test "x y"`` runs as ``test_x_y``, the name ``-n`` selects;
    # RSpec's description is what ``-e`` matches. An interpolated one has no
    # fixed name.
    ".rb": r"""^\s*(?:def |(?:it|specify|test)\s*\(?\s*["'])((?<=def )test_\w+[?!]?|(?<=["'])[^"'#]+(?=["']))""",
}
DECLARED = re.compile(r"""^\s*test\s*\(?\s*["']""")
# A Ruby example the name pattern can't name, such as ``it { ... }`` or an
# interpolated description: its file is ``not-run``, never skipped in silence.
UNNAMED = {".rb": re.compile(r"""^\s*(?:it|specify|example|test)\b\s*(?:\{|do\b|\(?\s*["'])""")}


def test_name(path: str, line: str, match: re.Match[str], names: str | None = None) -> str:
    """The name a runner selects the test by; a configured pattern's group 1 as it is."""
    if names is None and Path(path).suffix == ".rb" and DECLARED.match(line):
        return "test_" + re.sub(r"\s+", "_", match[1])
    return match[1]
EXEMPT = "base-passes:"

Run = Callable[[str, Path, float], int | None]


def shell(command: str, cwd: Path, timeout: float) -> int | None:
    return check_pr.run_bounded(command, timeout, cwd)[0]


def unread(changes: list[check_pr.Change], names: str | None) -> list[str]:
    """Changed test files with no test name pattern for their language."""
    return sorted(c.new for c in changes if c.new and check_pr.TEST_FILE.search(c.new)
                  and not names and Path(c.new).suffix not in NAMES)


def unnamed(changes: list[check_pr.Change], names: str | None) -> list[str]:
    """``file:line`` of each added Ruby example the built-in pattern can't name."""
    if names:
        return []
    found = []
    for change in changes:
        path = change.new or ""
        nameless = UNNAMED.get(Path(path).suffix)
        if not nameless or not check_pr.TEST_FILE.search(path):
            continue
        found += [f"{path}:{number}" for number, line in change.added
                  if nameless.match(line) and not re.search(NAMES[Path(path).suffix], line)]
    return found


def new_tests(changes: list[check_pr.Change], head: Callable[[str], str | None],
              names: str | None) -> tuple[list[tuple[str, str]], list[tuple[str, str, str]]]:
    """(file, test) for each added test, and (file, test, why) for each exempt one."""
    removed: set[str] = set()
    for change in changes:
        pattern = names or NAMES.get(Path(change.old or "").suffix)
        if change.old and pattern and check_pr.TEST_FILE.search(change.old):
            removed |= {test_name(change.old, line, m, names) for _, line in change.removed
                        if (m := re.search(pattern, line))}
    found, exempt = [], []
    for change in changes:
        path = change.new
        pattern = names or NAMES.get(Path(path or "").suffix)
        if not path or not pattern or not check_pr.TEST_FILE.search(path):
            continue
        lines = (head(path) or "").splitlines()
        for number, line in change.added:
            match = re.search(pattern, line)
            if not match or test_name(path, line, match, names) in removed:
                continue
            name = test_name(path, line, match, names)
            above = lines[number - 2] if number >= 2 and len(lines) >= number - 1 else ""
            if EXEMPT in above:
                exempt.append((path, name, above.split(EXEMPT, 1)[1].strip()))
            else:
                found.append((path, name))
    return found, exempt


# shortcut: a test file that doesn't build on the base fails every new test
# in it there, so a test that passes on the base beside one that needs new
# code goes unseen; tell a build failure from a test failure per language
# when a rewrite needs that.
def run_strength(tests: list[tuple[str, str]], template: str, scratch: Path, run: Run,
                 cap: float, clock: Callable[[], float] = time.monotonic) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {"fails_on_base": [], "passes_on_base": [], "not_reached": [],
                                    "cut": []}
    started = clock()
    for path, test in tests:
        left = cap - (clock() - started)
        name = f"{path}:{test}"
        if left <= 0:
            result["not_reached"].append(name)
            continue
        directory = str(Path(path).parent) or "."
        code = run(template.replace("{test}", test).replace("{dir}", directory), scratch, left)
        key = "cut" if code is None else "passes_on_base" if code == 0 else "fails_on_base"
        result[key].append(name)
    return result


class Scratch:
    """BASE checked out beside the repository, with the head's test files."""

    def __init__(self, root: Path, base: str, files: list[str]) -> None:
        self.root, self.base, self.files = root, base, files
        self.path = Path(tempfile.mkdtemp(prefix="test-strength-")) / "base"

    def __enter__(self) -> Path:
        subprocess.run(["git", "-C", str(self.root), "worktree", "add", "--detach", "--quiet",
                        str(self.path), self.base], check=True, capture_output=True)
        for file in self.files:
            target = self.path / file
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(self.root / file, target)
        return self.path

    def __exit__(self, *exc: Any) -> None:
        subprocess.run(["git", "-C", str(self.root), "worktree", "remove", "--force",
                        str(self.path)], capture_output=True)
        shutil.rmtree(self.path.parent, ignore_errors=True)


def main(argv: list[str], root: Path | None = None, git: check_pr.Git | None = None,
         run: Run = shell, scratch: Callable[[Path, str, list[str]], Any] = Scratch,
         clock: Callable[[], float] = time.monotonic) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("check_json")
    parser.add_argument("--base", required=True)
    parser.add_argument("--out")
    args = parser.parse_args(argv)
    root = root or Path.cwd()
    git = git or check_pr.run_git(root)
    try:
        config = (json.loads((root / args.check_json).read_text(encoding="utf-8"))
                  .get("author") or {}).get("strength") or {}
        diff = git("diff", "-U0", "-M", "--no-color", "--no-ext-diff", args.base)
    except (OSError, ValueError, RuntimeError) as error:
        print(f"check_test_strength: {error}", file=sys.stderr)
        return 2
    changes = [c for c in check_pr.parse_diff(diff)
               if not check_pr.excluded(c.new, check_pr.DEFAULT_EXCLUDE)]

    def head(path: str) -> str | None:
        try:
            return (root / path).read_text(encoding="utf-8", errors="replace")
        except OSError:
            return None

    tests, exempt = new_tests(changes, head, config.get("names"))
    skipped = unread(changes, config.get("names"))
    out: dict[str, Any] = {"leg": "strength", "status": "pass", "exempt": [
        {"test": f"{p}:{t}", "why": w} for p, t, w in exempt], "unread": skipped}
    nameless = unnamed(changes, config.get("names"))
    out["unnamed"] = nameless
    for path in skipped:
        print(f"not run: {path} has no test name pattern; set 'names' in the strength block")
    for where in nameless:
        print(f"not run: {where} adds a test with no fixed name; give it one, or set 'names' "
              "in the strength block")
    for path, test, why in exempt:
        print(f"exempt {path}:{test}: {why}")
    if not tests:
        print(f"No new test to check ({len(exempt)} exempt).")
    elif not config.get("run"):
        out["status"] = "not-run"
        print(f"not run: {len(tests)} new test(s); set 'run' in the strength block of check.json")
    else:
        cap = min(float(config.get("cap_seconds", MAX_CAP)), MAX_CAP)
        started = clock()
        with scratch(root, args.base, sorted({p for p, _ in tests})) as tree:
            out.update(run_strength(tests, config["run"], tree, run, cap, clock))
        for name in out["passes_on_base"]:
            print(f"{name}: passes on the base, so it can't catch the bug it is for; make it "
                  f"fail without the change, or put '{EXEMPT} <why>' on the line above it")
        for name in out["cut"] + out["not_reached"]:
            print(f"not checked in the {cap:.0f}s cap: {name}")
        if out["passes_on_base"]:
            out["status"] = "fail"
        print(f"{len(out['fails_on_base'])} of {len(tests)} new test(s) fail on the base "
              f"({clock() - started:.1f}s).")
    if (skipped or nameless) and out["status"] == "pass":
        out["status"] = "not-run"
    if args.out:
        (root / args.out).parent.mkdir(parents=True, exist_ok=True)
        (root / args.out).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    return 1 if out["status"] == "fail" else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
