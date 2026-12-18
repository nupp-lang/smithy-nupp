#!/usr/bin/env python3
"""Compare an SDK rewrite's benchmarks with the legacy SDK's on one machine.

Usage: check_perf.py FOLDER (--all | --area ROW ... | --id ID ...)
                     [--baseline] [--legacy-dir DIR] [--wip-dir DIR]
                     [--command CMD] [--out FILE]
                     [--summary FILE [--before RESULTS]] [--max-wait SECONDS]
       check_perf.py FOLDER --settings

FOLDER is one rewrite's docs folder. Its ``perf-gate.json`` names the
benchmarks, each with the ``## Component specs`` row (``area``) it
measures, the legacy and rewrite commands, the margin and the run rules.

The legacy numbers live in ``reuse/benchmarks/``, one JSON file per entry.
An entry holds the machine key (OS, arch, CPU model, cores, memory and
toolchain version), the legacy commit, the command, any ``BENCH_*``
settings (``env``), the 1-minute load
before the runs, the date and, per benchmark ID, the median of each of
its kind's metrics over the runs and the time spread. Memory matches
within 64 MiB, and an older entry whose CPU model is only the bare arch
matches any CPU of that arch. Entries are only ever added. When no entry matches this machine, the legacy commit,
the toolchain and the settings for a selected ID, the check runs the legacy benchmarks
in ``--legacy-dir``, by default the tracker's ``legacy/`` folder, first and writes a
new entry for the PR to commit.
``--baseline`` stops there; otherwise the rewrite's command runs next
(``--command`` replaces it for a design trial's prototype) and each
result is compared with the legacy entry. A result worse than the legacy
median in any metric by more than ``margin_percent`` fails; a legacy 0
allocations stays 0.

With a WIP SDK, ``perf-gate.json``'s ``wip`` names its repository,
commit and command and the benchmark IDs it can run, in ``benchmarks``.
Each selected ID among them is held to the WIP SDK's numbers the same way,
from entries with a ``wip_commit``, which the check records first from
``--wip-dir``, by default the tracker's ``wip/`` folder, with ``WIP_ROOT``
naming it. Each other selected ID prints that the WIP SDK can't run it and
is skipped against it, never failed.

Each run waits for a quiet machine: a 1-minute load under
``quiet_load_percent`` of the cores, and no other run holding the
benchmark lock. A set whose time spread for any ID passes
``spread_percent`` is discarded and run again. Nothing is recorded from
a busy machine or a noisy set.

A command runs the language's own benchmark tool once per selected ID
and writes ``{"benchmarks": [{"id": ..., "ns_per_op": ...,
"allocs_per_op": ...}]}`` to the file ``BENCH_OUT`` names. A benchmark
whose ``kind`` is ``startup`` reports ``first_call_ns``, ``init_allocs``
and ``init_heap_bytes`` instead, from a fresh process. ``BENCH_IDS``
lists the IDs, comma separated, and ``TRACKER_ROOT`` and, for the legacy
command, ``LEGACY_ROOT`` name the checkouts. The gate's optional ``env``
gives every command the same ``BENCH_*`` tool settings, such as
``BENCH_CPUS``, over any the shell sets. This check parses no tool's
output.

``--summary FILE`` appends a Markdown table of every measured benchmark,
grouped by area: legacy, rewrite and WIP numbers per metric, with the
change both ways. It only formats numbers the check already has. The
``perf`` workflow writes it to the run's summary page and
``run_coherence.py`` into its report. ``--max-wait SECONDS`` caps the
quiet-machine wait, as a design trial on its PR does; a run that never
went quiet writes "Not measured on this PR" to the summary instead.

``--before RESULTS`` makes ``--summary`` replace its file with a perf-fix
PR's table, which the PR pastes at the top of its body: one row per
measured ID and metric with the legacy number, the before number from
RESULTS (the failed milestone run's ``--out`` report), the after number
from this run, the change against legacy, the limit and pass or fail.
Under it are the gate settings (runs, margin and the ``BENCH_*`` variables
the commands inherit) and the legacy entry used. ``--out`` records those
settings, the command and ``GITHUB_RUN_ID``, so a later table names its
before's run and says when that ran with other settings or command. With
a WIP SDK, the per-area table follows it.

Exit codes: 0 pass, 1 a miss or a problem, 2 usage, 3 the machine never
went quiet or the sets stayed noisy, so nothing was measured.

This file is copied from the rewrite guide into each tracker and uses only
the Python standard library.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import statistics
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

GATE = "perf-gate.json"
ENTRIES = Path("reuse/benchmarks")
# Each benchmark kind's metrics; the first is the time the spread is taken on.
METRICS = {
    "steady": ("ns_per_op", "allocs_per_op"),
    "startup": ("first_call_ns", "init_allocs", "init_heap_bytes"),
}
UNITS = {
    "ns_per_op": "ns/op",
    "allocs_per_op": "allocs/op",
    "first_call_ns": "ns to the first call",
    "init_allocs": "allocs at init",
    "init_heap_bytes": "heap bytes after init",
}
MACHINE_FIELDS = ("os", "arch", "cpu", "cores", "memory_bytes", "toolchain")
DEFAULTS = {
    "runs": 5,
    "spread_percent": 5,
    "quiet_load_percent": 10,
    "attempts": 3,
    "poll_seconds": 30,
    "max_wait_seconds": 1800,
}
BUSY = 3


class Busy(Exception):
    """The machine never went quiet, or every set was too noisy."""


class Host:
    """The machine the benchmarks run on. Tests pass a fake."""

    lock_path = Path(tempfile.gettempdir()) / "rewrite-bench.lock"

    def run(self, command: str, cwd: Path, env: dict[str, str]) -> int:
        return subprocess.run(command, shell=True, cwd=cwd, env={**os.environ, **env}).returncode

    def output(self, command: str, cwd: Path) -> str:
        done = subprocess.run(command, shell=True, cwd=cwd, capture_output=True, text=True)
        return done.stdout.strip().splitlines()[0] if done.returncode == 0 and done.stdout.strip() else ""

    def machine(self) -> dict[str, Any]:
        return {
            "os": platform.system().lower(),
            "arch": platform.machine().lower(),
            "cpu": _cpu_model(),
            "cores": os.cpu_count() or 0,
            "memory_bytes": _memory_bytes(),
        }

    def load(self) -> float | None:
        # shortcut: Windows has no load average, so it never counts as quiet;
        # run the benchmarks on Linux or macOS runners.
        try:
            return os.getloadavg()[0]
        except (AttributeError, OSError):
            return None

    def alive(self, pid: int) -> bool:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            return True
        return True

    def pid(self) -> int:
        return os.getpid()

    def environ(self) -> dict[str, str]:
        return dict(os.environ)

    def sleep(self, seconds: float) -> None:
        time.sleep(seconds)

    def clock(self) -> float:
        return time.monotonic()

    def now(self) -> datetime:
        return datetime.now(timezone.utc)


def _lscpu_model() -> str:
    """``lscpu``'s "Model name", such as ``Neoverse-V1``, or "" without one."""
    try:
        done = subprocess.run(["lscpu"], capture_output=True, text=True,
                              env={**os.environ, "LC_ALL": "C"})
    except OSError:
        return ""
    if done.returncode != 0:
        return ""
    for line in done.stdout.splitlines():
        name, sep, value = line.partition(":")
        if sep and name.strip().lower() == "model name" and value.strip() not in ("", "-"):
            return value.strip()
    return ""


