#!/usr/bin/env python3
"""Start a helper only when the machine has room, and run heavy steps one at a time.

    python3 headroom.py [--min-free-gib N]
    python3 headroom.py --heavy -- COMMAND...

from the folder the setup copies it to: ``.github/rewrite/`` in a
tracker, the docs folder's ``tools/`` in a local rewrite.

With no command, it checks the machine once and exits 0 when a new helper
may start: the free memory is at least the floor, 4 GiB by default, and the
1-minute load average is below the core count. It exits 1, naming what is
short, when it may not, and 2 on a machine it can't read, such as one with
no load average; there a phase runs one helper at a time. A helper that
can't start waits and runs the check again.

With ``--heavy`` it runs COMMAND once no other heavy step on the machine
runs: the full suite, a fuzz run or a benchmark. They share the benchmark
lock ``check_perf.py`` takes, so they also wait for a benchmark, and a
benchmark waits for them. It polls every 10 seconds and exits with the
command's exit code. When ``REWRITE_HEAVY_LOCK_HELD`` is set, as
``run_coherence.py`` sets it for the commands it runs under the lock, it
runs COMMAND at once. Never wrap ``check_perf.py`` or ``run_coherence.py``,
which take the lock on their own.

This file is copied from the rewrite guide into each tracker and uses only
the Python standard library.
"""
from __future__ import annotations

import argparse
import os
import platform
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_perf  # noqa: E402  the shared Host and benchmark lock

GIB = 1024 ** 3
FLOOR_GIB = 4.0
POLL_SECONDS = 10


class Host(check_perf.Host):
    """The machine helpers run on. Tests pass a fake."""

    def free_bytes(self) -> int | None:
        """Memory a new process can use without swapping, or None."""
        info = Path("/proc/meminfo")
        if info.is_file():
            for line in info.read_text().splitlines():
                if line.startswith("MemAvailable:"):
                    return int(line.split()[1]) * 1024
        if platform.system() == "Darwin":
            done = subprocess.run(["vm_stat"], capture_output=True, text=True)
            if done.returncode == 0:
                return darwin_free(done.stdout)
        return None

    def cores(self) -> int:
        return os.cpu_count() or 0

    def run_command(self, command: list[str]) -> int:
        return subprocess.run(command).returncode


def darwin_free(vm_stat: str) -> int | None:
    """Free, inactive and speculative pages from ``vm_stat`` output, in bytes."""
    size = re.search(r"page size of (\d+) bytes", vm_stat)
    pages = {name.lower(): int(count) for name, count in
             re.findall(r"^Pages (free|inactive|speculative):\s+(\d+)\.", vm_stat, re.M)}
    if not size or not pages:
        return None
    return sum(pages.values()) * int(size[1])


def headroom(host: Host, floor_gib: float = FLOOR_GIB) -> tuple[int, str]:
    """(exit code, reason): 0 when a helper may start, 1 when not, 2 when unknown."""
    free, load, cores = host.free_bytes(), host.load(), host.cores()
    if free is None or load is None or not cores:
        return 2, "can't read free memory, the load average or the cores; run one helper at a time"
    short = []
    if free < floor_gib * GIB:
        short.append(f"free memory {free / GIB:.1f} GiB is under the {floor_gib:g} GiB floor")
    if load >= cores:
        short.append(f"the 1-minute load {load:.1f} is not below the {cores} cores")
    if short:
        return 1, "; ".join(short) + "; wait, then check again"
    return 0, f"room for a helper: {free / GIB:.1f} GiB free, load {load:.1f} on {cores} cores"


def heavy(host: Host, command: list[str]) -> int:
    """Run ``command`` while holding the machine's heavy-step lock, or at
    once when a parent such as ``run_coherence.py`` already holds it."""
    if os.environ.get("REWRITE_HEAVY_LOCK_HELD"):
        return host.run_command(command)
    lock = check_perf.Lock(host)
    waited = False
    while not lock.try_take():
        if not waited:
            print("headroom: another heavy step holds the lock; waiting", file=sys.stderr)
            waited = True
        host.sleep(POLL_SECONDS)
    try:
        return host.run_command(command)
    finally:
        lock.release()


def main(argv: list[str], host: Host | None = None) -> int:
    host = host or Host()
    if "--heavy" in argv:
        rest = argv[argv.index("--heavy") + 1:]
        if rest[:1] == ["--"]:
            rest = rest[1:]
        if not rest:
            print("headroom: --heavy needs a command after --", file=sys.stderr)
            return 2
        return heavy(host, rest)
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--min-free-gib", type=float, default=FLOOR_GIB)
    args = parser.parse_args(argv)
    code, reason = headroom(host, args.min_free_gib)
    print(f"headroom: {reason}")
    return code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
