#!/bin/sh
# Tests scripts/fuzz.sh on small trees: no list, a failing list, {path}
# filled as run_capped.py fills it, the checkpoint split and a failing target.
set -eu
ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT INT TERM
FAILED=0

fail() {
    echo "test-fuzz.sh: FAIL $1: $2" >&2
    FAILED=1
}

# Writes a tree whose check.json has the fuzz list and run given.
tree() {
    mkdir -p "$1/rewrite"
    python3 -c 'import json,sys; json.dump({"author": {"fuzz": {"list": sys.argv[2] or None, "run": sys.argv[3] or None}}}, open(sys.argv[1], "w"))' \
        "$1/rewrite/check.json" "$2" "$3"
}

run() {
    if sh "$ROOT/scripts/fuzz.sh" rewrite/check.json --mode "$2" --root "$1" > "$1/out.txt" 2>&1; then
        echo 0
    else
        echo $?
    fi
}

t="$TMP/none"; tree "$t" "" ""
[ "$(run "$t" long)" = 0 ] || fail noListPasses "$(cat "$t/out.txt")"
grep -q 'no fuzz targets yet' "$t/out.txt" || fail noListSaysSo "$(cat "$t/out.txt")"

t="$TMP/badlist"; tree "$t" "exit 3" "true"
[ "$(run "$t" long)" = 3 ] || fail aFailingListFailsWithItsStatus "$(cat "$t/out.txt")"

t="$TMP/paths"; tree "$t" "printf 'a src/x,src/y\nb\n# note\n'" "echo {case} {path} {seconds} >> calls.txt"
[ "$(run "$t" long)" = 0 ] || fail pathsRun "$(cat "$t/out.txt")"
[ "$(cat "$t/calls.txt" | tr '\n' '|')" = "a src/x 300|b . 300|" ] || fail theFirstPathOrDotFillsPath "$(cat "$t/calls.txt")"

rm -f "$t/calls.txt"
[ "$(run "$t" checkpoint)" = 0 ] || fail checkpointRuns "$(cat "$t/out.txt")"
[ "$(cat "$t/calls.txt" | tr '\n' '|')" = "a src/x 30|b . 30|" ] || fail aCheckpointSplitsSixtySeconds "$(cat "$t/calls.txt")"

t="$TMP/target"; tree "$t" "printf 'good\nbad\n'" "test {case} = good"
[ "$(run "$t" long)" = 1 ] || fail aFailingTargetFailsTheLeg "$(cat "$t/out.txt")"
grep -q 'FAIL bad' "$t/out.txt" || fail theFailingTargetIsNamed "$(cat "$t/out.txt")"

[ "$(run "$t" sometimes)" = 2 ] || fail anUnknownModeIsRefused "$(cat "$t/out.txt")"

if [ "$FAILED" -ne 0 ]; then
    exit 1
fi
echo "test-fuzz.sh: ok"