def _cpu_model(cpuinfo: Path = Path("/proc/cpuinfo"), lscpu=_lscpu_model,
               arch: str | None = None) -> str:
    """The CPU model: ``/proc/cpuinfo``'s "model name"; without one, as on
    aarch64 Linux, ``lscpu``'s "Model name", else the arch with the CPU
    implementer and part, such as ``aarch64 0x41:0xd40``, so two CPU
    generations with the same cores get their own keys."""
    if cpuinfo.is_file():
        fields: dict[str, str] = {}
        for line in cpuinfo.read_text(errors="replace").splitlines():
            name, sep, value = line.partition(":")
            if sep:
                fields.setdefault(name.strip().lower(), value.strip())
        if fields.get("model name"):
            return fields["model name"]
        model = lscpu()
        if model:
            return model
        if fields.get("cpu implementer") and fields.get("cpu part"):
            arch = arch or platform.machine().lower()
            return f"{arch} {fields['cpu implementer']}:{fields['cpu part']}"
    if platform.system() == "Darwin":
        done = subprocess.run(
            ["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True
        )
        if done.returncode == 0:
            return done.stdout.strip()
    return platform.processor() or "unknown"


def _memory_bytes() -> int:
    info = Path("/proc/meminfo")
    if info.is_file():
        for line in info.read_text().splitlines():
            if line.startswith("MemTotal:"):
                return int(line.split()[1]) * 1024
    if platform.system() == "Darwin":
        done = subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True)
        if done.returncode == 0:
            return int(done.stdout.strip())
    try:
        pages, size = os.sysconf("SC_PHYS_PAGES"), os.sysconf("SC_PAGE_SIZE")
        return int(pages * size)
    except (AttributeError, ValueError, OSError):
        return 0


def _number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0


