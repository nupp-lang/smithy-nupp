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
# its own log, printed in the fixed dependency order once all have run, with
# a timing line per package. Every package runs; the script then exits with
# the status of the first package in the fixed order that failed.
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
trap 'rm -rf "$RUN"' EXIT INT TERM

# One lane: takes each queued package no other lane has taken, mkdir being
# the atomic claim, and runs its tests into its own log.
lane() {
    for pkg in $queue; do
        mkdir "$RUN/$pkg.claim" 2>/dev/null || continue
        started=$(date +%s)
        status=0
        # The generated library manifests use the default target for tests.
        # Its build type-checks every included module before the runner
        # starts. --fresh reuses no earlier test result.
        sh "$PKG" "$COMPILER" "$pkg" test --fresh >"$RUN/$pkg.log" 2>&1 || status=$?
        echo "$status $(($(date +%s) - started))" >"$RUN/$pkg.done"
    done
}

lanes=0
while [ "$lanes" -lt "$LANES" ]; do
    lane &
    lanes=$((lanes + 1))
done
wait

first=0
for pkg in $PACKAGES; do
    if [ ! -d "$ROOT/packages/$pkg/src" ]; then
        echo "check-all.sh: skipping $pkg (no src yet)"
        continue
    fi
    echo "check-all.sh: $pkg test"
    cat "$RUN/$pkg.log"
    read -r status seconds <"$RUN/$pkg.done"
    echo "check-all.sh: $pkg test took ${seconds}s (exit $status)"
    if [ "$status" -ne 0 ]; then
        echo "check-all.sh: $pkg test failed (exit $status)" >&2
        [ "$first" -ne 0 ] || first=$status
    fi
done
if [ "$first" -ne 0 ]; then
    exit "$first"
fi
echo "check-all.sh: ok"
