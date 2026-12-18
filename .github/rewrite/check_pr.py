#!/usr/bin/env python3
"""Check a PR's text, doors and new tests before its review reads it.

Usage: check_pr.py [--base REF] [--body-file PATH] [--specs DIR] [--exclude GLOB]...

It compares the working tree with BASE, the merge base with
``origin/HEAD`` unless given, so it runs the same from the pre-commit hook,
where the tree is the commit to be, and from CI, where it is the PR head.
The PR body comes from --body-file or the ``PR_BODY`` variable; with
neither, or on a merge queue commit, the body checks are named as not run.
They cover ``## One-way doors``, the body's paths and a perf fix's table;
the rest of the body is the review's.

Each problem prints its place and what to change:

- links: a relative Markdown link whose file is missing, or whose
  ``#anchor`` names no heading. A problem the base already has fails
  nothing, and is a note in a file the PR changes;
- paths: a code span naming a file the PR deletes, in any Markdown file;
  and, in an added line outside SPECS, a code span that looks like a path
  and names nothing at the head. Specs name files later tasks add, so
  the task graph lint checks those;
- removed names: a code span in a Markdown file naming an exported name
  the PR removes from code that no longer defines it anywhere;
- history notes: an added line in SPECS or a design note that says
  ``Superseded``, ``Amended``, ``was replaced``, ``formerly`` or ``used to
  be``. Docs describe only the current design;
- ticked tasks: a ticked ``- [x]`` task and its indented lines, at the
  base, must stay at the head word for word; it may move;
- local paths: an added line outside tests and ``testdata/`` naming a
  home folder, such as ``/Users/<name>/``, with no ``local-path: <why>``;
- process starts: an added line in a test file that starts a process,
  with no ``process-boundary: <why>`` comment on it or the line above;
- doors: an env var the PR adds or drops, an exported name it removes,
  a changed workflow or job name, or a Smithy model, a ``*.schema.json``
  or a file matching ``--door GLOB``,
  must be named under the body's ``## One-way doors`` or in a spec's
  ``Door:`` bullet. A phase PR, whose body has the
  ``<!-- spec-phase:PATH phase:PHASE -->`` marker, names its doors only
  in its tasks' ``Door:`` bullets at the base, and a ``## One-way doors``
  section in its body fails;
- body paths: a code span in the body that looks like a path names a file
  at the head or one the PR deletes. A whole-file cite ``path@<sha>`` may
  instead name a file at that commit; one at a commit this repository
  lacks passes, as a ``path:lines@<sha>`` cite does;
- perf fix: a body with the ``<!-- perf-fix -->`` marker, which a PR that
  fixes a speed failure carries, opens with a ``## Perf fix`` section
  holding the table ``check_perf.py --before`` writes, at least one row
  and its ``Gate:`` and ``Legacy entry:`` lines.

Uses only the Python standard library.
"""
from __future__ import annotations

import argparse
import fnmatch
import os
import re
import signal
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable

Git = Callable[..., str]

HUNK = re.compile(r"^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@")
LINK = re.compile(r"(?<!!)\[[^\]\n]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)|!\[[^\]\n]*\]\(([^)\s]+)\)")
SPAN = re.compile(r"`([^`\n]+)`")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FENCE = re.compile(r"^\s*(```|~~~)")
PATHLIKE = re.compile(r"^(?:\.{1,2}/)?[\w.@-]+(?:/[\w.@-]+)+/?$")
# A whole-file citation at a pinned commit: `path@<sha>`.
PINNED = re.compile(r"^(.+)@([0-9a-f]{7,40})$")
TASK = re.compile(r"^(\s*)- \[([ xX])\] ")
WRITES_SPEC = re.compile(r"^\s*- Writes spec: `")
# A task bullet that names the files the task deletes or removes.
DELETES = re.compile(r"^\s*- (?:Deletes|Removes)\b")
HISTORY = re.compile(r"\b(?:superseded|amended|was replaced|were replaced|formerly|used to be)\b", re.I)
HOME = re.compile(r"(?:/Users/|/home/)[A-Za-z0-9._-]+/|[A-Za-z]:\\\\?Users\\\\?[A-Za-z0-9._-]+")
BOUNDARY = "process-boundary:"
LOCAL_PATH = "local-path:"
# Published schema a diff can change, beside --door globs.
DEFAULT_DOOR_GLOBS = ("*.smithy", "*.schema.json")
DOORS = "one-way doors"
# A PR that fixes a speed failure says so with this marker; its body then
# opens with the table ``check_perf.py --before RESULTS --summary`` writes.
PERF_FIX = "<!-- perf-fix -->"
PERF_TABLE = "perf fix"
PERF_HEADER = re.compile(r"^\|\s*Benchmark\s*\|\s*Metric\s*\|\s*Legacy\s*\|\s*Before\s*\|\s*After\s*\|"
                         r"\s*After vs legacy\s*\|\s*Limit\s*\|\s*Result\s*\|\s*$")
