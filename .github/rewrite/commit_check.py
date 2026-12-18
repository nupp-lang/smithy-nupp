#!/usr/bin/env python3
"""Run a rewrite's checks on every commit, from the pre-commit hook.

    python3 .github/rewrite/commit_check.py DOCS

The setup's ``.githooks/pre-commit`` runs it, once ``git config
core.hooksPath .githooks`` is set in a checkout. When the rewrite's folder
DOCS, ``rewrite``, has a ``check.json``, it runs each step whose ``command`` is
set, from the top of the checkout, and refuses the commit when one fails. A
step with no command yet is skipped and named. It also refuses a commit
whose working tree has unstaged changes, so the checked tree is the
committed tree.

``check.json`` holds ``{"env": {...}, "steps": [{"name": ..., "command":
...}]}``. Set each step's command as soon as the code it runs exists.

Uses only the Python standard library.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Callable

Run = Callable[..., subprocess.CompletedProcess]

# The variables that point git at a repository; a step finds its own from its cwd.
GIT_LOCATION = frozenset({"GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_PREFIX",
                          "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY",
                          "GIT_ALTERNATE_OBJECT_DIRECTORIES"})
TAIL = 40


def unstaged(root: Path, run: Run = subprocess.run) -> list[str]:
    """Changes the commit would not hold: unstaged edits and untracked files."""
    out = run(["git", "-C", str(root), "status", "--porcelain", "--untracked-files=normal"],
              capture_output=True, text=True, check=True).stdout
    return [line for line in out.splitlines() if line[1:2] not in (" ", "") or line.startswith("??")]


def run_steps(root: Path, config: dict[str, Any], run: Run = subprocess.run,
              path: str | None = None) -> list[dict[str, Any]]:
    """Each step's result: name, status (pass, fail or skip) and detail.
    ``{check_json}`` in a command is the path of the ``check.json`` it is from."""
    # No step leaves __pycache__ in the tree, which would refuse the next commit.
    # Git sets GIT_DIR and GIT_INDEX_FILE for a hook; a step's tests that run git
    # in a scratch repository would inherit them and write to this one instead.
    inherited = {k: v for k, v in os.environ.items() if k not in GIT_LOCATION}
    env = {**inherited, "PYTHONDONTWRITEBYTECODE": "1",
           **{k: str(v) for k, v in config.get("env", {}).items()}}
    # A step's bare `python3` is the interpreter that runs this script, which
    # the hook picked as 3.10 or newer; a machine's own python3 may be older.
    with tempfile.TemporaryDirectory() as shim:
        Path(shim, "python3").symlink_to(sys.executable)
        env["PATH"] = os.pathsep.join([shim, env.get("PATH", os.defpath)])
        return _run_each(root, config, run, path, env)


def _run_each(root: Path, config: dict[str, Any], run: Run, path: str | None,
              env: dict[str, str]) -> list[dict[str, Any]]:
    results = []
    for step in config.get("steps", []):
        command = step.get("command")
        if command and path is not None:
            command = command.replace("{check_json}", path)
        if not command:
            results.append({"name": step["name"], "status": "skip", "detail": "no command yet"})
            continue
        started = time.monotonic()
        done = run(command, shell=True, cwd=root, env=env, capture_output=True, text=True)
        output = (done.stdout + done.stderr).strip().splitlines()
        results.append({
            "name": step["name"],
            "status": "fail" if done.returncode else "pass",
            "detail": (output[-1] if output and done.returncode else
                       f"{time.monotonic() - started:.1f}s"),
            # A red step's last lines, which say what to fix.
            "output": output[-TAIL:-1] if done.returncode else [],
        })
    return results


def main(argv: list[str], root: Path | None = None, run: Run = subprocess.run) -> int:
    if len(argv) != 1:
        print(__doc__.strip().splitlines()[2].strip(), file=sys.stderr)
        return 2
    if root is None:
        root = Path(run(["git", "rev-parse", "--show-toplevel"], capture_output=True,
                        text=True, check=True).stdout.strip())
    if dirty := unstaged(root, run):
        print("commit check: stage or stash every change first, so the checked tree is "
              "the committed tree:\n" + "\n".join(dirty[:10]), file=sys.stderr)
        return 1
    failed = False
    for path in [p for p in [root / argv[0] / "check.json"] if p.is_file()]:
        config = json.loads(path.read_text(encoding="utf-8"))
        for result in run_steps(root, config, run, path.relative_to(root).as_posix()):
            for line in result.get("output", []):
                print(f"      {line}")
            print(f"{result['status']:4}  {result['name']}: {result['detail']}")
            failed |= result["status"] == "fail"
    if failed:
        print("commit check: a check is red; fix it or revert it, and never commit red.",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
