#!/usr/bin/env python3
"""Runs the SDK's benchmarks for the performance gate.

Usage: BENCH_IDS=id,id BENCH_OUT=FILE python3 scripts/bench/run.py [--root DIR]

Each benchmark ID names one variant of a `nupp bench` suite in a package's
bench/ folder, in BENCHMARKS below. For each bench file the selected IDs
need, the script runs `sh scripts/pkg.sh <package> bench --file <file>
--json` once, reads the merged JSON record, and writes
{"benchmarks": [{"id": ..., "ns_per_op": ..., "allocs_per_op": ...}]} to
BENCH_OUT, as .github/rewrite/check_perf.py reads it. ns_per_op is the
summary's median per operation. Nupp's bench counts allocated bytes, not
allocations, so allocs_per_op carries the allocated bytes per operation.
--root names the checkout to measure, by default TRACKER_ROOT, else the
folder above scripts/; the baseline side passes its own checkout.
An unknown ID, a failed run or a variant missing from the record exits 1.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

# ID: package, bench file, suite, variant, and the parameters of the case.
BENCHMARKS: dict[str, tuple[str, str, str, str, dict]] = {
    "model-load-slice": ("smithy-model", "bench/load.bench.nupp", "loader", "loadSliceModel", {}),
    "schema-registry-build": ("smithy-schema", "bench/registry.bench.nupp", "registry", "registryBuild", {}),
    "schema-member-lookup": ("smithy-schema", "bench/registry.bench.nupp", "registry", "memberLookup", {}),
    "json-encode-small": ("smithy-codec", "bench/jsoncodec.bench.nupp", "encode", "encodeSdk", {"bytes": 1024}),
    "json-encode-large": ("smithy-codec", "bench/jsoncodec.bench.nupp", "encode", "encodeSdk", {"bytes": 65536}),
    "json-decode-small": ("smithy-codec", "bench/jsoncodec.bench.nupp", "decode", "decodeSdk", {"bytes": 1024}),
    "json-decode-large": ("smithy-codec", "bench/jsoncodec.bench.nupp", "decode", "decodeSdk", {"bytes": 65536}),
}


def summaries(root: Path, package: str, file: str) -> list[dict]:
    """Runs one bench file and returns each benchmark's summary."""
    done = subprocess.run(
        ["sh", str(root / "scripts" / "pkg.sh"), package, "bench", "--file", file, "--json"],
        cwd=root, capture_output=True, text=True, check=False,
    )
    if done.returncode != 0:
        raise SystemExit(f"run.py: {package} {file} exited {done.returncode}: {done.stderr.strip()[-500:]}")
    record = json.loads(done.stdout)
    return [entry["summary"] for entry in record.get("benchmarks", []) if "summary" in entry]


def matches(summary: dict, suite: str, variant: str, parameters: dict) -> bool:
    if summary.get("suite") != suite or summary.get("variant") != variant:
        return False
    found = summary.get("parameters") or {}
    return all(found.get(key) == value for key, value in parameters.items())


def main() -> int:
    ids = [part for part in os.environ.get("BENCH_IDS", "").split(",") if part]
    out = os.environ.get("BENCH_OUT")
    if not ids or not out:
        print("run.py: set BENCH_IDS and BENCH_OUT", file=sys.stderr)
        return 2
    unknown = [name for name in ids if name not in BENCHMARKS]
    if unknown:
        print(f"run.py: unknown benchmark IDs: {', '.join(unknown)}", file=sys.stderr)
        return 1
    args = sys.argv[1:]
    if args[:1] == ["--root"] and len(args) == 2:
        root = Path(args[1])
    elif not args:
        root = Path(os.environ.get("TRACKER_ROOT") or Path(__file__).resolve().parents[2])
    else:
        print("run.py: usage: run.py [--root DIR]", file=sys.stderr)
        return 2
    runs: dict[tuple[str, str], list[dict]] = {}
    results = []
    for name in ids:
        package, file, suite, variant, parameters = BENCHMARKS[name]
        if (package, file) not in runs:
            runs[(package, file)] = summaries(root, package, file)
        found = [s for s in runs[(package, file)] if matches(s, suite, variant, parameters)]
        if len(found) != 1:
            print(f"run.py: {name}: {len(found)} matching results in {package} {file}", file=sys.stderr)
            return 1
        summary = found[0]
        per = float(summary.get("operationsPerInvocation") or 1)
        results.append({
            "id": name,
            "ns_per_op": float(summary["medianMs"]) * 1_000_000 / per,
            "allocs_per_op": float(summary.get("allocatedKb", 0)) * 1024 / per,
        })
    Path(out).write_text(json.dumps({"benchmarks": results}, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
