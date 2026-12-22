#!/bin/sh
# Runs one test of the coverage record, <suite>/<case>, in the package whose
# tests/ holds <suite>.nupp, and prints one line run_coherence.py reads:
# "PASS <id>", "FAIL <id>" or "SKIP <id>". A test no package holds, a case
# the suite lacks, or a run with no summary line prints nothing, so the row
# reads as missing; a run with no summary that exits non-zero still fails
# its command.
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
# The pinned runner's summary (tests/run.lua of the compiler):
# "<n> tests, <p> passed, <s> skipped, [<x> not executed, ]<f> failed (<ms>ms)",
# colored only on a terminal; any color is stripped first.
ESC=$(printf '\033')
summary=$(sed "s/$ESC\[[0-9;]*m//g" "$LOG" |
    grep -E '^[0-9]+ tests, [0-9]+ passed, [0-9]+ skipped, ([0-9]+ not executed, )?[0-9]+ failed' | tail -1 || true)
[ -n "$summary" ] || exit "$status"
passed=$(printf '%s\n' "$summary" | awk '{print $3}')
skipped=$(printf '%s\n' "$summary" | awk '{print $5}')
failed=$(printf '%s\n' "$summary" | sed -E 's/.* ([0-9]+) failed.*/\1/')
if [ "$status" -ne 0 ] || [ "$failed" -gt 0 ]; then
    echo "FAIL $id"
    [ "$status" -ne 0 ] || status=1
    exit "$status"
fi
if [ "$passed" -gt 0 ]; then
    echo "PASS $id"
elif [ "$skipped" -gt 0 ]; then
    echo "SKIP $id"
fi
