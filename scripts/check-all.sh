#!/bin/sh
# Verifies the compiler once, then builds and tests every package. A package
# with no src directory yet is skipped by name.
#
#   sh scripts/check-all.sh
#
# Each package builds from its own include roots, so no package reads
# another's build output and they can run side by side. CHECK_ALL_LANES
# packages run at once (default 2), each taking the next package of the
# longest-first SCHEDULE when it finishes one. Each package's output goes to
# its own log, printed whole as soon as the package finishes. Once a package
# fails, no lane starts another. A summary in the fixed dependency order
# closes the run, and the script exits with the status of the first package
# in that order that failed. On INT or TERM it stops the running packages,
# prints every log not yet printed, the unfinished ones included, and exits
# 130 or 143; on any other early exit it prints them too.
#
# Exits 66 when packages/ holds a directory the fixed order does not name, and
# otherwise with the first failing step's exit code.
set -eu

ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
PKG="$ROOT/scripts/package-command.sh"

# Fixed dependency order, shared with bootstrap.sh.
PACKAGES="smithy-model smithy-retry smithy-telemetry smithy-compat smithy-http smithy-schema smithy-auth smithy-credentials smithy-serverprotocol smithy-codec smithy-eventstream smithy-endpoints smithy-client smithy-binding smithy-dynamic smithy-transport smithy-aws smithy-codegen smithy-conformance"

# Start order, longest first, from the per-package times of the CI build at
# 53c0d3a. A package it leaves out starts last, in the fixed order.
SCHEDULE="smithy-conformance smithy-client smithy-schema smithy-binding smithy-model smithy-endpoints smithy-aws smithy-dynamic smithy-codec smithy-auth smithy-credentials smithy-serverprotocol smithy-compat smithy-eventstream smithy-http smithy-transport smithy-retry smithy-telemetry"

LANES=${CHECK_ALL_LANES:-2}
case "$LANES" in
    ''|*[!0-9]*|0)
        echo "check-all.sh: CHECK_ALL_LANES must be a positive integer" >&2
        exit 2
        ;;
esac

if [ -d "$ROOT/packages" ]; then
    for dir in "$ROOT"/packages/*/; do
        [ -d "$dir" ] || continue
        name=$(basename -- "$dir")
        case " $PACKAGES " in
            *" $name "*) ;;
            *) echo "check-all.sh: packages/$name is not in the fixed package order" >&2; exit 66 ;;
        esac
    done
fi

# Runs one step and stops at the first failure with its exit code.
step() {
    label=$1
    shift
    status=0
    "$@" || status=$?
    if [ "$status" -ne 0 ]; then
        echo "check-all.sh: $label failed (exit $status)" >&2
        exit "$status"
    fi
}

COMPAT_MAIN="$ROOT/packages/smithy-compat/src/smithy/compat/main.nupp"
. "$ROOT/scripts/pinned-compiler.sh"
verify_compiler_pin
step "bootstrap.sh --verify" sh "$ROOT/scripts/bootstrap.sh" --verify
if [ -f "$COMPAT_MAIN" ]; then
    step "smithy-compat verify" run_compat verify
fi

# The packages to test, in start order.
queue=""
for pkg in $SCHEDULE $PACKAGES; do
    [ -d "$ROOT/packages/$pkg/src" ] || continue
    case " $queue " in
        *" $pkg "*) ;;
        *) queue="$queue $pkg" ;;
    esac
done

RUN=$(mktemp -d)
lane_pids=""

# Prints every package log not printed yet, marking an unfinished one.
flush() {
    for pkg in $queue; do
        [ -e "$RUN/$pkg.log" ] && [ ! -e "$RUN/$pkg.shown" ] || continue
        if [ -e "$RUN/$pkg.done" ]; then
            echo "check-all.sh: $pkg test"
        else
            echo "check-all.sh: $pkg test (unfinished)"
        fi
        cat "$RUN/$pkg.log"
    done
}

# Stops process $1 and every process under it, children first, so the
# compiler's test workers stop with it. pgrep -P lists a process's children
# on Linux and macOS.
kill_tree() {
    for child in $(pgrep -P "$1" 2>/dev/null || :); do
        kill_tree "$child"
    done
    kill -TERM "$1" 2>/dev/null || :
}

# Stops the lanes and the packages they run, then prints what exists.
stop() {
    trap - INT TERM EXIT
    for pid in $lane_pids; do kill "$pid" 2>/dev/null || :; done
    for file in "$RUN"/*.pid; do
        [ -e "$file" ] || continue
        kill_tree "$(cat "$file")"
    done
    flush
    echo "check-all.sh: interrupted" >&2
    rm -rf "$RUN"
    exit "$1"
}
trap 'stop 130' INT
trap 'stop 143' TERM
trap 'status=$?; trap - EXIT; flush; rm -rf "$RUN"; exit "$status"' EXIT

# Prints one finished package's log whole, one package at a time.
show() {
    until mkdir "$RUN/print.lock" 2>/dev/null; do sleep 1; done
    read -r status seconds <"$RUN/$1.done"
    echo "check-all.sh: $1 test"
    cat "$RUN/$1.log"
    echo "check-all.sh: $1 test took ${seconds}s (exit $status)"
    : >"$RUN/$1.shown"
    rmdir "$RUN/print.lock"
}

# One lane: takes each queued package no other lane has taken, mkdir being
# the atomic claim, until the queue is empty or a package has failed.
lane() {
    for pkg in $queue; do
        [ ! -e "$RUN/failed" ] || return 0
        mkdir "$RUN/$pkg.claim" 2>/dev/null || continue
        started=$(date +%s)
        status=0
        # The generated library manifests use the default target for tests.
        # Its build type-checks every included module before the runner
        # starts. --fresh reuses no earlier test result.
        sh "$PKG" "$COMPILER" "$pkg" test --fresh >"$RUN/$pkg.log" 2>&1 &
        echo "$!" >"$RUN/$pkg.pid"
        wait "$!" || status=$?
        rm -f "$RUN/$pkg.pid"
        [ "$status" -eq 0 ] || : >"$RUN/failed"
        echo "$status $(($(date +%s) - started))" >"$RUN/$pkg.done"
        show "$pkg"
    done
}

lanes=0
while [ "$lanes" -lt "$LANES" ]; do
    lane &
    lane_pids="$lane_pids $!"
    lanes=$((lanes + 1))
done
wait

first=0
for pkg in $PACKAGES; do
    if [ ! -d "$ROOT/packages/$pkg/src" ]; then
        echo "check-all.sh: skipping $pkg (no src yet)"
        continue
    fi
    if [ ! -e "$RUN/$pkg.done" ]; then
        if [ -e "$RUN/failed" ]; then
            echo "check-all.sh: $pkg not run: a package failed first"
            continue
        fi
        echo "check-all.sh: $pkg test has no result" >&2
        exit 1
    fi
    read -r status seconds <"$RUN/$pkg.done"
    echo "check-all.sh: $pkg: exit $status, ${seconds}s"
    if [ "$status" -ne 0 ]; then
        echo "check-all.sh: $pkg test failed (exit $status)" >&2
        [ "$first" -ne 0 ] || first=$status
    fi
done
if [ "$first" -ne 0 ]; then
    exit "$first"
fi
echo "check-all.sh: ok"