def _text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def read_gate(path: Path, problems: list[str]) -> dict[str, Any] | None:
    try:
        gate = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        problems.append(f"{path}: {error}")
        return None
    if not isinstance(gate, dict) or not _number(gate.get("margin_percent")):
        problems.append(f"{path}: set margin_percent to a number of 0 or more")
        return None
    for key, default in DEFAULTS.items():
        gate.setdefault(key, default)
        if not _number(gate[key]):
            problems.append(f"{path}: {key} is a number of 0 or more")
    if gate["runs"] < 5:
        problems.append(f"{path}: runs is at least 5")
    legacy = gate.get("legacy")
    if not isinstance(legacy, dict) or not _text(legacy.get("commit")):
        problems.append(f"{path}: legacy names the legacy repository and commit")
    wip = gate.get("wip")
    if wip is not None and (not isinstance(wip, dict) or not _text(wip.get("commit"))
                            or not isinstance(wip.get("benchmarks", []), list)):
        problems.append(f"{path}: wip names the WIP repository and commit, and the benchmark IDs "
                        "it can run in benchmarks")
    benchmarks = gate.get("benchmarks")
    if not isinstance(benchmarks, dict):
        problems.append(f"{path}: benchmarks maps each benchmark ID to its area")
    else:
        for name, value in benchmarks.items():
            if not isinstance(value, dict) or not _text(value.get("area")):
                problems.append(f"{path}: benchmark `{name}` names the Component specs row it measures in area")
            elif value.setdefault("kind", "steady") not in METRICS:
                problems.append(f"{path}: benchmark `{name}`'s kind is " + " or ".join(f"`{kind}`" for kind in METRICS))
    env = gate.setdefault("env", {})
    if not isinstance(env, dict) or not all(
            isinstance(key, str) and key.startswith("BENCH_") and key not in ("BENCH_IDS", "BENCH_OUT")
            and isinstance(value, str) for key, value in env.items()):
        problems.append(f"{path}: env maps each BENCH_* setting the commands read, such as "
                        "BENCH_CPUS, to a string; BENCH_IDS and BENCH_OUT are the check's")
    return None if problems else gate


def metrics(gate: dict, name: str) -> tuple[str, ...]:
    return METRICS[gate["benchmarks"][name]["kind"]]


def read_results(path: Path, ids: list[str], gate: dict, problems: list[str]) -> dict[str, dict] | None:
    """One run's results for ``ids``, or None when the file is malformed."""
    try:
        entries = json.loads(path.read_text(encoding="utf-8"))["benchmarks"]
        if not isinstance(entries, list):
            raise TypeError("benchmarks is not a list")
    except (OSError, ValueError, KeyError, TypeError) as error:
        problems.append(f"{path.name}: {error}")
        return None
    found: dict[str, dict] = {}
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("id"), str):
            problems.append("each result has an id")
            return None
        if entry["id"] not in ids:
            continue
        needed = metrics(gate, entry["id"])
        if not all(_number(entry.get(metric)) for metric in needed):
            problems.append(f"`{entry['id']}` needs {' and '.join(needed)} of 0 or more")
            return None
        found[entry["id"]] = entry
    missing = [name for name in ids if name not in found]
    if missing:
        problems.append("no result for " + ", ".join(f"`{name}`" for name in missing))
        return None
    return {name: found[name] for name in ids}


def read_entries(folder: Path, problems: list[str]) -> list[tuple[str, dict]]:
    """The saved legacy entries, oldest first, by file name."""
    entries: list[tuple[str, dict]] = []
    for path in sorted((folder / ENTRIES).glob("*.json")):
        try:
            entry = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(entry.get("machine"), dict) or not isinstance(entry.get("benchmarks"), dict):
                raise ValueError("needs machine and benchmarks")
        except (OSError, ValueError, AttributeError) as error:
            problems.append(f"{path}: {error}")
            continue
        entries.append((path.name, entry))
    return entries


# Memory may differ by this many bytes between two boots of one machine;
# ``MemTotal`` has been seen to move by 64 KiB. Any other machine key field
# must be equal.
MEMORY_DRIFT_BYTES = 64 * 1024 * 1024


def same_machine(saved: dict, machine: dict) -> bool:
    """Whether a saved machine key is this machine's: every field equal,
    except that memory may differ by up to 64 MiB, as ``MemTotal`` can
    from boot to boot, and a saved ``cpu`` that is only the bare arch, as
    older entries from aarch64 Linux hold, matches any CPU of that arch.
    A machine of another size still differs, and two specific CPU models
    must be equal."""
    for field in MACHINE_FIELDS:
        old, new = saved.get(field), machine.get(field)
        if field == "memory_bytes" and _number(old) and _number(new) and old and new:
            if abs(old - new) > MEMORY_DRIFT_BYTES:
                return False
        elif field == "cpu" and _text(old) and old == saved.get("arch"):
            continue
        elif old != new:
            return False
    return True