DOOR_BULLET = re.compile(r"^\s*- Door: one-way\b.*", re.I)
# A phase PR's body names its spec and phase with this marker.
PHASE_MARKER = re.compile(r"<!-- spec-phase:\S+ phase:\S+ -->")
DEFAULT_EXCLUDE = ("legacy/*", "wip/*", "vendor/*", "third_party/*", "node_modules/*")
CODE_EXTENSIONS = (".go", ".py", ".java", ".kt", ".ts", ".js", ".mjs", ".rs", ".php", ".cs",
                   ".swift", ".rb", ".c", ".cc", ".cpp", ".h", ".hpp")

# A test file, by language. shortcut: name patterns only; add one when a
# rewrite's language names its tests another way.
TEST_FILE = re.compile(
    r"(?:_test\.go|(?:^|/)test_[^/]*\.py|_test\.py|Tests?\.(?:java|kt)|\.(?:test|spec)\.[mc]?[jt]sx?"
    r"|(?:^|/)tests/[^/]*\.rs|Test\.php|Tests?\.cs|Tests?\.swift|_spec\.rb|_test\.rb|(?:^|/)test_[^/]*\.rb)$"
)
# A process start, by language.
SPAWN = re.compile(
    r"\bexec\.Command(?:Context)?\(|\bos\.StartProcess\(|\bos\.system\(|\bos\.popen\("
    r"|\bsubprocess\.(?:run|call|check_call|check_output|getoutput|getstatusoutput)\("
    r"|\basyncio\.create_subprocess_(?:exec|shell)\("
    r"|\bPopen\(|\bProcessBuilder\b|\bRuntime\.getRuntime\(\)\.exec\(|\bchild_process\b"
    r"|\b(?:execSync|spawnSync|execFile|execFileSync)\(|\bCommand::new\(|\bproc_open\(|\bshell_exec\("
    r"|\bProcess\.Start\(|\bProcess\(\)"
    r"|\bOpen3\.\w+\(|\bIO\.popen\(|\bProcess\.spawn\(|\bKernel\.(?:system|spawn)\(|%x[(\[{]"
)
# Ruby's bare process starts, read in .rb test files only: system, spawn
# and exec, called with or without parentheses, and backticks.
RUBY_SPAWN = re.compile(r"(?<![\w.:@$])(?:system|spawn|exec)\b(?:\s*\(|[ \t]+[\"'%\[\w])|`[^`\n]*`")
# An env var read, by language.
ENV = re.compile(
    r"\b(?:os\.(?:Getenv|LookupEnv|Setenv|Unsetenv)|os\.getenv|os\.environ\.get|System\.getenv"
    r"|std::env::var(?:_os)?|env::var(?:_os)?|getenv|Environment\.GetEnvironmentVariable)\(\s*[\"']([A-Z][A-Z0-9_]*)[\"']"
    r"|\bos\.environ\[\s*[\"']([A-Z][A-Z0-9_]*)[\"']\s*\]|\bprocess\.env\.([A-Z][A-Z0-9_]*)"
    r"|\bprocess\.env\[\s*[\"']([A-Z][A-Z0-9_]*)[\"']\s*\]|\$_ENV\[\s*[\"']([A-Z][A-Z0-9_]*)[\"']\s*\]"
    r"|\bENV(?:\.fetch\(\s*|\[\s*)[\"']([A-Z][A-Z0-9_]*)[\"']"
)
# An exported declaration, by file extension. shortcut: top-level types
# and functions only; a language's fields and constants are the API diff's.
EXPORTED = {
    ".go": re.compile(r"^(?:func (?:\(\s*\w+\s+\*?(\w+)(?:\[[^\]]*\])?\s*\)\s*)?([A-Z]\w*)\s*[\[(]|type ([A-Z]\w*)\b)"),
    ".py": re.compile(r"^(?:async\s+)?(?:def|class) ([A-Za-z]\w*)"),
    ".java": re.compile(r"^\s*public\s+(?:(?:abstract|final|static|sealed|non-sealed)\s+)*(?:class|interface|enum|record|@interface)\s+(\w+)"),
    ".kt": re.compile(r"^\s*(?:(?:data|sealed|abstract|open|enum)\s+)*(?:class|interface|object)\s+([A-Z]\w*)"),
    ".ts": re.compile(r"^export\s+(?:default\s+)?(?:abstract\s+)?(?:async\s+)?(?:function\*?|class|interface|type|const|enum|let)\s+(\w+)"),
    ".rs": re.compile(r"^pub\s+(?:async\s+)?(?:fn|struct|enum|trait|type|mod|const|static)\s+(\w+)"),
    ".php": re.compile(r"^\s*(?:(?:final|abstract|readonly)\s+)*(?:class|interface|trait|enum)\s+(\w+)"),
    ".cs": re.compile(r"^\s*public\s+(?:(?:static|sealed|abstract|partial|readonly)\s+)*(?:class|interface|struct|enum|record)\s+(\w+)"),
}
EXPORTED[".mjs"] = EXPORTED[".js"] = EXPORTED[".ts"]
# Ruby nests a gem's classes in its modules, so an indented one counts.
EXPORTED[".rb"] = re.compile(r"^\s*(?:class|module)\s+(?:[A-Z]\w*::)*([A-Z]\w*)")
INTERNAL = re.compile(r"(?:^|/)(?:internal|_internal|private|testdata|tests?|examples?)(?:/|$)")


