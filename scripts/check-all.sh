#!/bin/sh
# Runs the guard checks, then check, build, and test for every package in
# dependency order. A package with no src directory yet is skipped by name.
#
#   sh scripts/check-all.sh
#
# Exits 66 when packages/ holds a directory the fixed order does not name, and
# otherwise with the first failing step's exit code.
set -eu

ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
PKG="$ROOT/scripts/pkg.sh"

# Fixed dependency order, shared with bootstrap.sh.
PACKAGES="smithy-model smithy-compat smithy-schema smithy-http smithy-codec smithy-binding smithy-endpoints smithy-client smithy-dynamic smithy-transport smithy-aws smithy-endpoint-compiler smithy-codegen smithy-conformance"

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
if [ -f "$COMPAT_MAIN" ]; then
    step "smithy-compat pin" sh "$PKG" smithy-compat run src/smithy/compat/main.nupp pin
fi
step "bootstrap.sh --verify" sh "$ROOT/scripts/bootstrap.sh" --verify
if [ -f "$COMPAT_MAIN" ]; then
    step "smithy-compat boundaries" sh "$PKG" smithy-compat run src/smithy/compat/main.nupp boundaries
    step "smithy-compat surface" sh "$PKG" smithy-compat run src/smithy/compat/main.nupp surface
fi

for pkg in $PACKAGES; do
    if [ ! -d "$ROOT/packages/$pkg/src" ]; then
        echo "check-all.sh: skipping $pkg (no src yet)"
        continue
    fi
    for sub in check build test; do
        step "$pkg $sub" sh "$PKG" "$pkg" "$sub"
    done
done
echo "check-all.sh: ok"
