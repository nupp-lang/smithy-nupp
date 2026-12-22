#!/bin/sh
# Runs one test of the coverage record, <suite>/<case>, in the package whose
# tests/ holds <suite>.nupp, and prints one line run_coherence.py reads:
# "PASS <id>", "FAIL <id>" or "SKIP <id>". A test no package holds, or a case
# the suite lacks, prints nothing, so the row reads as missing.
#
#   sh scripts/coverage-test.sh depchecktest/sidePairs
set -eu
ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
id=$1
suite=${id%%/*}
case "$id" in
    */*) ;;
    *) echo "coverage-test.sh: a test ID is <suite>/<case>" >&2; exit 2 ;;
esac
package=""
for dir in "$ROOT"/packages/*/; do
    if [ -f "$dir/tests/$suite.nupp" ]; then
        package=$(basename -- "$dir")
        break
    fi
done
[ -n "$package" ] || exit 0
LOG=$(mktemp)
trap 'rm -f "$LOG"' EXIT INT TERM
if sh "$ROOT/scripts/pkg.sh" "$package" test "--case=$id" > "$LOG" 2>&1; then
    status=0
else
    status=$?
fi
cat "$LOG"
# The runner's summary: "<n> tests, <p> passed, <s> skipped, <f> failed".
summary=$(grep -E '^[0-9]+ tests, [0-9]+ passed, [0-9]+ skipped, [0-9]+ failed' "$LOG" | tail -1 || true)
total=$(printf '%s' "$summary" | awk '{print $1}')
passed=$(printf '%s' "$summary" | awk '{print $3}')
skipped=$(printf '%s' "$summary" | awk '{print $5}')
if [ -z "$total" ] || [ "$total" -eq 0 ]; then
    exit 0
fi
if [ "$status" -ne 0 ]; then
    echo "FAIL $id"
    exit "$status"
fi
if [ "$passed" -eq 0 ] && [ "$skipped" -gt 0 ]; then
    echo "SKIP $id"
else
    echo "PASS $id"
fi