@dataclass
class Change:
    status: str  # A, M, D or R
    old: str | None
    new: str | None
    added: list[tuple[int, str]] = field(default_factory=list)
    removed: list[tuple[int, str]] = field(default_factory=list)


@dataclass
class Result:
    problems: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


def run_bounded(command: str, timeout: float | None, cwd: Path | None = None,
                env: dict[str, str] | None = None) -> tuple[int | None, str]:
    """Run a shell command; past ``timeout`` kill its whole process group, so
    no child it started keeps running. The code is None when it was cut."""
    process = subprocess.Popen(command, shell=True, cwd=cwd, env=env, text=True,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               start_new_session=hasattr(os, "killpg"))
    try:
        out, _ = process.communicate(timeout=timeout)
        return process.returncode, out or ""
    except subprocess.TimeoutExpired:
        if hasattr(os, "killpg"):
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        else:
            process.kill()  # shortcut: on Windows only the shell itself is killed
        out, _ = process.communicate()
        return None, out or ""


def run_git(root: Path) -> Git:
    def git(*args: str, check: bool = True) -> str:
        done = subprocess.run(["git", "-c", "core.quotePath=false", "-C", str(root), *args],
                              capture_output=True, text=True)
        if check and done.returncode:
            raise RuntimeError(f"git {' '.join(args)}: {done.stderr.strip()}")
        return done.stdout
    return git


def parse_diff(text: str) -> list[Change]:
    """The changes of ``git diff -U0 -M``, with each added and removed line."""
    changes: list[Change] = []
    current: Change | None = None
    old_line = new_line = 0
    header = False
    for row in text.splitlines():
        if row.startswith("diff --git "):
            current, header = Change("M", None, None), True
            changes.append(current)
            match = re.match(r"diff --git a/(.*) b/(.*)$", row)
            if match:
                current.old, current.new = match[1], match[2]
        elif current is None:
            continue
        elif header and row.startswith("new file mode"):
            current.status, current.old = "A", None
        elif header and row.startswith("deleted file mode"):
            current.status, current.new = "D", None
        elif header and row.startswith("rename from "):
            current.status, current.old = "R", row[len("rename from "):]
        elif header and row.startswith("rename to "):
            current.new = row[len("rename to "):]
        elif header and row.startswith("--- ") or header and row.startswith("+++ "):
            continue
        elif row.startswith("@@"):
            header = False
            match = HUNK.match(row)
            old_line, new_line = (int(match[1]), int(match[2])) if match else (0, 0)
        elif not header and row.startswith("+"):
            current.added.append((new_line, row[1:]))
            new_line += 1
        elif not header and row.startswith("-"):
            current.removed.append((old_line, row[1:]))
            old_line += 1
    return changes


def excluded(path: str | None, patterns: Iterable[str]) -> bool:
    return path is None or any(fnmatch.fnmatch(path, p) or path.startswith(p.rstrip("*")) for p in patterns)


def slug(text: str) -> str:
    """A heading's GitHub anchor, before duplicates take a ``-1`` suffix."""
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text).strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def anchors(text: str) -> set[str]:
    found: set[str] = set()
    counts: dict[str, int] = {}
    fenced = False
    for line in text.splitlines():
        if FENCE.match(line):
            fenced = not fenced
            continue
        if fenced:
            continue
        match = HEADING.match(line)
        if match:
            base = slug(match[2])
            n = counts.get(base, 0)
            counts[base] = n + 1
            found.add(base if n == 0 else f"{base}-{n}")
        for name in re.findall(r"<a\s+(?:name|id)=\"([^\"]+)\"", line):
            found.add(name)
    return found


