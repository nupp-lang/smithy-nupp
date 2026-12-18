#!/usr/bin/env python3
"""Run the automatic part of an SDK rewrite's coherence check.

Usage: run_coherence.py DOCS TASK [--legs RUN_ID...]

DOCS is the rewrite's reports folder, ``rewrite``, and
TASK is a coherence check's task ID, ``<ns>-segment-checkpoint`` or
``<ns>-aws-slice-checkpoint``, or ``<ns>-validate-tests``, which runs the
same check once over every level after level 7; ``<ns>`` is the
folder's name. Run it from the tracker root.

The foundation's tasks write ``DOCS/coherence.json``:

    {
      "commands": [
        {"name": "build", "run": "go build ./..."},
        {"name": "test", "run": "go test -race -count=1 ./..."},
        {"name": "dependency check", "run": "go run ./internal/tools/depcheck"}
      ],
      "validate": [
        {"name": "regenerate and compare", "run": "go generate ./... && git diff --exit-code"}
      ],
      "milestones": {
        "go-rewrite-segment-checkpoint": [["--area", "go-rewrite-design-core-schema"]],
        "go-rewrite-aws-slice-checkpoint": [
          ["--area", "slice"], ["--area", "go-rewrite-design-generated-clients"]
        ]
      },
      "nightly": "nightly.yml",
      "coverage_tests": {
        "command": "go test ./... -count=1 -v -run {regex}",
        "ran": "^\\s*--- (?:PASS|FAIL): {test}\\b",
        "skipped": "^\\s*--- SKIP: {test}\\b"
      }
    }

Each command runs in order, then, for ``<ns>-validate-tests`` only, each
``validate`` command, then each milestone of TASK runs
``.github/rewrite/check_perf.py DOCS <args>``, with ``--out`` writing its
results to ``DOCS/validation/<report>-perf-<n>.json`` for the report's
PR to commit, the before of a perf-fix PR. Before the milestones it runs
the acceptance tests of each coverage record row due at TASK: at a
checkpoint, each row whose owner row's levels all sit at or below the
checkpoint's last level, 4 or 6, and at ``<ns>-validate-tests`` every row
that isn't excluded, from the architecture spec under ``specs/``. Each
test runs alone through ``coverage_tests``'s ``command``, with ``{test}``
the test ID and ``{regex}`` ``^<ID>$``, each shell-quoted. A test is
``skipped`` when its output matches ``skipped``, ``missing`` when it
doesn't match ``ran`` or ``coverage_tests`` lacks one of its three keys, ``fail`` on a
non-zero exit and else ``pass``, with ``{test}`` in both patterns the
escaped ID. A row is its worst test's result, ``fail`` before
``missing`` before ``skipped``, and ``missing`` with no test. The
script writes them as ``## Coverage tests``, one row per due coverage
row. The script writes the
report's ``## Commits``, ``## Commands`` and ``## Results`` under
``DOCS/validation/``, with each command's literal exit code and the end of
its output, then ``## Hosted minutes`` from ``hosted_minutes.py``, the
take's GitHub-hosted minutes against the assignment's cap, and keeps
every other section of a report that exists. A new report gets
``## CI legs``, ``## Revisions`` and ``## Limitations`` with a ``TBD``,
``validate-tests``'s ``tests.md`` all but ``## Revisions``,
so the ``rewrite-docs`` check fails until each is filled. It exits 1
when a command failed or a due row's tests didn't pass, and 2 on bad
input, among it no single architecture spec with a coverage record. It runs the commands, the full
suite among them, under the machine's heavy-step lock, the benchmark lock
``check_perf.py`` and ``headroom.py --heavy`` share, so they run one at a
time across sessions and helpers, and frees it before the milestones,
whose ``check_perf.py`` takes it itself. Its commands run with
``REWRITE_HEAVY_LOCK_HELD=1``, so a command wrapped in ``headroom.py
--heavy`` runs at once instead of waiting for the lock its parent holds.
Never wrap the script itself in ``headroom.py --heavy``.

With ``--legs`` it runs no command. It reads each RUN_ID with ``gh``: a
dispatched run of the nightly workflow with ``fuzz=checkpoint``, at the
report's commit, a commit after it, or the squash merge of the report's
pull request. ``gh`` can't read the ``fuzz``
input back, so the review checks it; a run with another trigger is
refused. It writes only the report's ``## CI legs``: each leg's latest
result across the runs, by start time, so a ``gh run rerun --failed``
attempt replaces the failed job, with its minutes, run ID and commit,
and the legs of the latest scheduled run of the nightly workflow as
they are. The workflow file is ``nightly`` in ``coherence.json``,
``nightly.yml`` by default. A skipped leg has no result. It exits 1
while a leg's latest result is not a pass or a run's commit doesn't have
the report's code, and 2 when either commit isn't fetched. A run's commit
has it when it descends from the report's commit, or when its tree
outside the ``validation`` directory, which holds the reports, equals
the report commit's tree, or that tree merged onto the run commit's first
parent: a squash merge of the report's branch. Any other tree difference
is refused.

This file is copied from the rewrite guide into each tracker and uses only
the Python standard library.
"""
from __future__ import annotations

