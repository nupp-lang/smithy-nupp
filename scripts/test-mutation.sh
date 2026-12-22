#!/bin/sh
# Tests scripts/mutation.sh in a small tree with a stub compiler whose
# "test" fails when the source holds "~=": only code lines change, a killed
# and a surviving change are counted, and the bar sets the exit.
set -eu
ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT INT TERM
FAILED=0

fail() {
    echo "test-mutation.sh: FAIL $1: $2" >&2
    FAILED=1
}

t="$TMP/tree"
mkdir -p "$t/scripts" "$t/specs" "$t/packages/smithy-x/src" "$t/packages/smithy-x/tests" "$t/compiler/bin"
cp "$ROOT/scripts/mutation.sh" "$t/scripts/mutation.sh"
echo '{}' > "$t/nupp.pin.json"
printf '%s\n' '--[[' 'a == b inside a block' ']]' '-- a == b in a comment' 'local s = "a == b"' '' 'if a == b then' 'local c = x < y' > "$t/packages/smithy-x/src/x.nupp"
printf '%s\n' '#!/bin/sh' '[ "$1" = test ] || exit 2' 'if grep -q "~=" src/x.nupp; then exit 1; fi' 'exit 0' > "$t/compiler/bin/nupp"
chmod +x "$t/compiler/bin/nupp"

run() {
    if NUPP_HOME="$t/compiler" sh "$t/scripts/mutation.sh" --bar "$1" smithy-x > "$t/out.txt" 2>&1; then
        echo 0
    else
        echo 1
    fi
}

[ "$(run 50)" = 0 ] || fail theBarIsMet "$(cat "$t/out.txt")"
grep -q 'mutation.sh: 1 of 2 changes killed (50 percent, bar 50)' "$t/out.txt" || fail onlyCodeLinesChange "$(cat "$t/out.txt")"
grep -q 'survived: packages/smithy-x/src/x.nupp:8: local c = x <= y' "$t/out.txt" || fail theSurvivorIsNamed "$(cat "$t/out.txt")"
[ "$(run 60)" = 1 ] || fail aScoreUnderTheBarFails "$(cat "$t/out.txt")"
grep -q 'a == b inside a block' "$t/packages/smithy-x/src/x.nupp" || fail theCheckoutIsUntouched "changed"

if [ "$FAILED" -ne 0 ]; then
    exit 1
fi
echo "test-mutation.sh: ok"