def prose(text: str) -> Iterable[tuple[int, str]]:
    """Each line outside fenced code, numbered from 1."""
    fenced = False
    for number, line in enumerate(text.splitlines(), start=1):
        if FENCE.match(line):
            fenced = not fenced
            continue
        if not fenced:
            yield number, line


class Tree:
    """The files at the head (the working tree) and at the base."""

    def __init__(self, root: Path, base: str, git: Git) -> None:
        self.root, self.base, self.git = root, base, git
        self.head_files = set(git("ls-files", "--cached", "--others", "--exclude-standard").splitlines())
        self.head_dirs = {str(Path(p).parent) for p in self.head_files} | {
            parent for p in self.head_files for parent in map(str, Path(p).parents)}
        self._base_files: set[str] | None = None
        self._read: dict[tuple[str, str], str | None] = {}

    @property
    def base_files(self) -> set[str]:
        if self._base_files is None:
            self._base_files = set(self.git("ls-tree", "-r", "--name-only", self.base).splitlines())
        return self._base_files

    def exists(self, path: str) -> bool:
        path = os.path.normpath(path).replace(os.sep, "/").rstrip("/")
        return path in self.head_files or path in self.head_dirs

    def pinned(self, name: str) -> bool:
        """Whether ``name`` is a `path@<sha>` citation of a path in the tree
        or at that commit. A commit this repository lacks, such as the
        legacy SDK's, can't be checked here, so its citation passes, like
        the `path:lines@<sha>` form."""
        match = PINNED.match(name)
        if not match:
            return False
        path, commit = match[1].rstrip("/"), match[2]
        if self.exists(path):
            return True
        if not self.git("rev-parse", "--verify", "--quiet", f"{commit}^{{commit}}", check=False).strip():
            return True
        return bool(self.git("ls-tree", "--name-only", commit, "--", path, check=False).strip())

    def head(self, path: str) -> str | None:
        key = ("head", path)
        if key not in self._read:
            try:
                self._read[key] = (self.root / path).read_text(encoding="utf-8", errors="replace")
            except OSError:
                self._read[key] = None
        return self._read[key]

    def at_base(self, path: str) -> str | None:
        key = ("base", path)
        if key not in self._read:
            self._read[key] = (self.git("show", f"{self.base}:{path}", check=False)
                               if path in self.base_files else None)
        return self._read[key]


def link_problems(path: str, text: str, exists: Callable[[str], bool],
                  read: Callable[[str], str | None]) -> list[tuple[int, str]]:
    found = []
    own = anchors(text)
    folder = str(Path(path).parent)
    for number, line in prose(text):
        for match in LINK.finditer(SPAN.sub(lambda m: " " * len(m[0]), line)):
            target = match[1] or match[2]
            if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("//"):
                continue
            file, _, anchor = target.partition("#")
            if not file:
                if anchor and anchor.lower() not in own:
                    found.append((number, f"'#{anchor}' names no heading in this file"))
                continue
            resolved = os.path.normpath(os.path.join(folder, file)).replace(os.sep, "/")
            if file.startswith("/") or resolved.startswith("../"):
                continue
            if not exists(resolved):
                found.append((number, f"links {file}, which is not in the tree"))
            elif anchor and resolved.endswith(".md"):
                other = read(resolved)
                if other is not None and anchor.lower() not in anchors(other):
                    found.append((number, f"'{file}#{anchor}' names no heading in {resolved}"))
    return found


def check_links(tree: Tree, markdown: list[str], changed: set[str], result: Result) -> None:
    """Every Markdown file at the head. A problem the base has is a note in a
    file the PR changes, and left out elsewhere, so only the PR's own count."""
    for path in markdown:
        text = tree.head(path)
        if text is None:
            continue
        found = link_problems(path, text, tree.exists, tree.head)
        if not found:
            continue
        before: set[str] = set()
        old = tree.at_base(path)
        if old is not None:
            before = {message for _, message in link_problems(
                path, old, lambda p: p in tree.base_files or any(
                    f.startswith(p.rstrip("/") + "/") for f in tree.base_files), tree.at_base)}
        for number, message in found:
            line = f"{path}:{number}: {message}; fix the link or the heading"
            if message not in before:
                result.problems.append(line)
            elif path in changed:
                result.notes.append(line + " (already at the base)")