def matching(
    entries: list[tuple[str, dict]], machine: dict, commit: str, gate: dict,
    key: str = "legacy_commit", env: dict[str, str] | None = None,
) -> dict[str, tuple[str, dict]]:
    """Each benchmark ID's newest entry for this machine key and the commit
    in ``key``, the legacy commit or the WIP SDK's ``wip_commit``, that
    holds every metric of the ID's kind and ran with the ``BENCH_*``
    settings in ``env``; an entry without ``env`` ran with none."""
    found: dict[str, tuple[str, dict]] = {}
    for name, entry in entries:
        if entry.get(key) != commit or entry.get("env", {}) != (env or {}):
            continue
        if not same_machine(entry["machine"], machine):
            continue
        for bench, values in entry["benchmarks"].items():
            if bench in gate["benchmarks"] and not all(
                isinstance(values, dict) and metric in values for metric in metrics(gate, bench)
            ):
                continue
            found[bench] = (name, values)
    return found


class Lock:
    """The benchmark lock: one run at a time on a machine."""

    def __init__(self, host: Host) -> None:
        self.host = host
        self.held = False

    def try_take(self) -> bool:
        path = self.host.lock_path
        try:
            handle = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            try:
                holder = int(Path(path).read_text().strip() or "0")
            except (OSError, ValueError):
                holder = 0
            if holder and self.host.alive(holder):
                return False
            Path(path).unlink(missing_ok=True)
            return self.try_take()
        with os.fdopen(handle, "w") as out:
            out.write(str(self.host.pid()))
        self.held = True
        return True

    def release(self) -> None:
        if self.held:
            Path(self.host.lock_path).unlink(missing_ok=True)
            self.held = False


def wait_quiet(host: Host, gate: dict, lock: Lock, cores: int) -> float:
    """Wait until the machine is quiet and the lock is ours; return the load."""
    limit = cores * gate["quiet_load_percent"] / 100
    start = host.clock()
    while True:
        if lock.held or lock.try_take():
            load = host.load()
            if load is None:
                raise Busy("this machine reports no load average, so it can't be shown quiet")
            if load < limit:
                return load
        if host.clock() - start >= gate["max_wait_seconds"]:
            held = "another benchmark holds the lock" if not lock.held else f"the 1-minute load stayed at or over {limit:g}"
            raise Busy(f"the machine never went quiet: {held}")
        host.sleep(gate["poll_seconds"])


def measure(
    host: Host, gate: dict, lock: Lock, cores: int, command: str, cwd: Path, ids: list[str], env: dict[str, str]
) -> tuple[dict[str, dict], float]:
    """Run ``command`` ``runs`` times on a quiet machine; return the medians and the highest load."""
    # Each noisy ID's highest spread over the discarded sets.
    noisy: dict[str, float] = {}
    for _ in range(int(gate["attempts"])):
        runs: list[dict[str, dict]] = []
        load_max = 0.0
        for _ in range(int(gate["runs"])):
            load_max = max(load_max, wait_quiet(host, gate, lock, cores))
            with tempfile.TemporaryDirectory() as scratch:
                out = Path(scratch) / "bench.json"
                code = host.run(command, cwd, {**env, "BENCH_IDS": ",".join(ids), "BENCH_OUT": str(out)})
                if code != 0:
                    raise ValueError(f"`{command}` exited {code}")
                problems: list[str] = []
                result = read_results(out, ids, gate, problems)
            if result is None:
                raise ValueError(f"`{command}`'s results: " + "; ".join(problems))
            runs.append(result)
        medians: dict[str, dict] = {}
        for name in ids:
            time_metric, *others = metrics(gate, name)
            times = [run[name][time_metric] for run in runs]
            middle = statistics.median(times)
            spread = (max(times) - min(times)) / middle * 100 if middle else 0.0
            medians[name] = {time_metric: middle}
            for metric in others:
                medians[name][metric] = statistics.median(run[name][metric] for run in runs)
            medians[name]["spread_percent"] = round(spread, 2)
        if all(value["spread_percent"] <= gate["spread_percent"] for value in medians.values()):
            return medians, load_max
        for name, value in medians.items():
            if value["spread_percent"] > gate["spread_percent"]:
                noisy[name] = max(noisy.get(name, 0.0), value["spread_percent"])
    named = ", ".join(f"`{name}` {spread:g}%" for name, spread in sorted(noisy.items()))
    raise Busy(f"every set's time spread passed {gate['spread_percent']:g}%; nothing recorded. "
               f"Noisy IDs, by highest spread: {named}")


def entry_name(when: datetime, machine: dict, commit: str, sdk: str = "legacy_commit") -> str:
    # A WIP entry's name also hashes its kind, so it never takes a legacy
    # entry's name when both run at once on the same commit.
    key = json.dumps([machine[field] for field in MACHINE_FIELDS] + [commit]
                     + ([] if sdk == "legacy_commit" else [sdk]))
    return f"{when.strftime('%Y%m%dT%H%M%SZ')}-{hashlib.sha256(key.encode()).hexdigest()[:8]}.json"


