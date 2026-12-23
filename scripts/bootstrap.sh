#!/bin/sh
# Writes and verifies the repository's Nupp manifests: the root nupp.lua, one
# nupp.lua per package under packages/, and services/slice/nupp.lua.
#
#   sh scripts/bootstrap.sh            write missing manifests; exit 3 on a differing one
#   sh scripts/bootstrap.sh --force    overwrite every manifest with its generated content
#   sh scripts/bootstrap.sh --verify   write nothing; exit 1 naming the first drifted manifest
#
# Manifests are generated in StyLua's layout (.stylua.toml), so stylua must be
# on PATH; without it the script exits 69.
#
# Nupp resolves imports only from the project root and its include roots, and the
# manifest has no test-only include key. So each package keeps two lists, its
# source roots and its test roots, and include is src, then the source roots,
# then the test roots.
set -eu

ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)

# Fixed dependency order, shared with check-all.sh.
PACKAGES="smithy-model smithy-retry smithy-telemetry smithy-compat smithy-http smithy-schema smithy-auth smithy-credentials smithy-serverprotocol smithy-codec smithy-eventstream smithy-endpoints smithy-client smithy-binding smithy-dynamic smithy-transport smithy-aws smithy-codegen smithy-conformance"

# The src roots of a package's transitive architecture dependencies, in
# dependency order.
src_roots() {
    case "$1" in
        smithy-schema) echo "../smithy-model/src ../smithy-http/src" ;;
        smithy-transport) echo "../smithy-http/src" ;;
        smithy-auth) echo "../smithy-model/src ../smithy-schema/src ../smithy-http/src" ;;
        smithy-credentials) echo "../smithy-model/src ../smithy-schema/src ../smithy-http/src ../smithy-retry/src ../smithy-auth/src" ;;
        smithy-serverprotocol) echo "../smithy-model/src ../smithy-schema/src ../smithy-http/src" ;;
        smithy-endpoints) echo "../smithy-model/src ../smithy-schema/src ../smithy-http/src" ;;
        smithy-codec) echo "../smithy-model/src ../smithy-schema/src ../smithy-http/src" ;;
        smithy-eventstream) echo "../smithy-model/src ../smithy-schema/src ../smithy-http/src ../smithy-codec/src" ;;
        smithy-client) echo "../smithy-model/src ../smithy-schema/src ../smithy-http/src ../smithy-retry/src ../smithy-telemetry/src ../smithy-auth/src ../smithy-endpoints/src ../smithy-codec/src" ;;
        smithy-binding) echo "$(src_roots smithy-client) ../smithy-client/src" ;;
        smithy-dynamic) echo "$(src_roots smithy-client) ../smithy-client/src" ;;
        smithy-aws) echo "$(src_roots smithy-client) ../smithy-credentials/src ../smithy-binding/src ../smithy-client/src" ;;
        smithy-codegen) echo "../smithy-model/src ../smithy-schema/src ../smithy-http/src ../smithy-endpoints/src" ;;
        smithy-conformance) echo "../smithy-model/src ../smithy-schema/src ../smithy-http/src" ;;
        *) echo "" ;;
    esac
}

# Roots only a package's own test suites import.
test_roots() {
    case "$1" in
        smithy-client) echo "tests/helpers" ;;
        smithy-dynamic) echo "../smithy-client/tests/helpers" ;;
        smithy-transport) echo "tests/helpers" ;;
        smithy-aws) echo "../smithy-transport/src ../smithy-transport/tests/helpers" ;;
        smithy-codegen) echo "../smithy-auth/src ../smithy-codec/src ../smithy-binding/src ../smithy-retry/src ../smithy-telemetry/src ../smithy-client/src ../smithy-credentials/src ../smithy-aws/src" ;;
        smithy-conformance) echo "tests/helpers ../smithy-auth/src ../smithy-endpoints/src ../smithy-codec/src ../smithy-retry/src ../smithy-telemetry/src ../smithy-client/src ../smithy-binding/src ../smithy-credentials/src ../smithy-aws/src ../smithy-dynamic/src" ;;
        *) echo "" ;;
    esac
}

SLICE_ROOTS="build/generated/slice ../../packages/smithy-model/src ../../packages/smithy-schema/src ../../packages/smithy-http/src ../../packages/smithy-auth/src ../../packages/smithy-codec/src ../../packages/smithy-endpoints/src ../../packages/smithy-retry/src ../../packages/smithy-telemetry/src ../../packages/smithy-client/src ../../packages/smithy-binding/src ../../packages/smithy-credentials/src ../../packages/smithy-aws/src ../../packages/smithy-dynamic/src ../../packages/smithy-client/tests/helpers"

# Renders its arguments as a Lua string list body: "a", "b".
lua_list() {
    out=""
    for item in "$@"; do
        out="$out, \"$item\""
    done
    printf '%s' "${out#, }"
}

root_manifest() {
    cat <<'EOF'
return { include = { "scripts" }, tasks = { ["check-all"] = { description = "Check, build, and test every package", argv = { "sh", "scripts/check-all.sh" } }, ["test-wrapper"] = { description = "Test the compiler wrapper", argv = { "sh", "scripts/test-wrapper.sh" } } } }
EOF
}

package_manifest() {
    # shellcheck disable=SC2046 # root lists are space-separated paths without spaces
    printf 'return { include = { %s }, build = { outDir = "build" } }\n' \
        "$(lua_list src $(src_roots "$1") $(test_roots "$1"))"
}

slice_manifest() {
    # shellcheck disable=SC2086
    printf 'return { include = { %s }, build = { outDir = "build/out" } }\n' \
        "$(lua_list $SLICE_ROOTS)"
}

mode=write
case "${1:-}" in
    '') ;;
    --verify) mode=verify ;;
    --force) mode=force ;;
    *) echo "bootstrap.sh: unknown option $1 (use --verify or --force)" >&2; exit 2 ;;
esac
if [ $# -gt 1 ]; then
    echo "bootstrap.sh: expected at most one option" >&2
    exit 2
fi

if ! command -v stylua >/dev/null 2>&1; then
    echo "bootstrap.sh: stylua not found; install it (brew install stylua)" >&2
    exit 69
fi

RAW=$(mktemp)
EXPECTED=$(mktemp)
trap 'rm -f "$RAW" "$EXPECTED"' EXIT

# Lays out RAW as StyLua would and writes it to EXPECTED.
format() {
    stylua --config-path "$ROOT/.stylua.toml" --stdin-filepath nupp.lua - <"$RAW" >"$EXPECTED"
}

# Applies the mode to one manifest; its content is read from EXPECTED.
apply() {
    path=$1
    target="$ROOT/$path"
    if [ -f "$target" ] && cmp -s "$EXPECTED" "$target"; then
        return 0
    fi
    case "$mode" in
        verify)
            echo "bootstrap.sh: $path differs from its generated content" >&2
            exit 1 ;;
        write)
            if [ -e "$target" ]; then
                echo "bootstrap.sh: $path differs from its generated content; rerun with --force to restore it" >&2
                exit 3
            fi ;;
    esac
    mkdir -p "$(dirname -- "$target")"
    cp "$EXPECTED" "$target"
    echo "bootstrap.sh: wrote $path"
}

if [ "$mode" != verify ]; then
    mkdir -p "$ROOT/packages" "$ROOT/services/slice"
fi

root_manifest >"$RAW"
format
apply nupp.lua
for pkg in $PACKAGES; do
    package_manifest "$pkg" >"$RAW"
    format
    apply "packages/$pkg/nupp.lua"
done
slice_manifest >"$RAW"
format
apply services/slice/nupp.lua
