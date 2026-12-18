#!/usr/bin/env python3
"""Run a PR's oracle differential or fuzz cases inside a hard time cap.

Usage: run_capped.py CHECK_JSON LEG [--base REF] [--all] [--out PATH]

LEG is a key of the ``"author"`` block of a rewrite's ``check.json``,
``differential`` or ``fuzz``:

    "differential": {
      "list": "<prints one case per line: <case> <path>[,<path>...]>",
      "run": "<runs one case: {case}, {path} and {seconds} are filled in>",
      "build": "<builds the oracle side once per base commit, or null>",
      "skip": {"<case>": "<why, naming the task that fixes it>"},
      "cap_seconds": 60
    }

On a PR, cases whose paths hold a file the PR changes run first, in name
order, then every other case in a rotating order that starts at a place
--seed picks, the PR head in CI, so each push starts elsewhere and over
many heads every case runs. The whole leg
stops at ``cap_seconds``, 60 at most, and prints each case it did not
reach. A fuzz leg gives each case ``{seconds}``: the cap split evenly over
the cases it can reach, less ``startup_seconds`` (2 by default) for each run's build, never
under ``floor_seconds`` (1 by default). With --all, as a checkpoint or the
nightly run uses, every differential case runs with no total cap; the list
gets 60 seconds and each case ``case_timeout_seconds`` (600 by default).

``build`` runs only when ``<cache>/<base>/<leg>.built`` is missing, the cache
being ``REWRITE_ORACLE_CACHE`` or a folder per checkout under ``~/.cache``, so CI caches the oracle build by base commit, and is bounded by
``build_timeout_seconds`` (600 by default).

A skipped case is never hidden: a PR lists each one with its reason, and
--all runs it too and prints its result. A skip with no reason, or for a
case the list doesn't print, fails. With --all, a skipped case that passes
fails, so the skip is removed.

The result goes to --out as JSON for the review's brief. A leg with no
``list`` or ``run`` yet is ``not-run``, which the review covers.

Uses only the Python standard library.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

# A sibling import writes no __pycache__ into the checkout.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_pr  # noqa: E402

MAX_CAP = 60
# With --all: each case's and the list's bound, so no run is unbounded.
ALL_CASE_TIMEOUT = 600
LIST_TIMEOUT = 60


def cache_dir(root: Path) -> Path:
    """Where oracle builds are marked, outside the checkout so the commit hook
    sees no untracked file: ``REWRITE_ORACLE_CACHE``, or a folder per checkout
    under the user's cache."""
    if os.environ.get("REWRITE_ORACLE_CACHE"):
        return Path(os.environ["REWRITE_ORACLE_CACHE"])
    home = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    return home / "rewrite-oracle" / hashlib.sha256(str(root.resolve()).encode()).hexdigest()[:12]
TAIL = 15


@dataclass
class Outcome:
    code: int | None  # None: cut off by the cap
    output: str
    seconds: float


Runner = Callable[[str, float | None], Outcome]
Clock = Callable[[], float]


def shell(command: str, timeout: float | None) -> Outcome:
    """Run one command; past ``timeout``, its whole process group is killed."""
    started = time.monotonic()
    code, out = check_pr.run_bounded(command, timeout)
    return Outcome(code, out, time.monotonic() - started)


def parse_cases(text: str) -> list[tuple[str, list[str]]]:
    cases = []
    for line in text.splitlines():
        parts = line.split(None, 1)
        if not parts or parts[0].startswith("#"):
            continue
        paths = [p.strip().strip("/") for p in (parts[1].split(",") if len(parts) > 1 else [])]
        cases.append((parts[0], [p for p in paths if p]))
    return cases


def touches(paths: list[str], changed: list[str]) -> bool:
    for path in paths:
        prefix = "" if path in (".", "") else path + "/"
        if any(f == path or f.startswith(prefix) for f in changed):
            return True
    return False