import json
import math
import os
import re
import shlex
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Callable

REPORTS = {
    "segment-checkpoint": "segment.md",
    "aws-slice-checkpoint": "aws-slice.md",
    "validate-tests": "tests.md",
}
# The validation task that runs the check over every level; its failures
# are results, so its report has no revisions.
VALIDATE = "validate-tests"
WRITTEN = ("Commits", "Commands", "Results", "Coverage tests", "Hosted minutes")
# The last level each check's due coverage rows reach; None is every row.
DUE_BY = {"segment-checkpoint": 4, "aws-slice-checkpoint": 6, "validate-tests": None}
KEPT = ("CI legs", "Revisions", "Limitations")
TAIL = 40
NIGHTLY = "nightly.yml"
# The interpreter the report names, as the shebang does: a home path in
# ``## Commands`` would fail the tracker's hook.
PYTHON = "python3"
TRACKER = re.compile(r"(?m)^- Tracker: `([0-9a-f]+)`")

Runner = Callable[[str], tuple[int, str]]
View = Callable[[str], dict]


def run_shell(command: str) -> tuple[int, str]:
    """Run one command from the tracker root; return its exit code and output."""
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    return result.returncode, result.stdout + result.stderr


def head_commit() -> str:
    result = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True)
    return result.stdout.strip() or "unknown"