def exported(path: str, lines: Iterable[str]) -> set[str]:
    pattern = EXPORTED.get(Path(path).suffix)
    if pattern is None or INTERNAL.search(path) or TEST_FILE.search(path):
        return set()
    names = set()
    for line in lines:
        match = pattern.match(line)
        if not match:
            continue
        groups = [g for g in match.groups() if g]
        if Path(path).suffix == ".go" and match.group(1) and match.group(2):
            names.add(f"{match.group(1)}.{match.group(2)}")
            continue
        name = groups[-1] if groups else None
        if name and not (Path(path).suffix == ".py" and name.startswith("_")):
            names.add(name)
    return names


def env_names(lines: Iterable[str]) -> set[str]:
    return {next(g for g in m.groups() if g) for line in lines for m in ENV.finditer(line)}


def workflow_names(text: str | None) -> set[str]:
    """A workflow's name and its job IDs, which rulesets and needs: name."""
    if text is None:
        return set()
    names = set()
    jobs = False
    for line in text.splitlines():
        if match := re.match(r"^name:\s*['\"]?([^'\"#]+?)['\"]?\s*(?:#.*)?$", line):
            names.add(f"workflow {match[1]}")
        jobs = jobs or line.startswith("jobs:")
        if jobs and (match := re.match(r"^  ([A-Za-z0-9_-]+):\s*$", line)):
            names.add(f"job {match[1]}")
        if jobs and (match := re.match(r"^    name:\s*['\"]?([^'\"#]+?)['\"]?\s*$", line)):
            names.add(f"job {match[1]}")
    return names


def section(body: str, title: str) -> str | None:
    """The text under ``## <title>`` up to the next ``## `` heading."""
    lines, inside, found = [], False, False
    for line in body.splitlines():
        if line.startswith("## "):
            inside = line[3:].strip().lower() == title
            found = found or inside
            continue
        if inside:
            lines.append(line)
    return "\n".join(lines) if found else None


