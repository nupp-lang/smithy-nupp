#!/usr/bin/env python3
"""Run the author-side checks on one head and write what the review reads.

Usage: author_checks.py CHECK_JSON [--base REF] [--out DIR] [--fast]

Runs each entry of the ``"checks"`` list in ``check.json``'s ``"author"``
block from the top of the checkout:

    {"name": "pr text", "command": "python3 ... --base {base}", "fast": true,
     "timeout_seconds": 30}

``{base}``, ``{head}``, ``{check_json}``, ``{out}`` and ``{docs}`` (the rewrite's
folder) are filled in. BASE defaults to the merge base with
``origin/HEAD``, and DIR to a new temporary folder, so the hook leaves
nothing in the tree. A check with no
command yet is ``not run``; one past its timeout is cut and fails. With
--fast only the ``fast`` checks run, as before a push. Then it fails when
the checks left a tracked file changed or an untracked file behind.

It writes ``DIR/author-checks.md``, a table of each check's result, time
and what did not run, and appends it to ``$GITHUB_STEP_SUMMARY`` when set;
the workflow uploads DIR as the run's ``author-checks`` artifact.
The review's brief reads that table: it does not re-check what a passing
check covers, and covers what a check did not run.

Uses only the Python standard library.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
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

TAIL = 20
MAX_TIMEOUT = 660  # a new base's oracle build (600 s) and its 60 s of cases

Run = Callable[[str, float], tuple[int | None, str, float]]


def shell(root: Path) -> Run:
    def run(command: str, timeout: float) -> tuple[int | None, str, float]:
        started = time.monotonic()
        # Past its timeout the check's whole process group is killed; what it
        # printed so far is kept.
        code, out = check_pr.run_bounded(command, timeout, root,
                                         {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        return code, out, time.monotonic() - started
    return run


def leftovers(root: Path) -> str:
    """Each changed or untracked path, with its content's hash, so a check
    that changes an already changed file is caught too."""
    lines = []
    out = subprocess.run(["git", "-C", str(root), "status", "--porcelain", "--untracked-files=all"],
                         capture_output=True, text=True, check=True).stdout
    for line in out.splitlines():
        file = root / line[3:].split(" -> ")[-1]
        digest = hashlib.sha256(file.read_bytes()).hexdigest()[:12] if file.is_file() else "-"
        lines.append(f"{line}\t{digest}")
    return "\n".join(lines)


def detail(out_dir: Path, name: str) -> str:
    """What a capped leg did not run, from the JSON it wrote."""
    path = out_dir / f"{name}.json"
    if not path.is_file():
        return ""
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("status") == "not-run":
        return "; ".join(data.get("problems") or []) or "no command yet"
    parts = []
    if data.get("passed") is not None and "fails_on_base" not in data:
        parts.append(f"{len(data.get('passed', []))} passed")
    if data.get("fails_on_base") is not None:
        parts.append(f"{len(data['fails_on_base'])} fail on base")
    for key, label in (("not_reached", "not reached"), ("cut", "cut at the cap"),
                       ("skipped", "skipped"), ("exempt", "exempt")):
        items = data.get(key) or []
        if items:
            names = [i if isinstance(i, str) else i.get("case") or i.get("test") for i in items]
            parts.append(f"{len(items)} {label}: " + ", ".join(names[:20])
                         + (" ..." if len(names) > 20 else ""))
    return "; ".join(parts)


def run_checks(config: dict[str, Any], values: dict[str, str], fast: bool, run: Run,
               out_dir: Path) -> list[dict[str, Any]]:
    results = []
    for check in config.get("checks", []):
        name = check["name"]
        if fast and not check.get("fast"):
            continue
        command = check.get("command")
        if not command:
            results.append({"name": name, "status": "not run", "seconds": 0.0,
                            "detail": "no command yet", "output": ""})
            continue
        for key, value in values.items():
            command = command.replace("{" + key + "}", value)
        timeout = min(float(check.get("timeout_seconds", 120)), MAX_TIMEOUT)
        saved = out_dir / f"{check['result']}.json" if check.get("result") else None
        if saved is not None and saved.is_file():
            saved.unlink()  # an earlier run's result must not stand for this one
        code, output, seconds = run(command, timeout)
        status = ("fail" if code is None or code == 1 else
                  "pass" if code == 0 else "error")
        if status == "pass" and saved is not None and saved.is_file() and json.loads(
                saved.read_text(encoding="utf-8")).get("status") == "not-run":
            status = "not run"
        lines = output.strip().splitlines()
        if code is None:
            note = f"cut at its {timeout:.0f}s timeout"
        elif any(line.startswith("not run") for line in lines) and code == 0:
            note = "; ".join(line for line in lines if line.startswith("not run"))
        else:
            note = ""
        extra = detail(out_dir, check.get("result", "")) if check.get("result") else ""
        results.append({"name": name, "status": status, "seconds": round(seconds, 1),
                        "detail": "; ".join(p for p in (note, extra) if p),
                        "output": "\n".join(lines[-TAIL:]) if status != "pass" else ""})
    return results


def table(results: list[dict[str, Any]], head: str, base: str) -> str:
    rows = "".join(f"| {r['name']} | {r['status']} | {r['seconds']}s | "
                   f"{r['detail'].replace('|', '/') or '-'} |\n" for r in results)
    text = (f"## Author checks\n\nHead `{head}`, base `{base}`.\n\n"
            "| Check | Result | Time | Not run or skipped |\n| --- | --- | --- | --- |\n" + rows)
    for r in results:
        if r["output"]:
            text += f"\n### {r['name']}: {r['status']}\n\n```\n{r['output']}\n```\n"
    return text


def main(argv: list[str], root: Path | None = None, run: Run | None = None,
         status: Callable[[], str] | None = None, head: str | None = None,
         env: dict[str, str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("check_json")
    parser.add_argument("--base")
    parser.add_argument("--head", help="the PR head, when the checkout is a merge commit")
    parser.add_argument("--out")
    parser.add_argument("--fast", action="store_true")
    args = parser.parse_args(argv)
    root = root or Path.cwd()
    env = os.environ if env is None else env
    docs = Path(args.check_json).parent
    args.out = args.out or tempfile.mkdtemp(prefix="author-checks-")
    out_dir = root / args.out
    try:
        args.base = args.base or check_pr.merge_base(check_pr.run_git(root))
        config = json.loads((root / args.check_json).read_text(encoding="utf-8")).get("author") or {}
        before = (status or (lambda: leftovers(root)))()
        head = head or args.head
        if head is None:
            head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"],
                                  capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"author_checks: {error}", file=sys.stderr)
        return 2
    out_dir.mkdir(parents=True, exist_ok=True)
    values = {"base": args.base, "head": head, "check_json": args.check_json, "out": args.out,
              "docs": docs.as_posix()}
    results = run_checks(config, values, args.fast, run or shell(root), out_dir)
    after = (status or (lambda: leftovers(root)))()
    left = sorted(set(after.splitlines()) - set(before.splitlines()))
    # The checks' own output lives under --out.
    left = [line for line in left if not line[3:].startswith(args.out.rstrip("/"))]
    if left:
        results.append({"name": "clean tree", "status": "fail", "seconds": 0.0,
                        "detail": "the checks left files: ignore or delete what they write",
                        "output": "\n".join(line.split("\t")[0] for line in left[:TAIL])})
    text = table(results, head, args.base)
    (out_dir / "author-checks.md").write_text(text, encoding="utf-8")
    (out_dir / "author-checks.json").write_text(json.dumps(results, indent=2) + "\n",
                                                encoding="utf-8")
    if env.get("GITHUB_STEP_SUMMARY"):
        with open(env["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
            summary.write(text + "\n")
    print(text)
    bad = [r["name"] for r in results if r["status"] in ("fail", "error")]
    if bad:
        print(f"author checks failed: {', '.join(bad)}; fix each as its output above says "
              f"(table: {out_dir / 'author-checks.md'})", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
