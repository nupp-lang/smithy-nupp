#!/bin/sh
# Tests scripts/coverage-test.sh in a small tree whose scripts/pkg.sh is a
# stub that prints the pinned runner's summary line (tests/run.lua of the
# compiler) and exits as STUB_EXIT says: a pass, a failure, a skip, the
# "not executed" form, a colored line, no summary, and a suite no package
# holds.
set -eu
ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT INT TERM
FAILED=0

fail() {
    echo "test-coverage.sh: FAIL $1: $2" >&2
    FAILED=1
}

t="$TMP/tree"
mkdir -p "$t/scripts" "$t/packages/smithy-x/tests"
cp "$ROOT/scripts/coverage-test.sh" "$t/scripts/coverage-test.sh"
: > "$t/packages/smithy-x/tests/xtest.nupp"
printf '%s\n' '#!/bin/sh' 'echo "args: $*"' 'printf "%b\n" "$STUB_LINE"' 'exit "$STUB_EXIT"' > "$t/scripts/pkg.sh"

# Runs the script with the stub's summary line and exit; prints the last line
# and the exit code.
run() {
    if STUB_LINE=$1 STUB_EXIT=$2 sh "$t/scripts/coverage-test.sh" "$3" > "$t/out.txt" 2>&1; then
        code=0
    else
        code=$?
    fi
    echo "$(tail -1 "$t/out.txt")|$code"
}

[ "$(run '3 tests, 1 passed, 0 skipped, 0 failed (5.0ms)' 0 xtest/a)" = "PASS xtest/a|0" ] || fail aPass "$(cat "$t/out.txt")"
grep -q 'args: smithy-x test --case=xtest/a' "$t/out.txt" || fail theCaseRunsInItsPackage "$(cat "$t/out.txt")"
[ "$(run '1 tests, 0 passed, 0 skipped, 1 failed (5.0ms)' 1 xtest/a)" = "FAIL xtest/a|1" ] || fail aFailure "$(cat "$t/out.txt")"
[ "$(run '1 tests, 0 passed, 1 skipped, 0 failed (5.0ms)' 0 xtest/a)" = "SKIP xtest/a|0" ] || fail aSkip "$(cat "$t/out.txt")"
[ "$(run '2 tests, 1 passed, 0 skipped, 1 not executed, 0 failed (5.0ms)' 0 xtest/a)" = "PASS xtest/a|0" ] || fail theNotExecutedForm "$(cat "$t/out.txt")"
[ "$(run '2 tests, 0 passed, 0 skipped, 1 not executed, 1 failed (5.0ms)' 0 xtest/a)" = "FAIL xtest/a|1" ] || fail aFailedCountFailsEvenOnExitZero "$(cat "$t/out.txt")"
[ "$(run '\033[1;32m1 tests, 1 passed, 0 skipped, 0 failed (5.0ms)\033[0m' 0 xtest/a)" = "PASS xtest/a|0" ] || fail aColoredLine "$(cat "$t/out.txt")"
case "$(run 'error: NUPP2008' 3 xtest/a)" in
    *PASS* | *FAIL* | *SKIP*) fail noSummaryPrintsNoMarker "$(cat "$t/out.txt")" ;;
    *"|3") ;;
    *) fail noSummaryKeepsTheExit "$(cat "$t/out.txt")" ;;
esac
[ "$(run 'unused' 0 nosuch/a)" = "|0" ] || fail aSuiteNoPackageHoldsIsMissing "$(cat "$t/out.txt")"
if sh "$t/scripts/coverage-test.sh" notanid > "$t/out.txt" 2>&1; then
    fail anIdWithoutACaseIsRefused "passed"
fi

if [ "$FAILED" -ne 0 ]; then
    exit 1
fi
echo "test-coverage.sh: ok"