def check(root: Path, base: str, body: str | None, specs: str, docs_root: str | None,
          git: Git, exclude: Iterable[str] = DEFAULT_EXCLUDE,
          door_globs: Iterable[str] = ()) -> Result:
    exclude = tuple(exclude)
    result = Result()
    changes = [c for c in parse_diff(git("diff", "-U0", "-M", "--no-color", "--no-ext-diff", base))
               if not (excluded(c.new, exclude) and excluded(c.old, exclude))]
    # Untracked files are part of the head the hook commits; read them as added.
    tree = Tree(root, base, git)
    tracked_diff = {c.new for c in changes if c.new}
    for path in git("ls-files", "--others", "--exclude-standard").splitlines():
        if path not in tracked_diff and not excluded(path, exclude):
            text = tree.head(path) or ""
            changes.append(Change("A", None, path, list(enumerate(text.splitlines(), start=1))))
    deleted = {c.old for c in changes if c.status in ("D", "R") and c.old}
    markdown = sorted(p for p in tree.head_files if p.endswith(".md") and not excluded(p, exclude))
    rewrite_docs = (docs_root.rstrip("/") + "/") if docs_root else None

    check_links(tree, markdown, {c.new for c in changes if c.new}, result)

    # Code spans naming a deleted file, anywhere in the Markdown files. A
    # parent's `Writes spec:` bullet keeps naming its child under `todo/`,
    # the only place the spec graph accepts, after the child's last phase
    # moves it to `done/`. A task's `Deletes` or `Removes` bullet names
    # the very files it deletes, as the spec rules ask.
    todo, done = specs.rstrip("/") + "/todo/", specs.rstrip("/") + "/done/"
    if deleted:
        for path in markdown:
            for number, line in prose(tree.head(path) or ""):
                writes = WRITES_SPEC.match(line)
                if DELETES.match(line):
                    continue
                for span in SPAN.findall(line):
                    name = span.strip().rstrip("/")
                    if writes and name.startswith(todo) and \
                            done + name[len(todo):] in tree.head_files:
                        continue
                    if name in deleted:
                        result.problems.append(
                            f"{path}:{number}: `{span}` names a file this PR deletes; "
                            "name what replaces it or drop the reference")

    for change in changes:
        path = change.new
        if path is None:
            continue
        added = change.added
        if path.endswith(".md"):
            in_specs = path.startswith(specs.rstrip("/") + "/")
            # Specs and design notes describe the current design; reports keep
            # what they recorded, so they may say what changed.
            if in_specs or (rewrite_docs and path.startswith(rewrite_docs) and "/design/" in path):
                for number, line in added:
                    if HISTORY.search(line):
                        result.problems.append(
                            f"{path}:{number}: a history note ('{HISTORY.search(line)[0]}'); "
                            "describe only the current design and delete the note")
            if not in_specs:
                for number, line in added:
                    for span in SPAN.findall(line):
                        name = span.strip()
                        if (PATHLIKE.match(name) and "/" in name.strip("/")
                                and not tree.exists(os.path.normpath(
                                    os.path.join(str(Path(path).parent), name)))
                                and not tree.exists(name) and name.rstrip("/") not in deleted
                                and not tree.pinned(name)
                                and Path(name.rstrip("/")).parts[0] in {
                                    Path(p).parts[0] for p in tree.head_files | tree.base_files}):
                            result.problems.append(
                                f"{path}:{number}: `{name}` names no file or folder at the head; "
                                "fix the path")
        # Test fixtures name home folders on purpose, such as a config path.
        fixture = TEST_FILE.search(path) or "/testdata/" in f"/{path}"
        for number, line in added:
            if HOME.search(line) and not fixture and LOCAL_PATH not in line:
                result.problems.append(
                    f"{path}:{number}: a local home path; use a path relative to the repository "
                    "or a placeholder such as <checkout>")
        if TEST_FILE.search(path):
            lines = (tree.head(path) or "").splitlines()
            for number, line in added:
                spawns = SPAWN.search(line) or (path.endswith(".rb") and RUBY_SPAWN.search(line))
                if spawns and BOUNDARY not in line and not (
                        number >= 2 and BOUNDARY in lines[number - 2]):
                    result.problems.append(
                        f"{path}:{number}: the test starts a process; call the code directly, or, "
                        f"for a test of a CLI or process boundary, add a '{BOUNDARY} <why>' comment")

    check_ticks(tree, changes, specs, result)
    doors = find_doors(tree, changes, door_globs, rewrite_docs)
    check_doors(tree, doors, body, specs, result)
    removed_names = {d.split(" ", 1)[1] for d in doors if d.startswith("name ")}
    if removed_names:
        for path in markdown:
            for number, line in prose(tree.head(path) or ""):
                for span in SPAN.findall(line):
                    token = re.split(r"[(\s]", span.strip(), maxsplit=1)[0]
                    if token in removed_names or token.split(".")[-1] in removed_names and "." in token:
                        result.problems.append(
                            f"{path}:{number}: `{span}` names `{token}`, which this PR removes; "
                            "update the doc to the current name")
    if body is not None:
        check_perf_fix(body, result)
        for number, line in enumerate(body.splitlines(), start=1):
            for span in SPAN.findall(line):
                name = span.strip()
                if (PATHLIKE.match(name) and not tree.exists(name) and name.rstrip("/") not in deleted
                        and Path(name.rstrip("/")).parts[0] in {Path(p).parts[0] for p in tree.head_files}
                        and not tree.pinned(name)):
                    pinned = PINNED.match(name)
                    where = f" or at {pinned[2]}" if pinned else ""
                    result.problems.append(
                        f"PR body line {number}: `{name}` names no file at the head{where} and none "
                        "this PR deletes; fix the path")
    return result


def blocks(text: str) -> list[tuple[int, str]]:
    """Each ticked task with its indented lines, as (line, text)."""
    lines = text.splitlines()
    found = []
    index = 0
    while index < len(lines):
        match = TASK.match(lines[index])
        if not match or match[2] == " ":
            index += 1
            continue
        indent = len(match[1])
        end = index + 1
        while end < len(lines) and (not lines[end].strip() or
                                    len(lines[end]) - len(lines[end].lstrip()) > indent):
            end += 1
        while end > index + 1 and not lines[end - 1].strip():
            end -= 1
        # Dedented, so a task moved under another parent still matches.
        found.append((index + 1, "\n".join(line[indent:].rstrip() for line in lines[index:end])))
        # Each ticked child is a block of its own too, so ticking a group
        # whose children all landed leaves each child's block in place.
        index += 1
    return found


def check_ticks(tree: Tree, changes: list[Change], specs: str, result: Result) -> None:
    """A task ticked at the base stays word for word at the head."""
    prefix = specs.rstrip("/") + "/"
    head_text = "\n".join(tree.head(p) or "" for p in tree.head_files
                          if p.startswith(prefix) and p.endswith(".md"))
    head_blocks = {block for path in tree.head_files if path.startswith(prefix) and path.endswith(".md")
                   for _, block in blocks(tree.head(path) or "")}
    for change in changes:
        old = change.old if change.status != "A" else None
        if not old or not old.startswith(prefix) or not old.endswith(".md"):
            continue
        for number, block in blocks(tree.at_base(old) or ""):
            if block in head_blocks:
                continue
            first = block.splitlines()[0].strip()
            where = "changed" if first in head_text else "removed"
            result.problems.append(
                f"{old}:{number}: ticked task {where} ({first[:70]}); a ticked task and its "
                "lines stay as they are, so restore it and put the change in a new task")


