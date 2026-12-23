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
    # after it in the fixed order, so the printed order shows which one rules.
    mkdir -p "$repo/packages/smithy-model/src" "$repo/packages/smithy-client/src" "$repo/packages/smithy-compat/src/smithy/compat"
    touch "$repo/packages/smithy-compat/src/smithy/compat/main.nupp"

    main=src/smithy/compat/main.nupp
    for lanes in 1 2 3; do
        run "$repo" env STUB_STATUS=0 CHECK_ALL_LANES=$lanes NUPP_HOME="$STUB" NUPP_TEST_JOBS=1 sh "$repo/scripts/check-all.sh"
        [ "$STATUS" -eq 0 ] || fail "$name" "$lanes lanes: $OUT"
        [ "$(head -n 1 "$LOG")" = "run $main verify" ] || fail "$name" "$lanes lanes: verify did not run first: $(cat "$LOG")"
        [ "$(grep -c '^test --jobs=1 --fresh$' "$LOG")" -eq 3 ] || fail "$name" "$lanes lanes: not one fresh test run per package: $(cat "$LOG")"
        order=$(echo "$OUT" | sed -n 's/^check-all.sh: \(smithy-[a-z]*\) test$/\1/p' | tr '\n' ' ')
        [ "$order" = "smithy-model smithy-compat smithy-client " ] || fail "$name" "$lanes lanes: printed out of the fixed order: $order"
        [ "$(echo "$OUT" | grep -c 'test took [0-9]*s (exit 0)')" -eq 3 ] || fail "$name" "$lanes lanes: missing timing lines: $OUT"
        echo "$OUT" | tail -n 1 | grep -qx 'check-all.sh: ok' || fail "$name" "$lanes lanes: no ok line"
    done

    run "$repo" env STUB_STATUS=0 STUB_FAIL_AT="run $main verify" NUPP_HOME="$STUB" sh "$repo/scripts/check-all.sh"
    [ "$STATUS" -eq 7 ] && [ "$(cat "$LOG")" = "run $main verify" ] || fail "$name" "continued after compatibility failure"

    # A failure in a later package of the fixed order: every package still
    # runs, and the script exits with that package's status.
    run "$repo" env STUB_STATUS=0 STUB_FAIL_IN="smithy-client=9" NUPP_HOME="$STUB" NUPP_TEST_JOBS=1 sh "$repo/scripts/check-all.sh"
    [ "$STATUS" -eq 9 ] || fail "$name" "lost failing package status: $STATUS $OUT"
    echo "$OUT" | grep -q 'smithy-client test failed (exit 9)' || fail "$name" "lost failing package name: $OUT"
    [ "$(grep -c '^test ' "$LOG")" -eq 3 ] || fail "$name" "stopped before every package ran: $(cat "$LOG")"
    ! echo "$OUT" | grep -q 'check-all.sh: ok' || fail "$name" "printed ok after a failure"

    # Two failures: the first in the fixed order sets the status, though
    # smithy-client starts first.
    for lanes in 1 2; do
        run "$repo" env STUB_STATUS=0 CHECK_ALL_LANES=$lanes STUB_FAIL_IN="smithy-client=9 smithy-model=8" NUPP_HOME="$STUB" NUPP_TEST_JOBS=1 sh "$repo/scripts/check-all.sh"
        [ "$STATUS" -eq 8 ] || fail "$name" "$lanes lanes: exited $STATUS, want smithy-model's 8"
        echo "$OUT" | grep -q 'smithy-client test failed (exit 9)' || fail "$name" "$lanes lanes: lost the second failure: $OUT"
    done

    run "$repo" env STUB_STATUS=0 CHECK_ALL_LANES=0 NUPP_HOME="$STUB" sh "$repo/scripts/check-all.sh"
    [ "$STATUS" -eq 2 ] || fail "$name" "CHECK_ALL_LANES=0 exited $STATUS, want 2"
}

for t in refusesDifferentCompilerCommit refusesUnsetOrInvalidCompilerHome passesThroughUnguardedSubcommands checksEachPackageOnce; do
    "$t"
    echo "test-wrapper.sh: ok $t"
done