def hosted(docs: Path) -> str:
    """The ``## Hosted minutes`` section, or why it wasn't counted."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import hosted_minutes

    try:
        text, warn = hosted_minutes.report(docs)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        return f"\nNot counted: {error}\n"
    if warn:
        print("warning: the take is near its hosted minutes cap", file=sys.stderr)
    return text


def gh_view(run_id: str) -> dict:
    """One workflow run's commit, link and latest jobs, from ``gh``."""
    out = subprocess.run(["gh", "run", "view", run_id, "--json",
                          "databaseId,headSha,url,event,jobs"],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def gh_latest(workflow: str) -> str | None:
    """The ID of the workflow's latest scheduled run, or None."""
    out = subprocess.run(["gh", "run", "list", "--workflow", workflow, "--event", "schedule",
                          "--limit", "1", "--json", "databaseId"],
                         capture_output=True, text=True, check=True).stdout
    runs = json.loads(out)
    return str(runs[0]["databaseId"]) if runs else None


def git_code(old: str, new: str, validation: Path) -> str | None:
    """None when commit ``new`` has the code commit ``old`` checked, else why not.

    ``new`` has it when it is ``old`` or descends from it, or when its tree
    outside ``validation`` equals ``old``'s tree, or ``old`` merged onto
    ``new``'s first parent, as a squash merge of ``old``'s branch is."""
    code = subprocess.run(["git", "merge-base", "--is-ancestor", old, new],
                          capture_output=True).returncode
    if code not in (0, 1):
        raise ValueError(f"git can't compare {old} and {new}; fetch them first")
    if code == 0:
        return None

    def same(tree: str) -> bool:
        return subprocess.run(["git", "diff", "--quiet", tree, new, "--", ".",
                               f":(exclude){validation}"], capture_output=True).returncode == 0

    if same(old):
        return None
    merged = subprocess.run(["git", "merge-tree", "--write-tree", f"{new}^1", old],
                            capture_output=True, text=True)
    if merged.returncode == 0 and same(merged.stdout.split()[0]):
        return None
    return (f"doesn't descend from the report's commit {old}, and its tree outside "
            f"{validation} differs from {old}'s, even merged onto {new}^1")


def report_name(docs: Path, task: str) -> str:
    """The report file of ``task``, or a ValueError naming the known tasks."""
    match = re.search(r"^-\s+Namespace:\s+`([a-z0-9][a-z0-9-]*)`",
                      (docs / "assignment.md").read_text(encoding="utf-8"), re.M)
    if not match:
        raise ValueError(f"{docs / 'assignment.md'}: no '- Namespace:' line")
    prefix = match[1] + "-"
    suffix = task.removeprefix(prefix) if task.startswith(prefix) else None
    if suffix not in REPORTS:
        known = ", ".join(prefix + name for name in REPORTS)
        raise ValueError(f"{task} is not a coherence check of {prefix[:-1]}; use one of {known}")
    return REPORTS[suffix]


def load(docs: Path, task: str) -> list[tuple[str, str]]:
    """The commands to run for ``task``, as (name, command) pairs."""
    path = docs / "coherence.json"
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
        commands = [(item["name"], item["run"]) for item in settings["commands"]]
        if task.endswith("-" + VALIDATE):
            commands += [(item["name"], item["run"]) for item in settings.get("validate", [])]
        milestones = settings.get("milestones", {}).get(task, [])
        checks = [
            (
                "speed milestone " + " ".join(args),
                shlex.join([PYTHON, ".github/rewrite/check_perf.py", str(docs), *args]),
            )
            for args in milestones
        ]
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise ValueError(f"{path}: needs 'commands', each with 'name' and 'run' ({error})") from error
    if not commands:
        raise ValueError(f"{path}: 'commands' is empty; name the build, test and dependency check")
    return commands + checks


def sections(text: str) -> dict[str, str]:
    """Each ``## `` section of a report by heading, with its body."""
    found: dict[str, str] = {}
    current = None
    for line in text.splitlines(keepends=True):
        if line.startswith("## "):
            current = line[3:].strip()
            found[current] = ""
        elif current is not None:
            found[current] += line
    return found


def render(
    title: str,
    commit: str,
    results: list[tuple[str, str, int, str]],
    kept: dict[str, str],
    minutes: str = "",
    headings: tuple[str, ...] = KEPT,
    performance: str = "",
    coverage: str = "",
) -> str:
    commands = "".join(f"- {name}: `{command}`\n" for name, command, _, _ in results)
    body = []
    for name, _, code, output in results:
        tail = "\n".join(output.rstrip("\n").splitlines()[-TAIL:])
        body.append(f"### {name}\n\nExit code: {code}\n\n```text\n{tail}\n```\n")
    out = f"# {title}\n\n## Commits\n\n- Tracker: `{commit}`\n\n## Commands\n\n{commands}\n"
    out += "## Results\n\n" + "\n".join(body)
    if performance:
        out += "\n" + performance
    if coverage:
        out += "\n## Coverage tests\n" + coverage
    out += "\n## Hosted minutes\n" + (minutes or "\nNot counted.\n")
    for heading in headings:
        out += f"\n## {heading}\n" + kept.get(heading, "\nTBD\n")
    for heading, text in kept.items():
        if heading not in (*WRITTEN, *KEPT):
            out += f"\n## {heading}\n" + text
    return out


HELD = "REWRITE_HEAVY_LOCK_HELD"


def heavy_lock() -> Callable[[], None]:
    """Wait for the machine's heavy-step lock; return the function that frees it."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import check_perf

    host = check_perf.Host()
    lock = check_perf.Lock(host)
    waited = False
    while not lock.try_take():
        if not waited:
            print("run_coherence: another heavy step holds the lock; waiting", file=sys.stderr)
            waited = True
        host.sleep(10)
    return lock.release


def coherence(docs: Path, task: str, run: Runner = run_shell, commit: Callable[[], str] = head_commit,
              minutes: Callable[[Path], str] = hosted,
              take: Callable[[], Callable[[], None]] = heavy_lock,
              specs: Path = Path("specs")) -> int:
    """Run ``task``'s commands, write its report and return the exit code."""
    name = report_name(docs, task)
    commands = load(docs, task)
    coverage(docs, specs)
    results = []
    performance: list[str] = []
    release = take()
    os.environ[HELD] = "1"
    milestone = 0
    # Results of milestones this run no longer has.
    for old in (docs / "validation").glob(f"{Path(name).stem}-perf-*.json"):
        number = old.stem.rsplit("-", 1)[-1]
        if number.isdigit() and int(number) > sum(label.startswith("speed milestone ")
                                                  for label, _ in commands):
            old.unlink()
    tested, unmet = "", []
    try:
        for label, command in commands:
            if label.startswith("speed milestone ") and not tested:
                tested, unmet = coverage_tests(docs, task, run, specs)
            if label.startswith("speed milestone "):
                os.environ.pop(HELD, None)
                release()
                release = lambda: None  # noqa: E731  the milestones take the lock themselves
                # Its results stay beside the report: a perf-fix PR's before.
                milestone += 1
                out = docs / "validation" / f"{Path(name).stem}-perf-{milestone}.json"
                out.parent.mkdir(parents=True, exist_ok=True)
                # A run that stops writes none, so no earlier run's results stay.
                out.unlink(missing_ok=True)
                command = f"{command} --out {shlex.quote(str(out))}"
                # The milestone's per-area table goes in the report's results.
                code, output, table = run_milestone(command, run)
                performance.append(table)
            else:
                code, output = run(command)
            results.append((label, command, code, output))
        if not tested:
            tested, unmet = coverage_tests(docs, task, run, specs)
    finally:
        os.environ.pop(HELD, None)
        release()
    report = docs / "validation" / name
    existing = report.read_text(encoding="utf-8") if report.is_file() else ""
    title = next((l[2:].strip() for l in existing.splitlines() if re.match(r"# \S", l)), None)
    report.parent.mkdir(parents=True, exist_ok=True)
    headings = tuple(h for h in KEPT if h != "Revisions") if name == REPORTS[VALIDATE] else KEPT
    report.write_text(
        render(title or f"{task} coherence check", commit(), results, sections(existing),
               minutes(docs), headings, "".join(performance), tested),
        encoding="utf-8",
    )
    failed = [label for label, _, code, _ in results if code != 0]
    for label in failed:
        print(f"{report}: '{label}' failed; record a revision with its fix task")
    for label in unmet:
        print(f"{report}: the tests of coverage row '{label}' didn't pass")
    print(f"Wrote {report}: {len(results) - len(failed)} of {len(results)} commands passed.")
    return 1 if failed or unmet else 0


def one_test(test: str, settings: dict | None, run: Runner) -> str:
    """``pass``, ``fail``, ``skipped`` or ``missing`` for one acceptance test.
    Without a ``command``, ``ran`` and ``skipped`` pattern, every test is
    ``missing``: a skip the setting can't see would read as a pass."""
    if not isinstance(settings, dict) or not all(settings.get(key) for key in
                                                 ("command", "ran", "skipped")):
        return "missing"
    command = settings["command"].replace("{test}", shlex.quote(test)).replace(
        "{regex}", shlex.quote(f"^{re.escape(test)}$"))
    code, output = run(command)
    name = re.escape(test)
    if re.search(settings["skipped"].replace("{test}", name), output, re.M):
        return "skipped"
    if not re.search(settings["ran"].replace("{test}", name), output, re.M):
        return "missing"
    return "pass" if code == 0 else "fail"


def coverage(docs: Path, specs: Path) -> list[dict]:
    """The architecture's coverage rows, or a ValueError: a check needs one
    architecture spec with a coverage record."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import check_rewrite_docs

    namespace = check_rewrite_docs.namespace_of(docs)
    found = sorted(specs.rglob(f"{namespace}-architecture.md"))
    if len(found) != 1:
        raise ValueError(f"{specs}: found {len(found)} {namespace}-architecture.md specs; "
                         "a check needs exactly one")
    rows = check_rewrite_docs.coverage_rows(found[0])
    if rows is None:
        raise ValueError(f"{found[0]}: no coverage record, so no coverage test can run")
    return rows


def coverage_tests(docs: Path, task: str, run: Runner,
                   specs: Path = Path("specs")) -> tuple[str, list[str]]:
    """``## Coverage tests`` for ``task``, and the obligations of each due
    coverage row whose tests didn't pass."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import check_rewrite_docs

    limit = DUE_BY[task.removeprefix(check_rewrite_docs.namespace_of(docs) + "-")]
    rows = coverage(docs, specs)
    try:
        settings = json.loads((docs / "coherence.json").read_text(encoding="utf-8")).get(
            "coverage_tests")
    except (OSError, ValueError, AttributeError):
        settings = None
    lines, unmet = [], []
    for row in check_rewrite_docs.due_rows(rows, limit):
        results = [(test, one_test(test, settings, run)) for test in row["tests"]]
        overall = check_rewrite_docs.worst([result for _, result in results])
        cell = ", ".join(f"`{test}` {result}" for test, result in results) or "none named"
        lines.append(f"| {row['cell']} | {cell} | {overall} |\n")
        if overall != "pass":
            unmet.append(row["cell"])
    where = "every level" if limit is None else f"levels 0 to {limit}"
    intro = ("\nWritten by `run_coherence.py`: the acceptance tests of each coverage record "
             f"row due over {where}, each run alone with `coherence.json`'s `coverage_tests` "
             "command at the commit `## Commits` names.\n")
    if not isinstance(settings, dict) or not all(settings.get(key) for key in
                                                 ("command", "ran", "skipped")):
        intro += ("\n`coherence.json`'s `coverage_tests` lacks a `command`, `ran` or `skipped`, "
                  "so every test is `missing`.\n")
    table = "\n| Obligation | Tests | Result |\n| --- | --- | --- |\n" + "".join(lines)
    return intro + table, unmet


def run_milestone(command: str, run: Runner) -> tuple[int, str, str]:
    """Run a speed milestone with ``--summary`` and return its code, output
    and per-area table, one heading level down, so it sits in ``## Results``."""
    handle, path = tempfile.mkstemp(suffix=".md")
    os.close(handle)
    try:
        code, output = run(f"{command} --summary {shlex.quote(path)}")
        table = Path(path).read_text(encoding="utf-8")
    finally:
        os.unlink(path)
    table = re.sub(r"(?m)^(#{2,5}) ", lambda m: "#" + m[1] + " ", table)
    return code, output, table


def job_minutes(job: dict) -> str:
    """A finished job's minutes, rounded up, or ``-``."""
    start, end = job.get("startedAt"), job.get("completedAt")
    if not start or not end:
        return "-"
    seconds = (datetime.fromisoformat(end.replace("Z", "+00:00"))
               - datetime.fromisoformat(start.replace("Z", "+00:00"))).total_seconds()
    return str(max(0, math.ceil(seconds / 60)))


def legs_section(runs: list[dict], nightly: dict | None) -> tuple[str, list[str]]:
    """``## CI legs`` from the checkpoint's runs in order, and each leg that hasn't passed.

    A leg's latest result is its unskipped job that started last. A job
    every run skipped, such as a failure report job, is listed as skipped
    and fails nothing. A matrix job a rerun left empty keeps its
    unexpanded ``${{ }}`` name and is left out.
    """
    latest: dict[str, tuple[dict, dict]] = {}
    for run in runs:
        for job in run.get("jobs") or []:
            name = job["name"]
            if "${{" in name:
                continue
            if name not in latest or job.get("conclusion") != "skipped" and (
                    latest[name][0].get("conclusion") == "skipped"
                    or (job.get("startedAt") or "") >= (latest[name][0].get("startedAt") or "")):
                latest[name] = (job, run)
    rows, failed = [], []
    for name, (job, run) in latest.items():
        result = job.get("conclusion") or "pending"
        if result not in ("success", "skipped"):
            failed.append(name)
        rows.append(f"| {name} | {result} | {job_minutes(job)} "
                    f"| [{run['databaseId']}]({run['url']}) | `{run['headSha']}` |\n")
    text = ("\nWritten by `run_coherence.py --legs`. Each checkpoint leg's latest result:\n\n"
            "| Leg | Result | Minutes | Run | Commit |\n| --- | --- | --- | --- | --- |\n"
            + "".join(rows))
    if nightly is None:
        return text + "\nNo scheduled nightly run yet.\n", failed
    text += (f"\nThe latest scheduled nightly run, as it is: [{nightly['databaseId']}]"
             f"({nightly['url']}) at `{nightly['headSha']}`.\n\n"
             "| Leg | Result | Minutes |\n| --- | --- | --- |\n")
    text += "".join(f"| {job['name']} | {job.get('conclusion') or 'pending'} | {job_minutes(job)} |\n"
                    for job in nightly.get("jobs") or [])
    return text, failed


def replace_section(text: str, heading: str, body: str) -> str:
    """``text`` with the body of its ``## heading`` section set to ``body``."""
    lines = text.splitlines(keepends=True)
    start = next((i for i, line in enumerate(lines) if line.rstrip("\n") == f"## {heading}"), None)
    if start is None:
        return text.rstrip("\n") + f"\n\n## {heading}\n" + body
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    rest = "".join(lines[end:])
    return "".join(lines[:start + 1]) + body + ("\n" + rest if rest else "")


def record_legs(docs: Path, task: str, run_ids: list[str], view: View = gh_view,
                latest: Callable[[str], str | None] = gh_latest,
                has_code: Callable[[str, str, Path], str | None] = git_code) -> int:
    """Write the report's ``## CI legs`` from ``run_ids`` and return the exit code."""
    report = docs / "validation" / report_name(docs, task)
    if not run_ids:
        raise ValueError("--legs needs at least one run ID")
    if not report.is_file():
        raise ValueError(f"{report}: run the commands first, without --legs")
    text = report.read_text(encoding="utf-8")
    match = TRACKER.search(text)
    if not match:
        raise ValueError(f"{report}: '## Commits' names no '- Tracker:' commit")
    try:
        workflow = json.loads((docs / "coherence.json").read_text(encoding="utf-8")).get(
            "nightly", NIGHTLY)
    except (OSError, ValueError, AttributeError) as error:
        raise ValueError(f"{docs / 'coherence.json'}: {error}") from error
    runs = [view(run_id) for run_id in run_ids]
    for run in runs:
        if run.get("event") != "workflow_dispatch":
            raise ValueError(f"run {run['databaseId']} is a {run.get('event')} run; pass only "
                             "runs dispatched with fuzz=checkpoint")
    nightly_id = latest(workflow)
    body, failed = legs_section(runs, view(nightly_id) if nightly_id else None)
    report.write_text(replace_section(text, "CI legs", body), encoding="utf-8")
    code = 0
    for run in runs:
        why = has_code(match[1], run["headSha"], docs / "validation")
        if why:
            print(f"{report}: run {run['databaseId']} is at {run['headSha']}, which {why}")
            code = 1
    for name in failed:
        print(f"{report}: leg '{name}' has no passing result; rerun it alone")
        code = 1
    print(f"Wrote {report}'s CI legs from {len(runs)} run(s).")
    return code


def main(argv: list[str]) -> int:
    if len(argv) < 2 or (len(argv) > 2 and argv[2] != "--legs"):
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    try:
        if len(argv) > 2:
            return record_legs(Path(argv[0]), argv[1], argv[3:])
        return coherence(Path(argv[0]), argv[1])
    except subprocess.CalledProcessError as error:
        print(f"{shlex.join(error.cmd)} failed: {error.stderr}", file=sys.stderr)
        return 2
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
