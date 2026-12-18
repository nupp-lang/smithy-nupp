#!/usr/bin/env python3
"""Check that a CI runner has what the rewrite's CI needs.

Usage: check_runner.py NEEDS [--settings]

NEEDS is ``.github/rewrite/runner.json``:

    {
      "runners": ["self-hosted-linux", "windows-latest"],
      "toolchains": [{"command": "go version", "expect": "go1.24"}],
      "reach": [{"url": "https://proxy.golang.org", "or_path": "tools/vendor"}],
      "programs": ["gcc"],
      "checkouts": [{"env": "REWRITE_CASES", "commit": "<40-character SHA>",
                     "runners": ["self-hosted-linux"]}]
    }

- ``runners``: the runner labels the CI jobs use; the workflow runs this check
  on each.
- ``toolchains``: each command, as CI runs it, and text its output must hold,
  such as the pinned toolchain version.
- ``reach``: each URL the CI downloads from, such as a module or tool proxy.
  Any HTTP answer counts; no answer fails. With ``or_path``, a vendored copy at
  that path in the checkout passes with no network.
- ``programs``: each program the CI steps call, such as a C compiler.
- ``checkouts`` (optional): each outside Git checkout the CI reads at run
  time, such as the shared case suites, as the environment variable that
  names its path, the commit it must be at and the runner labels that must
  have it. The workflow names the label it runs on in ``RUNNER_LABEL``; with
  none set, as on a person's machine, every checkout is checked.

With --settings it prints only ``runners=<JSON list>`` for the workflow. The
setup PR runs this check, so a runner that lacks something fails there, not in
a task PR. A ``TBD`` left in the file fails.

This file is copied from the rewrite guide into each tracker and uses only the
Python standard library.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable, Mapping

FIELDS = {"runners", "toolchains", "reach", "programs"}
# A runner.json written before ``checkouts`` existed still checks.
OPTIONAL = {"checkouts"}
SHA = re.compile(r"^[0-9a-f]{40}$")
ENV = re.compile(r"^[A-Z][A-Z0-9_]*$")


def checkout_head(path: str) -> str | None:
    """The commit the Git checkout at ``path`` is at, or None."""
    try:
        done = subprocess.run(["git", "-C", path, "rev-parse", "HEAD"],
                              capture_output=True, text=True, timeout=60, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def run_command(command: str) -> str:
    result = subprocess.run(
        shlex.split(command), capture_output=True, text=True, timeout=120, check=False
    )
    return result.stdout + result.stderr


def reachable(url: str) -> str | None:
    """None when the host answers, else why it didn't."""
    try:
        urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=15).close()
    except urllib.error.HTTPError:
        return None
    except (urllib.error.URLError, OSError) as error:
        return str(getattr(error, "reason", error))
    return None


def validate(needs: Any) -> list[str]:
    """The shape problems of a ``runner.json`` value, and each TBD left in it."""
    if not isinstance(needs, dict) or not FIELDS <= set(needs) <= FIELDS | OPTIONAL:
        return [f"expected the fields {', '.join(sorted(FIELDS))}, and optionally "
                f"{', '.join(sorted(OPTIONAL))}"]
    errors = []
    runners = needs["runners"]
    if not runners or not all(isinstance(r, str) and r for r in runners):
        errors.append("runners: name at least one runner label")
    for i, item in enumerate(needs["toolchains"]):
        if not isinstance(item, dict) or set(item) != {"command", "expect"}:
            errors.append(f"toolchains[{i}]: expected a command and an expect")
    for i, item in enumerate(needs["reach"]):
        if not isinstance(item, dict) or set(item) != {"url", "or_path"}:
            errors.append(f"reach[{i}]: expected a url and an or_path")
    if not all(isinstance(p, str) and p for p in needs["programs"]):
        errors.append("programs: name each program")
    checkouts = needs.get("checkouts", [])
    if not isinstance(checkouts, list):
        errors.append("checkouts: a list")
        checkouts = []
    for i, item in enumerate(checkouts):
        if (not isinstance(item, dict) or set(item) != {"env", "commit", "runners"}
                or not ENV.match(str(item["env"])) or not SHA.match(str(item["commit"]))
                or not isinstance(item["runners"], list) or not item["runners"]
                or not set(item["runners"]) <= set(runners if isinstance(runners, list) else [])):
            errors.append(f"checkouts[{i}]: expected an env variable name, a full commit SHA "
                          "and the runner labels, from runners, that need it")
    if not errors and "TBD" in json.dumps(needs):
        errors.append("replace each TBD with what the CI needs")
    return errors


def check(
    needs: dict[str, Any],
    root: Path,
    run: Callable[[str], str] = run_command,
    reach: Callable[[str], str | None] = reachable,
    which: Callable[[str], str | None] = shutil.which,
    env: Mapping[str, str] = os.environ,
    head: Callable[[str], str | None] = checkout_head,
) -> list[str]:
    """What this runner lacks, one line each."""
    problems = validate(needs)
    if problems:
        return problems
    for item in needs["toolchains"]:
        tool = (shlex.split(item["command"]) or [""])[0]
        if which(tool) is None:
            problems.append(
                f"toolchain: `{tool}` is not on this runner's PATH; a self-hosted runner uses "
                "the PATH of the shell that started it, so add the toolchain's folder to the "
                "runner's `.path` file, or start `run.sh` with it on PATH, and restart the runner"
            )
            continue
        try:
            output = run(item["command"])
        except (OSError, subprocess.SubprocessError) as error:
            problems.append(f"toolchain: `{item['command']}` failed to run ({error})")
            continue
        if item["expect"] not in output:
            first = output.strip().splitlines()[:1] or ["no output"]
            problems.append(
                f"toolchain: `{item['command']}` printed {first[0]!r}, without {item['expect']!r}"
            )
    for item in needs["reach"]:
        if item["or_path"] and (root / item["or_path"]).exists():
            continue
        if (why := reach(item["url"])) is not None:
            vendored = f", and `{item['or_path']}` is missing" if item["or_path"] else ""
            problems.append(f"reach: {item['url']} doesn't answer ({why}){vendored}")
    for program in needs["programs"]:
        if which(program) is None:
            problems.append(f"program: `{program}` is not on PATH")
    label = env.get("RUNNER_LABEL")
    for item in needs.get("checkouts", []):
        if label and label not in item["runners"]:
            continue
        path = env.get(item["env"])
        if not path:
            problems.append(f"checkout: {item['env']} is unset")
        elif (at := head(path)) is None:
            problems.append(f"checkout: {item['env']} names no Git checkout")
        elif at != item["commit"]:
            problems.append(f"checkout: {item['env']} is at {at}, not {item['commit']}")
    return problems


def main(argv: list[str]) -> int:
    if not argv or len(argv) > 2 or (len(argv) == 2 and argv[1] != "--settings"):
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    path = Path(argv[0])
    try:
        needs = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        print(f"{path}: can't read it ({error})")
        return 1
    if len(argv) == 2:
        if not isinstance(needs, dict) or not isinstance(needs.get("runners"), list) or not needs["runners"]:
            print(f"{path}: runners: name at least one runner label", file=sys.stderr)
            return 1
        print(f"runners={json.dumps(needs['runners'])}")
        return 0
    problems = check(needs, Path.cwd())
    for problem in problems:
        print(f"{path}: {problem}")
    if problems:
        print(f"{len(problems)} problem(s): fix the runner or {path} before the setup PR lands.", file=sys.stderr)
        return 1
    print("The runner has what the CI needs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