def compare(
    legacy: dict[str, tuple[str, dict]], new: dict[str, dict], gate: dict, label: str = "legacy"
) -> tuple[list[dict], list[str]]:
    """Return (result rows, problems) for each new result with an entry in
    ``legacy``, the legacy SDK's or, with ``label`` ``wip``, the WIP SDK's."""
    margin = float(gate["margin_percent"])
    rows: list[dict] = []
    problems: list[str] = []
    for name, result in new.items():
        if name not in legacy:
            # The WIP SDK skips what it can't run; the legacy gate never skips.
            if label != "wip":
                problems.append(f"`{name}` has no legacy entry to compare with")
            continue
        source, old = legacy[name]
        row = {"id": name, "area": gate["benchmarks"][name]["area"], f"{label}_entry": source,
               "against": label}
        verdict = "ok"
        for metric in metrics(gate, name):
            limit = old[metric] * (1 + margin / 100)
            row[metric] = {label: old[metric], "new": result[metric], "limit": limit}
            if result[metric] > limit:
                verdict = "worse"
                problems.append(
                    f"`{name}` {metric} is {result[metric]:g}, more than {margin:g}% over the "
                    f"{'WIP SDK' if label == 'wip' else 'legacy'} {old[metric]:g}"
                )
        row["spread_percent"] = result["spread_percent"]
        row["verdict"] = verdict
        rows.append(row)
    return rows, problems


def change(new: float, old: float) -> str:
    """``new`` against ``old`` as a signed percent, or ``n/a`` from a zero."""
    if old == 0:
        return "0%" if new == 0 else "n/a"
    return f"{(new - old) / old * 100:+.1f}%"


def summary(rows: list[dict], gate: dict, skipped: list[str], note: str = "") -> str:
    """The per-area table of every measured benchmark: legacy, rewrite and,
    when present, WIP numbers per metric, with the change both ways. It
    formats numbers ``compare`` already has; it decides nothing."""
    by_id: dict[str, dict[str, dict]] = {}
    for row in rows:
        by_id.setdefault(row["id"], {})[row["against"]] = row
    wip = any("wip" in sides for sides in by_id.values())
    header = ["Benchmark", "Metric", "Legacy", "Rewrite", "Rewrite vs legacy", "Legacy vs rewrite"]
    if wip:
        header += ["WIP", "Rewrite vs WIP", "WIP vs rewrite"]
    header.append("Verdict")
    lines = ["## Performance by area", ""]
    if note:
        lines += [note, ""]
    areas: dict[str, list[str]] = {}
    for name in sorted(by_id):
        areas.setdefault(gate["benchmarks"][name]["area"], []).append(name)
    for area in sorted(areas):
        lines += [f"### {area}", "", "| " + " | ".join(header) + " |",
                  "|" + " --- |" * len(header)]
        for name in areas[area]:
            sides = by_id[name]
            for metric in metrics(gate, name):
                legacy, against_wip = sides.get("legacy"), sides.get("wip")
                new = (legacy or against_wip)[metric]["new"]
                cells = [f"`{name}`", UNITS[metric]]
                if legacy:
                    old = legacy[metric]["legacy"]
                    cells += [f"{old:g}", f"{new:g}", change(new, old), change(old, new)]
                else:
                    cells += ["-", f"{new:g}", "-", "-"]
                if wip:
                    if against_wip:
                        old = against_wip[metric]["wip"]
                        cells += [f"{old:g}", change(new, old), change(old, new)]
                    else:
                        cells += ["skipped", "-", "-"]
                verdicts = [s["verdict"] for s in sides.values()]
                cells.append("worse" if "worse" in verdicts else "ok")
                lines.append("| " + " | ".join(cells) + " |")
        lines.append("")
    for name in skipped:
        lines.append(f"- `{name}` ({gate['benchmarks'][name]['area']}): skipped against the "
                     "WIP SDK, which can't run it.")
    return "\n".join(lines).rstrip() + "\n"


FIX_HEADER = ("Benchmark", "Metric", "Legacy", "Before", "After", "After vs legacy", "Limit", "Result")


def read_before(path: Path, problems: list[str]) -> dict | None:
    """An earlier run's ``--out`` report, the failed milestone's."""
    try:
        report = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(report, dict) or not isinstance(report.get("results"), list):
            raise ValueError("needs results, as --out writes them")
    except (OSError, ValueError) as error:
        problems.append(f"--before {path}: {error}")
        return None
    return report


