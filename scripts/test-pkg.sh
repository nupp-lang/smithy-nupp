#!/bin/sh
# Shell tests for the package runner's test-worker limit.
#
#   sh scripts/test-pkg.sh
set -eu

ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT INT TERM

fail() {
    echo "test-pkg.sh: FAIL $1: $2" >&2
    exit 1
}

mkdir -p "$TMP/repo/scripts" "$TMP/repo/bin" "$TMP/repo/packages/example"
cp "$ROOT/scripts/pkg.sh" "$ROOT/scripts/package-command.sh" "$TMP/repo/scripts/"
LOG="$TMP/compiler.log"
cat >"$TMP/repo/bin/nupp" <<EOF
#!/bin/sh
printf '%s\\n' "\$*" >"$LOG"
exit 0
EOF
chmod +x "$TMP/repo/bin/nupp"

run() {
    : >"$LOG"
    STATUS=0
    OUT=$("$@" 2>&1) || STATUS=$?
}

defaultsTestJobsToTwo() {
    name=defaultsTestJobsToTwo
    run sh "$TMP/repo/scripts/pkg.sh" example test
    [ "$STATUS" -eq 0 ] || fail "$name" "exited $STATUS: $OUT"
    [ "$(cat "$LOG")" = "test --jobs=2" ] || fail "$name" "passed '$(cat "$LOG")'"
}

honorsEnvironmentOverride() {
    name=honorsEnvironmentOverride
    run env NUPP_TEST_JOBS=1 sh "$TMP/repo/scripts/pkg.sh" example test path/to/test.nupp
    [ "$STATUS" -eq 0 ] || fail "$name" "exited $STATUS: $OUT"
    [ "$(cat "$LOG")" = "test --jobs=1 path/to/test.nupp" ] || fail "$name" "passed '$(cat "$LOG")'"
}

preservesExplicitJobs() {
    name=preservesExplicitJobs
    run env NUPP_TEST_JOBS=1 sh "$TMP/repo/scripts/pkg.sh" example test --jobs=3
    [ "$STATUS" -eq 0 ] || fail "$name" "--jobs=3 exited $STATUS: $OUT"
    [ "$(cat "$LOG")" = "test --jobs=3" ] || fail "$name" "--jobs=3 passed '$(cat "$LOG")'"

    run env NUPP_TEST_JOBS=1 sh "$TMP/repo/scripts/pkg.sh" example test --jobs 4
    [ "$STATUS" -eq 0 ] || fail "$name" "--jobs 4 exited $STATUS: $OUT"
    [ "$(cat "$LOG")" = "test --jobs 4" ] || fail "$name" "--jobs 4 passed '$(cat "$LOG")'"
}

leavesOtherSubcommandsUnchanged() {
    name=leavesOtherSubcommandsUnchanged
    run env NUPP_TEST_JOBS=1 sh "$TMP/repo/scripts/pkg.sh" example build --release
    [ "$STATUS" -eq 0 ] || fail "$name" "exited $STATUS: $OUT"
    [ "$(cat "$LOG")" = "build --release" ] || fail "$name" "passed '$(cat "$LOG")'"
}

rejectsInvalidEnvironmentOverride() {
    name=rejectsInvalidEnvironmentOverride
    for value in 0 nope; do
        run env NUPP_TEST_JOBS="$value" sh "$TMP/repo/scripts/pkg.sh" example test
        [ "$STATUS" -eq 2 ] || fail "$name" "'$value' exited $STATUS, want 2"
        echo "$OUT" | grep -q "positive integer" || fail "$name" "'$value' output lacks validation: $OUT"
        [ ! -s "$LOG" ] || fail "$name" "'$value' started the compiler"
    done
}

for test in \
    defaultsTestJobsToTwo \
    honorsEnvironmentOverride \
    preservesExplicitJobs \
    leavesOtherSubcommandsUnchanged \
    rejectsInvalidEnvironmentOverride
do
    "$test"
    echo "test-pkg.sh: ok $test"
done