def find_doors(tree: Tree, changes: list[Change], door_globs: Iterable[str],
               docs: str | None = None) -> set[str]:
    """What the diff changes that others build on, each as '<kind> <name>'.
    The SDK's code only: the tracker's CI scripts under ``.github/`` and the
    rewrite's own folder, such as its benchmark harness, publish nothing."""
    doors: set[str] = set()
    tooling = (".github/",) + ((docs,) if docs else ())
    code = [c for c in changes if Path(c.new or c.old or "").suffix in CODE_EXTENSIONS
            and not (c.new or c.old or "").startswith(tooling)]
    before_env = env_names(line for c in code if not TEST_FILE.search(c.old or c.new or "")
                           for _, line in c.removed)
    after_env = env_names(line for c in code if not TEST_FILE.search(c.new or c.old or "")
                          for _, line in c.added)
    for name in after_env - before_env:
        if not grep_ok(tree, name, tree.base):
            doors.add(f"env {name}")
    for name in before_env - after_env:
        if not grep_ok(tree, name, None):
            doors.add(f"env {name}")
    removed = set()
    for c in code:
        if c.old:
            removed |= exported(c.old, (line for _, line in c.removed))
    still = set()
    for c in code:
        if c.new:
            still |= exported(c.new, (tree.head(c.new) or "").splitlines())
    for name in removed - still:
        if not grep_ok(tree, re.split(r"\.", name)[-1], None, words=True, code_only=True):
            doors.add(f"name {name}")
    for c in changes:
        for path in (c.old, c.new):
            if path and path.startswith(".github/workflows/") and path.endswith((".yml", ".yaml")):
                before = workflow_names(tree.at_base(c.old) if c.old else None)
                after = workflow_names(tree.head(c.new) if c.new else None)
                doors |= {f"workflow-name {n}" for n in before - after}
                break
        for path in (c.old, c.new):
            if path and any(fnmatch.fnmatch(path, g) for g in door_globs):
                doors.add(f"file {path}")
    return doors


def grep_ok(tree: Tree, needle: str, ref: str | None, words: bool = False,
            code_only: bool = False) -> bool:
    """Whether ``needle`` still appears in the tree at ``ref`` (the head when None)."""
    args = ["grep", "-q", "-F"] + (["-w"] if words else []) + ([needle] if ref is None else [needle, ref])
    paths = ["--", "."] + [f":!{p.rstrip('*')}" for p in DEFAULT_EXCLUDE] + [":!*.md"]
    if code_only:
        paths = ["--"] + [f"*{e}" for e in CODE_EXTENSIONS] + [f":!{p.rstrip('*')}" for p in DEFAULT_EXCLUDE]
    try:
        tree.git(*args, *paths)
        return True
    except RuntimeError:
        return False


def is_phase_pr(body: str) -> bool:
    """The body carries the phase PR marker as markup, outside fenced code
    and code spans, so a body that quotes the marker is no phase PR."""
    return any(PHASE_MARKER.search(SPAN.sub("", line)) for _, line in prose(body))


def check_doors(tree: Tree, doors: set[str], body: str | None, specs: str, result: Result) -> None:
    """Each door is named in a spec's ``Door:`` bullet or the body's
    ``## One-way doors``. A phase PR's doors are its tasks' ``Door:``
    bullets at the base, which the review reads, so its body has no such
    section and a door no bullet names needs a person's approval first."""
    phase = body is not None and is_phase_pr(body)
    text = section(body, DOORS) if body is not None else None
    if phase and text is not None:
        result.problems.append(
            "PR body: a phase PR has no '## One-way doors' section, since its doors are its "
            "tasks' 'Door:' bullets; delete the section")
    if not doors:
        if text is not None and not phase:
            result.notes.append("the body has '## One-way doors' and the check found no door; "
                                "keep it only for a door the check can't see")
        return
    declared = ""
    prefix = specs.rstrip("/") + "/"
    read, files = (tree.at_base, tree.base_files) if phase else (tree.head, tree.head_files)
    for path in files:
        if path.startswith(prefix) and path.endswith(".md"):
            declared += "\n".join(m[0] for line in (read(path) or "").splitlines()
                                  if (m := DOOR_BULLET.match(line)))
    for door in sorted(doors):
        kind, name = door.split(" ", 1)
        bare = name.split(" ", 1)[-1] if kind == "workflow-name" else name
        if bare in declared or (text is not None and not phase and bare in text):
            continue
        if body is None:
            result.notes.append(f"door {kind} `{bare}`: no PR body to read; name it under "
                                "'## One-way doors' in the PR body, or, in a phase PR, in its "
                                "task's 'Door:' bullet")
            continue
        if phase:
            result.problems.append(
                f"door: this PR changes {kind} `{bare}`, which no task's 'Door: one-way' bullet "
                "names at the base; drop the change, or propose the door in a marked comment, "
                "add 'hold' and push nothing for it until a person adds the bullet to the spec")
            continue
        result.problems.append(
            f"door: this PR changes {kind} `{bare}`; add '- `{bare}`: <why it is one-way>' under "
            "'## One-way doors' in the PR body, or a 'Door: one-way' bullet in its task")