def order(cases: list[tuple[str, list[str]]], changed: list[str], base: str) -> list[str]:
    """Touched cases in name order, then the rest from a place the base picks."""
    touched = sorted(c for c, paths in cases if touches(paths, changed))
    rest = sorted(c for c, paths in cases if c not in touched)
    if rest:
        start = int(hashlib.sha256(base.encode()).hexdigest()[:8], 16) % len(rest)
        rest = rest[start:] + rest[:start]
    return touched + rest


def fill(template: str, case: str, paths: list[str], seconds: float | int) -> str:
    return (template.replace("{case}", case).replace("{path}", paths[0] if paths else ".")
            .replace("{seconds}", str(seconds)))


def run_leg(name: str, config: dict[str, Any], changed: list[str], base: str, every: bool,
            root: Path, run: Runner = shell, clock: Clock = time.monotonic,
            seed: str | None = None) -> dict[str, Any]:
    result: dict[str, Any] = {"leg": name, "mode": "all" if every else "pr", "status": "pass",
                              "passed": [], "failed": [], "cut": [], "not_reached": [],
                              "skipped": [], "problems": [], "seconds": 0.0}
    if every and name == "fuzz":
        result["status"] = "fail"
        result["problems"].append("fuzz: --all is the differential's; checkpoints and the "
                                  "nightly run keep their own fuzz script")
        return result
    if not config.get("list") or not config.get("run"):
        result["status"] = "not-run"
        result["problems"].append(f"{name}: set 'list' and 'run' in check.json's author block")
        return result
    cap = min(float(config.get("cap_seconds", MAX_CAP)), MAX_CAP)
    floor = float(config.get("floor_seconds", 1))
    started = clock()
    if config.get("build"):
        marker = cache_dir(root) / base / f"{name}.built"
        if not marker.is_file():
            built = run(config["build"], float(config.get("build_timeout_seconds", 600)))
            if built.code != 0:
                result["status"] = "fail"
                result["problems"].append(
                    f"{name}: the oracle build failed or ran past its timeout:\n"
                    + tail(built.output))
                return result
            marker.parent.mkdir(parents=True, exist_ok=True)
            marker.write_text(base + "\n", encoding="utf-8")
        result["build_seconds"] = round(clock() - started, 1)
    # The cap covers listing and every case; only the cached build is outside it.
    case_start = clock()
    listed = run(config["list"], LIST_TIMEOUT if every else cap)
    if listed.code != 0:
        result["status"] = "fail"
        result["problems"].append(f"{name}: the list command failed:\n" + tail(listed.output))
        return result
    cases = parse_cases(listed.output)
    paths = dict(cases)
    skips = config.get("skip") or {}
    for case, why in sorted(skips.items()):
        if not str(why or "").strip():
            result["problems"].append(f"{name}: skip '{case}' gives no reason; name the task "
                                      "that fixes it")
        if case not in paths:
            result["problems"].append(f"{name}: skip '{case}' names no listed case; remove it")
    queue = order(cases, changed, seed or base)
    touched = {c for c, p in cases if touches(p, changed)}
    result["touched"] = sorted(touched)
    if not every:
        result["skipped"] = [{"case": c, "why": skips[c]} for c in queue if c in skips]
        queue = [c for c in queue if c not in skips]
    share = None
    if name == "fuzz" and queue:
        # Each run's build and start, held back so the first share fits too.
        startup = float(config.get("startup_seconds", 2))
        reach = max(1, min(len(queue), int(cap // (floor + startup))))
        share = max(int(floor), int(cap // reach - startup))
    # A fuzz run's build and start take time beyond its {seconds}; the
    # largest seen so far comes off the last share, so it fits the cap.
    overhead = 0.0
    for case in queue:
        left = None if every else cap - (clock() - case_start)
        if left is not None and left <= 0:
            result["not_reached"].append(case)
            continue
        if share is not None:
            seconds = min(share, max(int(floor), int(left - max(overhead, startup))))
        else:
            seconds = int(left) if left is not None else 0
        command = fill(config["run"], case, paths.get(case, []), max(1, seconds))
        timeout = None if left is None else max(left, 0.001)
        if every:
            timeout = float(config.get("case_timeout_seconds", ALL_CASE_TIMEOUT))
        outcome = run(command, timeout)
        if share is not None and outcome.code is not None:
            overhead = max(overhead, outcome.seconds - seconds)
        entry = {"case": case, "seconds": round(outcome.seconds, 1)}
        if outcome.code is None:
            result["cut" if not every else "failed"].append(
                {**entry, "output": tail(outcome.output) if every else ""})
        elif outcome.code == 0:
            if every and case in skips:
                result["problems"].append(f"{name}: skipped case '{case}' passes; remove its skip")
                result["skipped"].append({"case": case, "why": skips[case], "result": "pass"})
            else:
                result["passed"].append(case)
        elif every and case in skips:
            result["skipped"].append({"case": case, "why": skips[case], "result": "fail"})
        else:
            result["failed"].append({**entry, "command": command, "output": tail(outcome.output)})
    result["seconds"] = round(clock() - case_start, 1)
    if result["failed"] or result["problems"]:
        result["status"] = "fail"
    return result


def tail(text: str) -> str:
    return "\n".join(text.strip().splitlines()[-TAIL:])


def render(result: dict[str, Any]) -> str:
    leg = result["leg"]
    lines = [f"{leg}: {result['status']}, {len(result['passed'])} passed, "
             f"{len(result['failed'])} failed in {result['seconds']}s"
             + (f" (oracle build {result['build_seconds']}s)" if "build_seconds" in result else "")]
    for problem in result["problems"]:
        lines.append(f"  {problem}")
    for failed in result["failed"]:
        lines.append(f"  FAIL {failed['case']}: rerun with: {failed.get('command', '')}")
        lines.extend("    " + line for line in failed.get("output", "").splitlines())
    for cut in result["cut"]:
        lines.append(f"  cut at the cap: {cut['case']}")
    if result["not_reached"]:
        touched = [c for c in result["not_reached"] if c in result.get("touched", [])]
        lines.append(f"  not reached in the cap: {len(result['not_reached'])} case(s)"
                     + (f", {len(touched)} of them in changed areas: " + ", ".join(touched)
                        if touched else ""))
        lines.extend(f"    {case}" for case in result["not_reached"])
    for skip in result["skipped"]:
        lines.append(f"  skipped {skip['case']}: {skip['why']}"
                     + (f" (ran: {skip['result']})" if "result" in skip else ""))
    return "\n".join(lines)


def changed_files(base: str, root: Path) -> list[str]:
    done = subprocess.run(["git", "-C", str(root), "diff", "--name-only", base],
                          capture_output=True, text=True, check=True)
    return done.stdout.splitlines()


def main(argv: list[str], root: Path | None = None, run: Runner = shell,
         changed: list[str] | None = None, clock: Clock = time.monotonic) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("check_json")
    parser.add_argument("leg", choices=["differential", "fuzz"])
    parser.add_argument("--base", default="")
    parser.add_argument("--seed", help="where the rotation starts; the PR head, so each push "
                        "and each PR starts elsewhere (the base by default)")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--out")
    args = parser.parse_args(argv)
    root = root or Path.cwd()
    try:
        config = json.loads(Path(args.check_json).read_text(encoding="utf-8"))
        if changed is None:
            changed = [] if args.all or not args.base else changed_files(args.base, root)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"run_capped: {error}", file=sys.stderr)
        return 2
    leg = (config.get("author") or {}).get(args.leg) or {}
    result = run_leg(args.leg, leg, changed, args.base or "head", args.all, root, run, clock,
                     args.seed)
    print(render(result))
    if args.out:
        (root / args.out).parent.mkdir(parents=True, exist_ok=True)
        (root / args.out).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return 1 if result["status"] == "fail" else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