def fix_table(rows: list[dict], gate: dict, before: dict, before_name: str,
              machine: dict, settings: dict) -> str:
    """The table a perf-fix PR pastes near the top of its body: per ID and
    metric, the legacy, before and after numbers, the change against
    legacy, the limit and the result, with the gate settings under it."""
    old = {row["id"]: row for row in before["results"]
           if isinstance(row, dict) and row.get("against", "legacy") == "legacy"}
    lines = ["## Perf fix", "", "| " + " | ".join(FIX_HEADER) + " |", "|" + " --- |" * len(FIX_HEADER)]
    entries = set()
    # A metric over the WIP SDK's limit fails too; its numbers are in the per-area table.
    wip_misses = {(r["id"], metric) for r in rows if r["against"] == "wip"
                  for metric in metrics(gate, r["id"]) if r[metric]["new"] > r[metric]["limit"]}
    for row in sorted((r for r in rows if r["against"] == "legacy"), key=lambda r: r["id"]):
        entries.add(row["legacy_entry"])
        for metric in metrics(gate, row["id"]):
            value = row[metric]
            earlier = old.get(row["id"], {}).get(metric)
            before_cell = f"{earlier['new']:g}" if isinstance(earlier, dict) and _number(earlier.get("new")) else "-"
            lines.append("| " + " | ".join([
                f"`{row['id']}`", UNITS[metric], f"{value['legacy']:g}", before_cell, f"{value['new']:g}",
                change(value["new"], value["legacy"]), f"{value['limit']:g}",
                "fail" if value["new"] > value["limit"]
                else "fail vs WIP" if (row["id"], metric) in wip_misses else "pass"]) + " |")
    env = " ".join(f"{key}={value}" for key, value in sorted(settings["env"].items()))
    lines += ["", f"Gate: {settings['runs']} runs, margin {settings['margin_percent']:g}%"
              + (f", `{env}`" if env else ", no `BENCH_*` settings") + "."]
    lines.append("Legacy entry: " + ", ".join(f"`{name}`" for name in sorted(entries))
                 + f" (legacy commit `{gate['legacy']['commit'][:12]}`).")
    run = f", from run {before['run_id']}" if before.get("run_id") else ""
    lines.append(f"Before: `{before_name}`{run}.")
    if before.get("machine") is not None and not (
            isinstance(before["machine"], dict) and same_machine(before["machine"], machine)):
        lines.append("Before ran on another machine, so before and after don't compare directly.")
    if before.get("settings") not in (None, settings):
        lines.append("Before ran with other gate settings or another command, so before and after "
                     "don't compare directly.")
    return "\n".join(lines) + "\n"


def bench_env(environ: dict[str, str]) -> dict[str, str]:
    """The ``BENCH_*`` settings the commands inherit, such as how many CPUs
    and runs the language's tool uses; ``BENCH_IDS`` and ``BENCH_OUT`` are
    the check's own."""
    return {key: value for key, value in environ.items()
            if key.startswith("BENCH_") and key not in ("BENCH_IDS", "BENCH_OUT")}


def select(gate: dict, args: argparse.Namespace, problems: list[str]) -> list[str]:
    benchmarks = gate["benchmarks"]
    if args.all:
        ids = sorted(benchmarks)
    else:
        ids = []
        for area in args.area:
            found = sorted(name for name, value in benchmarks.items() if value["area"] == area)
            if not found:
                problems.append(f"no benchmark measures area `{area}`")
            ids.extend(found)
        for name in args.id:
            if name not in benchmarks:
                problems.append(f"`{name}` isn't in {GATE}")
            ids.append(name)
    if not ids and not problems:
        problems.append(f"{GATE} lists no benchmarks to run")
    return list(dict.fromkeys(ids))


def settings(gate: dict) -> list[str]:
    """The workflow's settings, as GITHUB_OUTPUT lines."""
    runner = gate.get("runner")
    if not runner:
        raise ValueError(f"{GATE}: set runner to the rewrite's runner labels")
    lines = [
        f"runner={json.dumps(runner)}",
        f"legacy_repository={gate['legacy'].get('repository', '')}",
        f"legacy_commit={gate['legacy']['commit']}",
    ]
    if gate.get("wip"):
        lines += [f"wip_repository={gate['wip'].get('repository', '')}",
                  f"wip_commit={gate['wip']['commit']}"]
    return lines


