#!/bin/sh
# Shell test for bin/nupp. Runs copies of the wrapper against a stub NUPP_HOME
# that holds a fake compiler, so the refusal paths need no second real compiler.
#
#   sh scripts/test-wrapper.sh
set -eu

ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT INT TERM

fail() {
    echo "test-wrapper.sh: FAIL $1: $2" >&2
    exit 1
}

# A stub Nupp checkout: a git repository whose bin/nupp logs its arguments.
STUB="$TMP/nupp-home"
mkdir -p "$STUB/bin"
LOG="$TMP/stub.log"
cat >"$STUB/bin/nupp" <<EOF
#!/bin/sh
echo "\$*" >>"$LOG"
if [ -n "\${STUB_FAIL_AT:-}" ] && [ "\$*" = "\$STUB_FAIL_AT" ]; then exit 7; fi
# STUB_SLEEP seconds pass before a test run returns; STUB_PIDS collects the
# process IDs of test runs.
if [ "\${1:-}" = test ]; then
    echo "running in \$(basename "\$PWD")"
    [ -z "\${STUB_PIDS:-}" ] || echo "\$\$" >>"\$STUB_PIDS"
    [ "\${STUB_SLEEP:-0}" -eq 0 ] || sleep "\$STUB_SLEEP"
    for pair in \${STUB_SLEEP_IN:-}; do
        if [ "\${pair%%=*}" = "\$(basename "\$PWD")" ]; then sleep "\${pair#*=}"; fi
    done
fi
# STUB_FAIL_IN lists package=status pairs: a run in that package exits so.
for pair in \${STUB_FAIL_IN:-}; do
    if [ "\${pair%%=*}" = "\$(basename "\$PWD")" ]; then exit "\${pair#*=}"; fi