def check_perf_fix(body: str, result: Result) -> None:
    """A body with the perf-fix marker opens with the perf-fix table: its
    first ``## `` section is ``## Perf fix``, with the generated header, a
    row and the gate lines under it."""
    # The marker counts only as the body's first line, so a body may name it.
    if (body.strip().splitlines() or [""])[0].strip() != PERF_FIX:
        return
    fix = ("; paste the --summary output of `check_perf.py <docs> --id <ID>... --before "
           "<failed run's --out> --summary <file>` as the body's first section")
    first = next((line[3:].strip().lower() for line in body.splitlines() if line.startswith("## ")), None)
    text = section(body, PERF_TABLE)
    if text is None:
        result.problems.append(f"PR body: the {PERF_FIX} marker says this PR fixes a speed failure, "
                               "and the body has no '## Perf fix' table" + fix)
        return
    if first != PERF_TABLE:
        result.problems.append("PR body: '## Perf fix' isn't the body's first section; move it "
                               "to the top, above the prose")
    lines = text.splitlines()
    header = next((i for i, line in enumerate(lines) if PERF_HEADER.match(line.strip())), None)
    rows = [] if header is None else [
        line for line in lines[header + 2:] if line.strip().startswith("|")]
    missing = [label for label, ok in (
        ("the table's header row", header is not None), ("a benchmark row", bool(rows)),
        ("the 'Gate:' line", any(line.startswith("Gate: ") for line in lines)),
        ("the 'Legacy entry:' line", any(line.startswith("Legacy entry: ") for line in lines)),
    ) if not ok]
    if missing:
        result.problems.append("PR body: '## Perf fix' lacks " + ", ".join(missing) + fix)


def merge_base(git: Git) -> str:
    try:
        return git("merge-base", "HEAD", "origin/HEAD").strip()
    except RuntimeError:
        raise RuntimeError("no merge base with origin/HEAD; run 'git remote set-head origin "
                           "--auto' or pass --base") from None


def main(argv: list[str], root: Path | None = None, git: Git | None = None,
         env: dict[str, str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base")
    parser.add_argument("--body-file")
    parser.add_argument("--specs", default="specs")
    parser.add_argument("--docs-root")
    parser.add_argument("--exclude", action="append", default=[])
    parser.add_argument("--door", action="append", default=[])
    args = parser.parse_args(argv)
    env = os.environ if env is None else env
    root = root or Path.cwd()
    git = git or run_git(root)
    started = time.monotonic()
    try:
        base = args.base or merge_base(git)
        body = (Path(args.body_file).read_text(encoding="utf-8") if args.body_file
                else env.get("PR_BODY"))
        # A merge queue commit has no PR body; its PR head ran the body checks.
        if env.get("GITHUB_EVENT_NAME") == "merge_group" and not args.body_file:
            body = None
        result = check(root, base, body, args.specs, args.docs_root, git,
                       DEFAULT_EXCLUDE + tuple(args.exclude), DEFAULT_DOOR_GLOBS + tuple(args.door))
    except (OSError, RuntimeError) as error:
        print(f"check_pr: {error}", file=sys.stderr)
        return 2
    if body is None:
        print("not run: the PR body checks (no --body-file or PR_BODY)")
    for note in result.notes:
        print(f"note: {note}")
    for problem in result.problems:
        print(problem)
    took = time.monotonic() - started
    if result.problems:
        print(f"{len(result.problems)} problem(s) in the PR's text, doors or tests ({took:.1f}s).",
              file=sys.stderr)
        return 1
    print(f"PR text, doors and new tests pass ({took:.1f}s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