def record(host: Host, gate: dict, lock: Lock, machine: dict, folder: Path, command: str,
           where: Path, ids: list[str], env: dict[str, str], key: str, commit: str,
           out: list[str]) -> dict[str, tuple[str, dict]]:
    """Run a reference SDK's benchmarks and write their entry, for the PR to commit."""
    medians, load = measure(host, gate, lock, machine["cores"], command, where, ids, env)
    when = host.now()
    entry = {
        "machine": {field: machine[field] for field in MACHINE_FIELDS},
        key: commit,
        "command": command,
        "date": when.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "runs": int(gate["runs"]),
        "load1_before": round(load, 2),
        "benchmarks": medians,
    }
    if settings := bench_env(env):
        entry["env"] = settings
    path = folder / ENTRIES / entry_name(when, machine, commit, key)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(entry, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    out.append(f"recorded {path}; commit it in this PR")
    return {name: (path.name, value) for name, value in medians.items()}


def at_commit(host: Host, where: Path, commit: str, name: str) -> str | None:
    """Why ``where`` can't stand for ``name`` at ``commit``, or None. The
    tracker's own folder holds the commit's tree, which only the setup PR
    writes; a separate checkout must be at the commit."""
    top = host.output("git rev-parse --show-toplevel", where)
    head = host.output("git rev-parse HEAD", where)
    in_tree = bool(top) and Path(top).resolve() != where
    if not in_tree and head != commit:
        return f"{where} is at {head or 'no commit'}, not the {name} commit {commit}"
    return None


def check(args: argparse.Namespace, host: Host, out: list[str]) -> tuple[int, list[str]]:
    folder = Path(args.folder)
    root = Path.cwd()
    problems: list[str] = []
    gate = read_gate(folder / GATE, problems)
    if gate is None:
        return 1, problems
    if args.settings:
        try:
            out.extend(settings(gate))
        except ValueError as error:
            return 1, [str(error)]
        return 0, []
    if args.max_wait is not None:
        gate["max_wait_seconds"] = min(gate["max_wait_seconds"], args.max_wait)
    ids = select(gate, args, problems)
    entries = read_entries(folder, problems)
    before = read_before(Path(args.before), problems) if args.before else None
    if problems:
        return 1, problems
    toolchain_command = gate.get("toolchain_command")
    if not _text(toolchain_command):
        return 1, [f"{folder / GATE}: set toolchain_command, such as `go version`"]
    # The gate's own BENCH_* settings, over any the shell sets; every command gets them.
    gate_env = {**bench_env(host.environ()), **gate["env"]}
    machine = host.machine()
    machine["toolchain"] = host.output(toolchain_command, root)
    if not machine["toolchain"]:
        return 1, [f"`{toolchain_command}` printed no version"]
    commit = gate["legacy"]["commit"]
    legacy = matching(entries, machine, commit, gate, env=gate_env)
    missing = [name for name in ids if name not in legacy]
    new_command = args.command or gate.get("command")
    if not args.baseline and not _text(new_command):
        return 1, [f"{folder / GATE}: set command, or pass --command for a design trial"]
    lock = Lock(host)
    try:
        if missing:
            legacy_command = gate["legacy"].get("command")
            if not _text(legacy_command):
                return 1, [f"{folder / GATE}: set legacy.command"]
            legacy_dir = args.legacy_dir or (root / "legacy" if (root / "legacy").is_dir() else None)
            if legacy_dir is None:
                return 1, [f"no legacy entry for this machine and no legacy/ folder; pass --legacy-dir, a checkout at {commit}"]
            legacy_root = Path(legacy_dir).resolve()
            if why := at_commit(host, legacy_root, commit, "legacy"):
                return 1, [why]
            legacy.update(record(
                host, gate, lock, machine, folder, legacy_command, legacy_root, missing,
                # GOWORK=off: a Go root go.work must not reach into legacy/.
                {**gate_env, "TRACKER_ROOT": str(root), "LEGACY_ROOT": str(legacy_root), "GOWORK": "off"},
                "legacy_commit", commit, out))
        wip = gate.get("wip") or {}
        wip_ids = [name for name in ids if name in wip.get("benchmarks", [])]
        wip_entries = (matching(entries, machine, wip.get("commit", ""), gate, "wip_commit", gate_env)
                       if wip else {})
        wip_missing = [name for name in wip_ids if name not in wip_entries]
        if wip_missing:
            wip_command = wip.get("command")
            if not _text(wip_command):
                return 1, [f"{folder / GATE}: set wip.command"]
            wip_dir = args.wip_dir or (root / "wip" if (root / "wip").is_dir() else None)
            if wip_dir is None:
                return 1, [f"no WIP entry for this machine and no wip/ folder; pass --wip-dir, a "
                           f"checkout at {wip['commit']}"]
            wip_root = Path(wip_dir).resolve()
            if why := at_commit(host, wip_root, wip["commit"], "WIP SDK"):
                return 1, [why]
            wip_entries.update(record(
                host, gate, lock, machine, folder, wip_command, wip_root, wip_missing,
                {**gate_env, "TRACKER_ROOT": str(root), "WIP_ROOT": str(wip_root), "GOWORK": "off"},
                "wip_commit", wip["commit"], out))
        skipped = [name for name in ids if wip and name not in wip_ids]
        if args.baseline:
            out.extend(f"`{name}`: legacy entry {legacy[name][0]}" for name in ids)
            out.extend(f"`{name}`: WIP entry {wip_entries[name][0]}" for name in wip_ids)
            out.extend(f"`{name}`: skipped against the WIP SDK, which can't run it" for name in skipped)
            return 0, []
        new, _ = measure(
            host, gate, lock, machine["cores"], new_command, root, ids, {**gate_env, "TRACKER_ROOT": str(root)}
        )
    except Busy as error:
        if args.summary:
            if args.before:
                # A perf fix has no checkpoint to fall back on: it reruns.
                text = (f"## Perf fix\n\nNot measured on this run: {error}. Run it again; the "
                        "PR merges only with a measured table.\n")
            else:
                where = ("on this PR; the checkpoint measures it" if args.max_wait is not None
                         else "on this run")
                text = f"## Performance by area\n\nNot measured {where}: {error}.\n"
            write_summary(args.summary, text, fresh=bool(args.before))
        return BUSY, [str(error)]
    except ValueError as error:
        return 1, [str(error)]
    finally:
        lock.release()
    rows, problems = compare(legacy, new, gate)
    wip_rows, wip_problems = compare(wip_entries, new, gate, "wip")
    rows, problems = rows + wip_rows, problems + wip_problems
    run_settings = {"runs": int(gate["runs"]), "margin_percent": gate["margin_percent"], "env": gate_env,
                    "command": new_command}
    if args.summary and before is not None:
        text = fix_table(rows, gate, before, Path(args.before).name, machine, run_settings)
        # The WIP SDK's numbers stay in the per-area table, below the fix table.
        write_summary(args.summary, text + ("\n" + summary(rows, gate, skipped) if wip_rows else ""),
                      fresh=True)
    elif args.summary:
        write_summary(args.summary, summary(rows, gate, skipped))
    for row in rows:
        label = row["against"]
        values = ", ".join(
            f"{row[metric]['new']:g} {UNITS[metric]} against "
            f"{'the WIP SDK' if label == 'wip' else 'legacy'} {row[metric][label]:g}"
            for metric in metrics(gate, row["id"])
        )
        out.append(f"`{row['id']}` ({row['area']}): {values}: {row['verdict']}")
    out.extend(f"`{name}` ({gate['benchmarks'][name]['area']}): skipped against the WIP SDK, "
               "which can't run it" for name in skipped)
    if args.out:
        report = {"machine": machine, "legacy_commit": commit, "margin_percent": gate["margin_percent"],
                  "settings": run_settings, "results": rows}
        if wip:
            report["wip_commit"] = wip["commit"]
        # A workflow run's ID, so a perf-fix table can name where its before came from.
        if run_id := host.environ().get("GITHUB_RUN_ID"):
            report["run_id"] = run_id
        Path(args.out).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return (1 if problems else 0), problems


def write_summary(path: str, text: str, fresh: bool = False) -> None:
    """Append to a step summary; a perf-fix table, which a body pastes
    whole, replaces the file instead."""
    with open(path, "w" if fresh else "a", encoding="utf-8") as file:
        file.write(text + "\n")


def parser() -> argparse.ArgumentParser:
    parse = argparse.ArgumentParser(prog="check_perf.py", description=__doc__.strip().splitlines()[0])
    parse.add_argument("folder", help="the rewrite's docs folder")
    parse.add_argument("--all", action="store_true", help="every benchmark, for the release")
    parse.add_argument("--area", action="append", default=[], help="the benchmarks of one Component specs row")
    parse.add_argument("--id", action="append", default=[], help="one benchmark ID")
    parse.add_argument("--baseline", action="store_true", help="record the legacy numbers only")
    parse.add_argument("--legacy-dir", help="the tracker's legacy/ folder, or a checkout at the legacy commit")
    parse.add_argument("--wip-dir", help="the tracker's wip/ folder, or a checkout at the WIP SDK's commit")
    parse.add_argument("--command", help="the command to compare instead of the gate's, for a design trial")
    parse.add_argument("--out", help="write the results as JSON")
    parse.add_argument("--settings", action="store_true", help="print the workflow's settings")
    parse.add_argument("--summary", help="append the per-area table as Markdown, such as "
                       "$GITHUB_STEP_SUMMARY or a validation report")
    parse.add_argument("--before", help="with --summary, a perf-fix PR's table instead: the "
                       "failed run's --out report gives the before column")
    parse.add_argument("--max-wait", type=float, help="cap the quiet-machine wait in seconds, "
                       "for a design trial on its PR")
    return parse


def main(argv: list[str], host: Host | None = None) -> int:
    try:
        args = parser().parse_args(argv)
    except SystemExit as error:
        return 2 if error.code else 0
    if not args.settings and not (args.all or args.area or args.id):
        print("pick the benchmarks: --all, --area ROW or --id ID", file=sys.stderr)
        return 2
    if args.before and (not args.summary or args.baseline):
        print("--before writes a perf-fix table: pass --summary FILE, without --baseline", file=sys.stderr)
        return 2
    out: list[str] = []
    if args.before:
        # Until a run writes its table, the file holds no table to paste.
        write_summary(args.summary, "## Perf fix\n\nNot measured: the run stopped first; read its output.\n",
                      fresh=True)
    code, problems = check(args, host or Host(), out)
    for line in out:
        print(line)
    for problem in problems:
        print(problem)
    if code == 0 and not args.settings:
        print("Benchmarks pass.")
    return code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
