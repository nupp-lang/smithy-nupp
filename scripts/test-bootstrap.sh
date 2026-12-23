#!/bin/sh
# Shell test for scripts/bootstrap.sh. Runs it in a temporary copy of the
# repository skeleton and checks the manifests it writes.
#
#   sh scripts/test-bootstrap.sh
set -eu

ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT INT TERM

fail() {
    echo "test-bootstrap.sh: FAIL $1: $2" >&2
    exit 1
}

WORK="$TMP/repo"
mkdir -p "$WORK"
cp -R "$ROOT/scripts" "$WORK/scripts"
cp "$ROOT/.stylua.toml" "$WORK/.stylua.toml"

# Asserts that a manifest's content is the expected line in StyLua's layout.
expect_manifest() {
    path="$WORK/$1"
    [ -f "$path" ] || fail "$name" "$1 was not written"
    want=$(printf '%s\n' "$2" | stylua --config-path "$ROOT/.stylua.toml" --stdin-filepath nupp.lua -)
    [ "$(cat "$path")" = "$want" ] || fail "$name" "$1 is '$(cat "$path")', want '$want'"
}

pkg() {
    printf 'return { include = { %s }, build = { outDir = "build" } }' "$1"
}

writesEveryManifest() {
    name=writesEveryManifest
    sh "$WORK/scripts/bootstrap.sh" >/dev/null || fail $name "bootstrap.sh exited $?"
    count=$(find "$WORK" -name nupp.lua | wc -l | tr -d ' ')
    [ "$count" -eq 21 ] || fail $name "wrote $count manifests, want 21"

    expect_manifest nupp.lua 'return { include = { "scripts" }, tasks = { ["check-all"] = { description = "Check, build, and test every package", argv = { "sh", "scripts/check-all.sh" } }, ["test-wrapper"] = { description = "Test the compiler wrapper", argv = { "sh", "scripts/test-wrapper.sh" } } } }'

    M='"../smithy-model/src"'
    S='"../smithy-schema/src"'
    H='"../smithy-http/src"'
    E='"../smithy-endpoints/src"'
    C='"../smithy-codec/src"'
    AU='"../smithy-auth/src"'
    R='"../smithy-retry/src"'
    TE='"../smithy-telemetry/src"'
    CLIENT="$M, $S, $H, $R, $TE, $AU, $E, $C"
    expect_manifest packages/smithy-model/nupp.lua "$(pkg '"src"')"
    expect_manifest packages/smithy-compat/nupp.lua "$(pkg '"src"')"
    expect_manifest packages/smithy-http/nupp.lua "$(pkg '"src"')"
    expect_manifest packages/smithy-conformance/nupp.lua "$(pkg "\"src\", $M, $S, $H, \"tests/helpers\", $AU, $E, $C, $R, $TE, \"../smithy-client/src\", \"../smithy-binding/src\", \"../smithy-credentials/src\", \"../smithy-aws/src\", \"../smithy-dynamic/src\"")"
    expect_manifest packages/smithy-schema/nupp.lua "$(pkg "\"src\", $M, $H")"
    expect_manifest packages/smithy-retry/nupp.lua "$(pkg '"src"')"
    expect_manifest packages/smithy-telemetry/nupp.lua "$(pkg '"src"')"
    expect_manifest packages/smithy-auth/nupp.lua "$(pkg "\"src\", $M, $S, $H")"
    expect_manifest packages/smithy-credentials/nupp.lua "$(pkg "\"src\", $M, $S, $H, \"../smithy-retry/src\", $AU")"
    expect_manifest packages/smithy-serverprotocol/nupp.lua "$(pkg "\"src\", $M, $S, $H")"
    expect_manifest packages/smithy-transport/nupp.lua "$(pkg "\"src\", $H, \"tests/helpers\"")"
    expect_manifest packages/smithy-endpoints/nupp.lua "$(pkg "\"src\", $M, $S, $H")"
    expect_manifest packages/smithy-codec/nupp.lua "$(pkg "\"src\", $M, $S, $H")"
    expect_manifest packages/smithy-eventstream/nupp.lua "$(pkg "\"src\", $M, $S, $H, $C")"
    expect_manifest packages/smithy-client/nupp.lua "$(pkg "\"src\", $CLIENT, \"tests/helpers\"")"
    expect_manifest packages/smithy-binding/nupp.lua "$(pkg "\"src\", $CLIENT, \"../smithy-client/src\"")"
    expect_manifest packages/smithy-dynamic/nupp.lua "$(pkg "\"src\", $CLIENT, \"../smithy-client/src\", \"../smithy-client/tests/helpers\"")"
    expect_manifest packages/smithy-aws/nupp.lua "$(pkg "\"src\", $CLIENT, \"../smithy-credentials/src\", \"../smithy-binding/src\", \"../smithy-client/src\", \"../smithy-transport/src\", \"../smithy-transport/tests/helpers\"")"
    expect_manifest packages/smithy-codegen/nupp.lua "$(pkg "\"src\", $M, $S, $H, $E, $AU, \"../smithy-codec/src\", \"../smithy-binding/src\", $R, $TE, \"../smithy-client/src\", \"../smithy-credentials/src\", \"../smithy-aws/src\"")"

    P='../../packages'
    expect_manifest services/slice/nupp.lua "return { include = { \"build/generated/slice\", \"$P/smithy-model/src\", \"$P/smithy-schema/src\", \"$P/smithy-http/src\", \"$P/smithy-auth/src\", \"$P/smithy-codec/src\", \"$P/smithy-endpoints/src\", \"$P/smithy-retry/src\", \"$P/smithy-telemetry/src\", \"$P/smithy-client/src\", \"$P/smithy-binding/src\", \"$P/smithy-credentials/src\", \"$P/smithy-aws/src\", \"$P/smithy-dynamic/src\", \"$P/smithy-client/tests/helpers\" }, build = { outDir = \"build/out\" } }"

    # A rerun over an unchanged tree succeeds and --verify accepts it.
    sh "$WORK/scripts/bootstrap.sh" >/dev/null || fail $name "rerun exited $?"
    sh "$WORK/scripts/bootstrap.sh" --verify || fail $name "--verify rejected a fresh tree"

    # The ignore rules keep the generated slice tree tracked.
    IGN="$TMP/ignore"
    mkdir -p "$IGN"
    git -C "$IGN" init -q
    cp "$ROOT/.gitignore" "$IGN/.gitignore"
    status=0
    git -C "$IGN" check-ignore -q services/slice/build/generated/slice/a.nupp || status=$?
    [ "$status" -eq 1 ] || fail $name "services/slice/build/generated is ignored (check-ignore $status)"
    for p in packages/smithy-model/build/x services/slice/build/out/x .rocks/x build/x; do
        git -C "$IGN" check-ignore -q "$p" || fail $name "$p is not ignored"
    done
}