done
exit "\${STUB_STATUS:-7}"
EOF
chmod +x "$STUB/bin/nupp"
git -C "$STUB" init -q
git -C "$STUB" add bin/nupp
git -C "$STUB" -c user.name=test -c user.email=test@example.invalid -c commit.gpgsign=false commit -q -m stub
STUB_COMMIT=$(git -C "$STUB" rev-parse HEAD)
PIN=$(sed -n 's/.*"compilerCommit"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$ROOT/nupp.pin.json")

# Makes a repository copy holding only the wrapper and the given pin file text.
make_repo() {
    dir="$TMP/$1"
    mkdir -p "$dir/bin" "$dir/scripts"
    cp "$ROOT/scripts/pinned-compiler.sh" "$dir/scripts/"
    cp "$ROOT/bin/nupp" "$dir/bin/nupp"
    if [ -n "$2" ]; then
        printf '%s\n' "$2" >"$dir/nupp.pin.json"
    fi
    echo "$dir"
}

pin_json() {
    printf '{ "formatVersion": 1, "compilerCommit": "%s", "host": "macos-arm64", "milestone": "test" }' "$1"
}

# Runs a wrapper copy; sets STATUS and OUT, and clears the stub log first.
run() {
    repo=$1
    shift
    : >"$LOG"
    STATUS=0
    OUT=$("$@" 2>&1) || STATUS=$?
}

refusesDifferentCompilerCommit() {
    name=refusesDifferentCompilerCommit
    repo=$(make_repo pinned "$(cat "$ROOT/nupp.pin.json")")
    [ "$STUB_COMMIT" != "$PIN" ] || fail $name "stub commit equals the pin"
    for sub in build test run bench check fmt; do
        run "$repo" env NUPP_HOME="$STUB" sh "$repo/bin/nupp" "$sub" x
        [ "$STATUS" -eq 65 ] || fail $name "$sub exited $STATUS, want 65"
        echo "$OUT" | grep -q "expected $PIN, actual $STUB_COMMIT" || fail $name "$sub output lacks both commits: $OUT"
        [ ! -s "$LOG" ] || fail $name "$sub started the compiler"
    done
    # An option before the subcommand does not skip the guard.
    run "$repo" env NUPP_HOME="$STUB" sh "$repo/bin/nupp" --verbose build
    [ "$STATUS" -eq 65 ] || fail $name "--verbose build exited $STATUS, want 65"
    # A value-taking option before the subcommand does not skip the guard.
    run "$repo" env NUPP_HOME="$STUB" sh "$repo/bin/nupp" --manifest x.lua build
    [ "$STATUS" -eq 65 ] || fail $name "--manifest x.lua build exited $STATUS, want 65"
    run "$repo" env NUPP_HOME="$STUB" sh "$repo/bin/nupp" -C packages build
    [ "$STATUS" -eq 65 ] || fail $name "-C packages build exited $STATUS, want 65"
    [ ! -s "$LOG" ] || fail $name "an option value started the compiler"
    # An option value named like an unguarded subcommand does not skip the guard.
    for word in clean help version; do
        run "$repo" env NUPP_HOME="$STUB" sh "$repo/bin/nupp" -C "$word" build
        [ "$STATUS" -eq 65 ] || fail $name "-C $word build exited $STATUS, want 65"
        run "$repo" env NUPP_HOME="$STUB" sh "$repo/bin/nupp" --manifest "$word" build
        [ "$STATUS" -eq 65 ] || fail $name "--manifest $word build exited $STATUS, want 65"
    done
    [ ! -s "$LOG" ] || fail $name "an option value started the compiler"
    # The exact pinned commit is accepted and the arguments reach the compiler.
    repo=$(make_repo matching "$(pin_json "$STUB_COMMIT")")
    run "$repo" env NUPP_HOME="$STUB" sh "$repo/bin/nupp" build --flag
    [ "$STATUS" -eq 7 ] || fail $name "matching build exited $STATUS, want the compiler's 7"
    [ "$(cat "$LOG")" = "build --flag" ] || fail $name "matching build passed '$(cat "$LOG")'"
}

refusesUnsetOrInvalidCompilerHome() {
    name=refusesUnsetOrInvalidCompilerHome
    repo=$(make_repo home "$(cat "$ROOT/nupp.pin.json")")
    run "$repo" env -u NUPP_HOME sh "$repo/bin/nupp" build
    [ "$STATUS" -eq 64 ] || fail $name "unset NUPP_HOME exited $STATUS, want 64"
    echo "$OUT" | grep -q NUPP_HOME || fail $name "unset output does not name NUPP_HOME"
    run "$repo" env NUPP_HOME= sh "$repo/bin/nupp" build
    [ "$STATUS" -eq 64 ] || fail $name "empty NUPP_HOME exited $STATUS, want 64"
    run "$repo" env NUPP_HOME="$TMP/missing" sh "$repo/bin/nupp" build
    [ "$STATUS" -eq 64 ] || fail $name "NUPP_HOME without bin/nupp exited $STATUS, want 64"
    echo "$OUT" | grep -q NUPP_HOME || fail $name "invalid output does not name NUPP_HOME"
    mkdir -p "$TMP/nogit/bin"
    cp "$STUB/bin/nupp" "$TMP/nogit/bin/nupp"
    run "$repo" env NUPP_HOME="$TMP/nogit" GIT_CEILING_DIRECTORIES="$TMP" sh "$repo/bin/nupp" build
    [ "$STATUS" -eq 64 ] || fail $name "NUPP_HOME outside git exited $STATUS, want 64"
    [ ! -s "$LOG" ] || fail $name "an invalid NUPP_HOME started the compiler"

    repo=$(make_repo nopin "")
    run "$repo" env NUPP_HOME="$STUB" sh "$repo/bin/nupp" build
    [ "$STATUS" -eq 64 ] || fail $name "missing pin exited $STATUS, want 64"
    echo "$OUT" | grep -q nupp.pin.json || fail $name "missing pin output does not name nupp.pin.json"
    for bad in "343B2C5FE2F2DEAE80253D1E559C3A8E2A4F9E1F" "343b2c5f" "343b2c5fe2f2deae80253d1e559c3a8e2a4f9e1fz" ""; do
        repo=$(make_repo badpin "$(pin_json "$bad")")
        run "$repo" env NUPP_HOME="$STUB" sh "$repo/bin/nupp" build
        [ "$STATUS" -eq 64 ] || fail $name "pin '$bad' exited $STATUS, want 64"
        echo "$OUT" | grep -q nupp.pin.json || fail $name "pin '$bad' output does not name nupp.pin.json"
    done
    repo=$(make_repo malformed "not json")
    run "$repo" env NUPP_HOME="$STUB" sh "$repo/bin/nupp" build
    [ "$STATUS" -eq 64 ] || fail $name "malformed pin exited $STATUS, want 64"
    [ ! -s "$LOG" ] || fail $name "an unusable pin started the compiler"
}

passesThroughUnguardedSubcommands() {
    name=passesThroughUnguardedSubcommands
    # The stub's commit differs from this pin, so any guard run would refuse.
    repo=$(make_repo passthrough "$(cat "$ROOT/nupp.pin.json")")
    for sub in version help clean; do
        run "$repo" env NUPP_HOME="$STUB" sh "$repo/bin/nupp" "$sub" a b
        [ "$STATUS" -eq 7 ] || fail $name "$sub exited $STATUS, want the compiler's 7"
        [ "$(cat "$LOG")" = "$sub a b" ] || fail $name "$sub passed '$(cat "$LOG")'"
    done
    run "$repo" env NUPP_HOME="$STUB" sh "$repo/bin/nupp" --version
    [ "$STATUS" -eq 7 ] || fail $name "--version exited $STATUS, want the compiler's 7"
    [ "$(cat "$LOG")" = "--version" ] || fail $name "--version passed '$(cat "$LOG")'"
}

checksEachPackageOnce() {
    name=checksEachPackageOnce
    repo=$(make_repo batch "$(pin_json "$STUB_COMMIT")")
    cp "$ROOT/scripts/check-all.sh" "$ROOT/scripts/package-command.sh" "$ROOT/scripts/bootstrap.sh" "$repo/scripts/"
    cp "$ROOT/.stylua.toml" "$repo/.stylua.toml"
    sh "$repo/scripts/bootstrap.sh" >/dev/null
    # smithy-client starts before smithy-model in the schedule and comes
    # after it in the fixed order, so the summary shows which order rules.
    mkdir -p "$repo/packages/smithy-model/src" "$repo/packages/smithy-client/src" "$repo/packages/smithy-compat/src/smithy/compat"
    touch "$repo/packages/smithy-compat/src/smithy/compat/main.nupp"

    main=src/smithy/compat/main.nupp
    for lanes in 1 2 3; do
        run "$repo" env STUB_STATUS=0 CHECK_ALL_LANES=$lanes NUPP_HOME="$STUB" NUPP_TEST_JOBS=1 sh "$repo/scripts/check-all.sh"
        [ "$STATUS" -eq 0 ] || fail "$name" "$lanes lanes: $OUT"
        [ "$(head -n 1 "$LOG")" = "run $main verify" ] || fail "$name" "$lanes lanes: verify did not run first: $(cat "$LOG")"
        [ "$(grep -c '^test --jobs=1 --fresh$' "$LOG")" -eq 3 ] || fail "$name" "$lanes lanes: not one fresh test run per package: $(cat "$LOG")"
        for pkg in smithy-model smithy-compat smithy-client; do
            echo "$OUT" | grep -A 1 -x "check-all.sh: $pkg test" | grep -qx "running in $pkg" || fail "$name" "$lanes lanes: $pkg's log is not under its name: $OUT"
            echo "$OUT" | grep -qx "check-all.sh: $pkg test took [0-9]*s (exit 0)" || fail "$name" "$lanes lanes: no timing line for $pkg"
        done
        order=$(echo "$OUT" | sed -n 's/^check-all.sh: \(smithy-[a-z]*\): exit .*/\1/p' | tr '\n' ' ')
        [ "$order" = "smithy-model smithy-compat smithy-client " ] || fail "$name" "$lanes lanes: summary out of the fixed order: $order"
        echo "$OUT" | tail -n 1 | grep -qx 'check-all.sh: ok' || fail "$name" "$lanes lanes: no ok line"
    done

    # A log prints when its package finishes, while a slower one still runs.
    : >"$LOG"
    env STUB_STATUS=0 STUB_SLEEP_IN="smithy-client=10" CHECK_ALL_LANES=2 NUPP_HOME="$STUB" NUPP_TEST_JOBS=1 \
        sh "$repo/scripts/check-all.sh" >"$TMP/stream.out" 2>&1 &
    script=$!
    tries=0
    until grep -qx 'check-all.sh: smithy-model test took [0-9]*s (exit 0)' "$TMP/stream.out"; do
        tries=$((tries + 1))
        [ "$tries" -le 80 ] || { kill "$script"; fail "$name" "smithy-model's log waited for smithy-client: $(cat "$TMP/stream.out")"; }
        sleep 0.1
    done
    ! grep -q 'smithy-client test took' "$TMP/stream.out" || fail "$name" "smithy-client finished too soon to show streaming"
    status=0
    wait "$script" || status=$?
    [ "$status" -eq 0 ] || fail "$name" "streaming run exited $status"

    run "$repo" env STUB_STATUS=0 STUB_FAIL_AT="run $main verify" NUPP_HOME="$STUB" sh "$repo/scripts/check-all.sh"
    [ "$STATUS" -eq 7 ] && [ "$(cat "$LOG")" = "run $main verify" ] || fail "$name" "continued after compatibility failure"

    # One lane: after smithy-client fails, which starts first, no other
    # package starts, and the summary says so.
    run "$repo" env STUB_STATUS=0 CHECK_ALL_LANES=1 STUB_FAIL_IN="smithy-client=9" NUPP_HOME="$STUB" NUPP_TEST_JOBS=1 sh "$repo/scripts/check-all.sh"
    [ "$STATUS" -eq 9 ] || fail "$name" "lost failing package status: $STATUS $OUT"
    echo "$OUT" | grep -q 'smithy-client test failed (exit 9)' || fail "$name" "lost failing package name: $OUT"
    [ "$(grep -c '^test ' "$LOG")" -eq 1 ] || fail "$name" "started a package after a failure: $(cat "$LOG")"
    echo "$OUT" | grep -qx 'check-all.sh: smithy-model not run: a package failed first' || fail "$name" "no not-run line: $OUT"
    ! echo "$OUT" | grep -q 'check-all.sh: ok' || fail "$name" "printed ok after a failure"

    # Two lanes, two failures running together: the first in the fixed order
    # sets the status, though smithy-client starts first.
    run "$repo" env STUB_STATUS=0 STUB_SLEEP=1 CHECK_ALL_LANES=2 STUB_FAIL_IN="smithy-client=9 smithy-model=8" NUPP_HOME="$STUB" NUPP_TEST_JOBS=1 sh "$repo/scripts/check-all.sh"
    [ "$STATUS" -eq 8 ] || fail "$name" "exited $STATUS, want smithy-model's 8: $OUT"
    echo "$OUT" | grep -q 'smithy-client test failed (exit 9)' || fail "$name" "lost the second failure: $OUT"
    echo "$OUT" | grep -qx 'check-all.sh: smithy-compat not run: a package failed first' || fail "$name" "started smithy-compat after the failures: $OUT"

    run "$repo" env STUB_STATUS=0 CHECK_ALL_LANES=0 NUPP_HOME="$STUB" sh "$repo/scripts/check-all.sh"
    [ "$STATUS" -eq 2 ] || fail "$name" "CHECK_ALL_LANES=0 exited $STATUS, want 2"
}

# TERM while two packages run: the script stops them, prints both logs as
# unfinished and exits 143.
printsLogsOnTerm() {
    name=printsLogsOnTerm
    repo="$TMP/batch"
    pids="$TMP/stub-pids"
    : >"$LOG"
    : >"$pids"
    env STUB_STATUS=0 STUB_SLEEP=30 STUB_PIDS="$pids" CHECK_ALL_LANES=2 NUPP_HOME="$STUB" NUPP_TEST_JOBS=1 \
        sh "$repo/scripts/check-all.sh" >"$TMP/term.out" 2>&1 &
    script=$!
    tries=0
    until [ "$(wc -l <"$pids")" -ge 2 ]; do
        tries=$((tries + 1))
        [ "$tries" -le 100 ] || { kill "$script"; fail "$name" "two packages never started"; }
        sleep 0.1
    done
    kill -TERM "$script"
    status=0
    wait "$script" || status=$?
    [ "$status" -eq 143 ] || fail "$name" "exited $status, want 143: $(cat "$TMP/term.out")"
    [ "$(grep -c '^check-all.sh: smithy-[a-z]* test (unfinished)$' "$TMP/term.out")" -eq 2 ] || fail "$name" "unfinished logs not printed: $(cat "$TMP/term.out")"
    [ "$(grep -c '^running in smithy-' "$TMP/term.out")" -eq 2 ] || fail "$name" "log text not printed: $(cat "$TMP/term.out")"
    grep -qx 'check-all.sh: interrupted' "$TMP/term.out" || fail "$name" "no interrupted line"
    # A stopped run may take a moment to go, and an unreaped one shows as a
    # zombie, which counts as stopped.
    while read -r pid; do
        tries=0
        while state=$(ps -o stat= -p "$pid" 2>/dev/null) && [ -n "$state" ] && [ "${state#Z}" = "$state" ]; do
            tries=$((tries + 1))
            [ "$tries" -le 30 ] || fail "$name" "package run $pid still alive ($state)"
            sleep 0.1
        done
    done <"$pids"
}

for t in refusesDifferentCompilerCommit refusesUnsetOrInvalidCompilerHome passesThroughUnguardedSubcommands checksEachPackageOnce printsLogsOnTerm; do
    "$t"
    echo "test-wrapper.sh: ok $t"
done
