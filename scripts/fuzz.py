#!/usr/bin/env python3
"""The nightly and checkpoint fuzz: every target the "list" of a check
file's author fuzz block prints, each run with its "run" command.

Usage: FUZZ=long|checkpoint python3 scripts/fuzz.py CHECK_JSON [--root DIR]

CHECK_JSON is relative to DIR, the checkout's top by default.

The list prints one target per line, "<case> [<path>[,<path>...]]", and the
run command's {case}, {path} and {seconds} are filled as
.github/rewrite/run_capped.py fills them: {path} is the first path, or "."
with none. FUZZ=long, the nightly's default, gives each target 300 seconds;
FUZZ=checkpoint splits 60 seconds over all of them, at least 1 each. Each
run gets its seconds plus 120 before it is stopped. With no list or run
yet it says so and exits 0. A list that exits non-zero fails the leg with
the list's exit status; a failing or stopped target fails it with 1.
"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path


def capped():
    """run_capped.py's own parse_cases and fill, from this checkout, so both
    legs read a list alike."""
    here = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location("run_capped", here / ".github" / "rewrite" / "run_capped.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["run_capped"] = module
    spec.loader.exec_module(module)
    return module


def main(argv: list[str]) -> int:
    if len(argv) == 1:
        check, root = argv[0], Path(__file__).resolve().parents[1]
    elif len(argv) == 3 and argv[1] == "--root":
        check, root = argv[0], Path(argv[2])
    else:
        print("fuzz.py: usage: fuzz.py CHECK_JSON [--root DIR]", file=sys.stderr)
        return 2
    leg = json.loads((root / check).read_text(encoding="utf-8"))["author"]["fuzz"]
    if not leg.get("list") or not leg.get("run"):
        print(f"fuzz.py: no fuzz targets yet: {check} has no fuzz list or run")
        return 0
    listed = subprocess.run(leg["list"], shell=True, cwd=root, capture_output=True, text=True)
    if listed.returncode != 0:
        print(f"fuzz.py: FAIL the fuzz list exited {listed.returncode}: {listed.stderr.strip()[-500:]}", file=sys.stderr)
        return listed.returncode
    tools = capped()
    cases = tools.parse_cases(listed.stdout)
    if not cases:
        print("fuzz.py: the fuzz list printed no targets")
        return 0
    mode = os.environ.get("FUZZ") or "long"
    if mode == "long":
        seconds = 300
    elif mode == "checkpoint":
        seconds = max(1, 60 // len(cases))
    else:
        print("fuzz.py: FUZZ is long or checkpoint", file=sys.stderr)
        return 2
    failed = 0
    for case, paths in cases:
        command = tools.fill(leg["run"], case, paths, seconds)
        try:
            code = subprocess.run(command, shell=True, cwd=root, timeout=seconds + 120).returncode
        except subprocess.TimeoutExpired:
            code = -1
        if code == 0:
            print(f"fuzz.py: pass {case}")
        else:
            print(f"fuzz.py: FAIL {case} ({'stopped' if code == -1 else f'exit {code}'})", file=sys.stderr)
            failed = 1
    return failed


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
