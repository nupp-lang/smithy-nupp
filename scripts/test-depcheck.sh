#!/bin/sh
# Tests the dependency check on small trees: one case per side pair, an
# unlisted import, a test-only rules line, test fixtures and an interim
# rules line.
set -eu
ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT INT TERM
FAILED=0

fail() {
    echo "test-depcheck.sh: FAIL $1: $2" >&2
    FAILED=1
}

# Applies a sed expression to a file in place, on GNU and BSD sed alike.
edit() {
    sed "$1" "$2" > "$2.new"
    mv "$2.new" "$2"
}

# Writes a tree: a levels table with a shared, a client, a server and a mock
# package, each importing only what the case gives it.
tree() {
    dir=$1
    mkdir -p "$dir/specs" "$dir/scripts/depcheck/rules"
    cat > "$dir/specs/arch.md" <<'EOF'
## Levels
| Package | Level | Row | Side | Imports |
| --- | --- | --- | --- | --- |
| `smithy.base` | 0 | `r` | shared | none |
| `smithy.other` | 0 | `r` | shared | none |
| `smithy.front` | 1 | `r` | client | `smithy.base` |
| `smithy.back` | 1 | `r` | server | `smithy.base` |
| `smithy.fake` | 2 | `r` | mock | `smithy.base`, `smithy.front`, `smithy.back` |
## Next
EOF
    for pkg in base other front back fake; do
        mkdir -p "$dir/packages/smithy-$pkg/src/smithy/$pkg" "$dir/packages/smithy-$pkg/tests"
        echo "module smithy.$pkg" > "$dir/packages/smithy-$pkg/src/smithy/$pkg/init.nupp"
    done
}

# Adds a require of module to file under the tree.
needs() {
    echo "const x = require(\"$3\")" >> "$1/packages/$2"
}

run() {
    sh "$ROOT/scripts/depcheck/run.sh" --root "$1" --spec "$1/specs/arch.md" > "$1/out.txt" 2>&1
}

expect_pass() {
    run "$2" || fail "$1" "refused: $(cat "$2/out.txt")"
}

expect_fail() {
    if run "$2"; then
        fail "$1" "passed"
    elif ! grep -q "$3" "$2/out.txt"; then
        fail "$1" "said: $(cat "$2/out.txt")"
    fi
}

# An unlisted import fails, and so does each forbidden side pair.
sidePairs() {
t="$TMP/allowed"; tree "$t"
needs "$t" smithy-front/src/smithy/front/init.nupp smithy.base.thing
needs "$t" smithy-fake/src/smithy/fake/init.nupp smithy.front
needs "$t" smithy-fake/src/smithy/fake/init.nupp smithy.back
expect_pass allowedImportsAndTheMockSeesBothSides "$t"

t="$TMP/unlisted"; tree "$t"
needs "$t" smithy-base/src/smithy/base/init.nupp smithy.other
expect_fail anUnlistedImportFails "$t" "smithy.base imports smithy.other"

t="$TMP/sharedclient"; tree "$t"
printf 'smithy.front\n' > "$t/scripts/depcheck/rules/smithy-other.txt"
needs "$t" smithy-base/src/smithy/base/init.nupp smithy.front
expect_fail aSharedPackageMayNotImportAClientOne "$t" "smithy.base imports smithy.front"

t="$TMP/clientserver"; tree "$t"
edit 's/| client | `smithy.base` |/| client | `smithy.base`, `smithy.back` |/' "$t/specs/arch.md"
needs "$t" smithy-front/src/smithy/front/init.nupp smithy.back
expect_fail aClientPackageMayNotImportAServerOne "$t" "side rule forbids"

t="$TMP/serverclient"; tree "$t"
edit 's/| server | `smithy.base` |/| server | `smithy.base`, `smithy.front` |/' "$t/specs/arch.md"
needs "$t" smithy-back/src/smithy/back/init.nupp smithy.front
expect_fail aServerPackageMayNotImportAClientOne "$t" "side rule forbids"

t="$TMP/sharedserver"; tree "$t"
edit 's/| shared | none |/| shared | `smithy.back` |/' "$t/specs/arch.md"
needs "$t" smithy-base/src/smithy/base/init.nupp smithy.back
expect_fail aSharedPackageMayNotImportAServerOne "$t" "side rule forbids"

t="$TMP/clientmock"; tree "$t"
edit 's/| client | `smithy.base` |/| client | `smithy.base`, `smithy.fake` |/' "$t/specs/arch.md"
needs "$t" smithy-front/src/smithy/front/init.nupp smithy.fake
expect_fail onlyAMockPackageImportsAMockOne "$t" "side rule forbids"

}