verifyDetectsDriftAndForceRestores() {
    name=verifyDetectsDriftAndForceRestores
    target="$WORK/packages/smithy-codec/nupp.lua"
    saved=$(cat "$target")
    echo "-- hand edit" >>"$target"

    status=0
    out=$(sh "$WORK/scripts/bootstrap.sh" --verify 2>&1) || status=$?
    [ "$status" -eq 1 ] || fail $name "--verify exited $status on drift, want 1"
    echo "$out" | grep -q packages/smithy-codec/nupp.lua || fail $name "--verify did not name the drifted manifest: $out"

    status=0
    out=$(sh "$WORK/scripts/bootstrap.sh" 2>&1) || status=$?
    [ "$status" -eq 3 ] || fail $name "plain rerun exited $status on drift, want 3"
    echo "$out" | grep -q packages/smithy-codec/nupp.lua || fail $name "plain rerun did not name the drifted manifest"

    sh "$WORK/scripts/bootstrap.sh" --force >/dev/null || fail $name "--force exited $?"
    [ "$(cat "$target")" = "$saved" ] || fail $name "--force did not restore the manifest"
    sh "$WORK/scripts/bootstrap.sh" --verify || fail $name "--verify rejected the restored tree"

    rm "$WORK/services/slice/nupp.lua"
    status=0
    sh "$WORK/scripts/bootstrap.sh" --verify 2>/dev/null || status=$?
    [ "$status" -eq 1 ] || fail $name "--verify exited $status on a missing manifest, want 1"
    [ ! -e "$WORK/services/slice/nupp.lua" ] || fail $name "--verify wrote a manifest"

    status=0
    sh "$WORK/scripts/bootstrap.sh" --bogus 2>/dev/null || status=$?
    [ "$status" -eq 2 ] || fail $name "unknown option exited $status, want 2"
}

for t in writesEveryManifest verifyDetectsDriftAndForceRestores; do
    "$t"
    echo "test-bootstrap.sh: ok $t"
done
