#!/bin/sh
# Tests scripts/bench/run.py with a stub scripts/pkg.sh that prints a bench
# record in the pinned compiler's JSON form: an ID's median and allocated
# bytes per operation, one run per bench file, the parameter match, and the
# refusals.
set -eu
ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT INT TERM
FAILED=0

fail() {
    echo "test-bench.sh: FAIL $1: $2" >&2
    FAILED=1
}

t="$TMP/tree"
mkdir -p "$t/scripts"
summary() {
    printf '{"summary": {"suite": "%s", "variant": "%s", "parameters": %s, "medianMs": %s, "allocatedKb": %s, "operationsPerInvocation": %s}}' "$@"
}
record="{\"benchmarks\": [$(summary encode encodeSdk '{"bytes": 1024}' 0.002 1 1), $(summary encode encodeSdk '{"bytes": 65536}' 0.5 64 2), $(summary encode encodeReference '{"bytes": 1024}' 9 9 1)]}"
printf '%s\n' "$record" > "$t/record.json"
printf '%s\n' '#!/bin/sh' "echo \"\$*\" >> \"$t/calls.txt\"" "cat \"$t/record.json\"" > "$t/scripts/pkg.sh"

BENCH_IDS=json-encode-small,json-encode-large BENCH_OUT="$t/out.json" python3 "$ROOT/scripts/bench/run.py" --root "$t" ||
    fail twoIdsRun "exit $?"
python3 - "$t/out.json" <<'EOF' || fail theNumbersPerOperation "$(cat "$t/out.json")"
import json, sys
got = {b["id"]: b for b in json.load(open(sys.argv[1]))["benchmarks"]}
assert abs(got["json-encode-small"]["ns_per_op"] - 2000) < 1e-6, got
assert abs(got["json-encode-small"]["allocs_per_op"] - 1024) < 1e-6, got
assert abs(got["json-encode-large"]["ns_per_op"] - 250000) < 1e-6, got
assert abs(got["json-encode-large"]["allocs_per_op"] - 32768) < 1e-6, got
EOF
[ "$(wc -l < "$t/calls.txt")" -eq 1 ] || fail oneRunPerBenchFile "$(cat "$t/calls.txt")"
grep -q 'smithy-codec bench --file bench/jsoncodec.bench.nupp --json' "$t/calls.txt" || fail theBenchFileRuns "$(cat "$t/calls.txt")"

if BENCH_IDS=json-decode-small BENCH_OUT="$t/out.json" python3 "$ROOT/scripts/bench/run.py" --root "$t" 2> "$t/err.txt"; then
    fail aMissingVariantFails "passed"
fi
if BENCH_IDS=nope BENCH_OUT="$t/out.json" python3 "$ROOT/scripts/bench/run.py" --root "$t" 2> "$t/err.txt"; then
    fail anUnknownIdFails "passed"
fi

if [ "$FAILED" -ne 0 ]; then
    exit 1
fi
echo "test-bench.sh: ok"