# The rules files' tests: and interim lines, test fixtures and a package
# with no row.
rulesLines() {
t="$TMP/testsline"; tree "$t"
printf '# test only\ntests: smithy.other\n' > "$t/scripts/depcheck/rules/smithy-base.txt"
needs "$t" smithy-base/tests/basetest.nupp smithy.other
expect_pass aTestsLineAllowsATestImport "$t"
needs "$t" smithy-base/tests/basetest.nupp smithy.front
expect_fail aTestImportNoLineNamesFails "$t" "smithy.base imports smithy.front"
edit 's/^tests: smithy.other$/tests: smithy.other, smithy.front/' "$t/scripts/depcheck/rules/smithy-base.txt"
expect_pass aTestsLineNamesSeveralAndTestsMayCrossSides "$t"
needs "$t" smithy-base/src/smithy/base/init.nupp smithy.other
expect_fail aTestsLineDoesNotCoverSource "$t" "smithy.base imports smithy.other"

t="$TMP/fixtures"; tree "$t"
mkdir -p "$t/packages/smithy-base/tests/fixtures/tree"
echo 'const y = require("smithy.back")' > "$t/packages/smithy-base/tests/fixtures/tree/a.nupp"
expect_pass testFixturesAreData "$t"

t="$TMP/interim"; tree "$t"
printf 'smithy.front\n' > "$t/scripts/depcheck/rules/smithy-base.txt"
needs "$t" smithy-base/src/smithy/base/init.nupp smithy.front
expect_pass anInterimRulesLineIsAllowedUntilTheCodeMoves "$t"

t="$TMP/norow"; tree "$t"
mkdir -p "$t/packages/smithy-stray/src/smithy/stray"
echo "module smithy.stray" > "$t/packages/smithy-stray/src/smithy/stray/init.nupp"
expect_fail aPackageWithNoRowFails "$t" "has no"
}

# The minimum install, what services/slice reaches, holds no generator and
# imports no third-party module; a package outside it may.
minimumInstall() {
t="$TMP/minimum"; tree "$t"
printf '%s\n' '| `services/slice` (internal) | 3 | `r` | client | `smithy.front` |' '| `smithy.codegen` (internal) | 1 | `r` | shared | `smithy.base` |' > "$t/rows.txt"
edit '/^| `smithy.fake`/r '"$t/rows.txt" "$t/specs/arch.md"
mkdir -p "$t/packages/smithy-codegen/src/smithy/codegen"
echo 'const z = require("lpeg")' > "$t/packages/smithy-codegen/src/smithy/codegen/init.nupp"
needs "$t" smithy-front/src/smithy/front/init.nupp nupp.io.http
expect_pass aGeneratorOutsideTheMinimumInstallMayImportAnything "$t"
needs "$t" smithy-base/src/smithy/base/init.nupp lpeg
expect_fail aThirdPartyModuleInTheMinimumInstallFails "$t" "smithy.base is in the minimum install and imports the third-party module lpeg"
edit '$d' "$t/packages/smithy-base/src/smithy/base/init.nupp"
edit 's/| client | `smithy.front` |/| client | `smithy.front`, `smithy.codegen` |/' "$t/specs/arch.md"
expect_fail aGeneratorInTheMinimumInstallFails "$t" "holds the generator smithy.codegen, which services/slice imports"
}

# With no group, every group runs.
WHICH=${1:-sidePairs rulesLines minimumInstall}
for group in $WHICH; do
    case "$group" in
        sidePairs | rulesLines | minimumInstall) "$group" ;;
        *) echo "test-depcheck.sh: no group $group" >&2; exit 2 ;;
    esac
done

if [ "$FAILED" -ne 0 ]; then
    exit 1
fi
echo "test-depcheck.sh: ok"
