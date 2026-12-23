#!/bin/sh
# Verifies the compiler once, then builds and tests each package in
# dependency order. A package with no src directory yet is skipped by name.
#
#   sh scripts/check-all.sh
#
# Exits 66 when packages/ holds a directory the fixed order does not name, and
# otherwise with the first failing step's exit code.
set -eu

ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
PKG="$ROOT/scripts/package-command.sh"

# Fixed dependency order, shared with bootstrap.sh.
PACKAGES="smithy-model smithy-retry smithy-telemetry smithy-compat smithy-http smithy-schema smithy-auth smithy-credentials smithy-serverprotocol smithy-codec smithy-eventstream smithy-endpoints smithy-client smithy-binding smithy-dynamic smithy-transport smithy-aws smithy-codegen smithy-conformance"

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

for pkg in $PACKAGES; do
    if [ ! -d "$ROOT/packages/$pkg/src" ]; then
        echo "check-all.sh: skipping $pkg (no src yet)"
        continue
    fi
    # The generated library manifests use the default target for tests.
    # Its build type-checks every included module before the runner starts.
    step "$pkg test" sh "$PKG" "$COMPILER" "$pkg" test
done
echo "check-all.sh: ok"
