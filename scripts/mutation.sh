#!/bin/sh
# Mutation testing: makes one small change at a time in a package's source,
# in a copy of the checkout, and runs the package's tests against it. A
# change the tests fail on is killed; one they pass is a survivor. Prints
# each survivor and the score, and exits 1 when the score is under the bar.
#
#   sh scripts/mutation.sh [--limit N] [--bar PERCENT] [PACKAGE...]
#
# PACKAGE is a folder name under packages/, such as smithy-retry; with none,
# every package with src/ and tests/. --limit caps the changes per package,
# 50 by default; --bar is 70, the nightly bar. Runs only nightly: it builds
# and tests the package once per change.
set -eu

ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
LIMIT=50
BAR=70
PACKAGES=""
while [ "$#" -gt 0 ]; do
    case "$1" in
        --limit) LIMIT=$2; shift 2 ;;
        --bar) BAR=$2; shift 2 ;;
        *) PACKAGES="$PACKAGES $1"; shift ;;
    esac
done
if [ -z "$PACKAGES" ]; then
    for dir in "$ROOT"/packages/*/; do
        name=$(basename -- "$dir")
        if [ -d "$dir/src" ] && [ -d "$dir/tests" ]; then
            PACKAGES="$PACKAGES $name"
        fi
    done
fi
NUPP=${NUPP_HOME:+$NUPP_HOME/bin/}nupp

WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT INT TERM
# The tests read the scripts, the specs and the pin beside the packages.
for item in packages scripts specs nupp.pin.json; do
    cp -R "$ROOT/$item" "$WORK/$item"
done

# The changes, each a sed expression that changes the first match on a line.
OPERATORS='s/ == / ~= /
s/ ~= / == /
s/ < / <= /
s/ > / >= /
s/ <= / < /
s/ >= / > /
s/ + 1\b/ - 1/
s/\btrue\b/false/
s/\bfalse\b/true/
s/ and / or /'

KILLED=0
TOTAL=0
for pkg in $PACKAGES; do
    count=0
    for file in $(find "$WORK/packages/$pkg/src" -name '*.nupp' | sort); do
        # Code lines only: skips --[[ ]] blocks, lines with a comment, and
        # lines with a string literal, where a change tests nothing.
        awk '
            inblock { if (index($0, "]]")) inblock = 0; next }
            /--\[(=*)\[/ { if (!index($0, "]]")) inblock = 1; next }
            /--/ || /"/ || /'"'"'/ || /\[\[/ { next }
            /^[[:space:]]*$/ { next }
            { print NR }
        ' "$file" > "$WORK/lines.txt"
        printf '%s\n' "$OPERATORS" > "$WORK/ops.txt"
        while IFS= read -r n; do
            [ "$count" -lt "$LIMIT" ] || break
            line=$(sed -n "${n}p" "$file")
            while IFS= read -r op; do
                [ "$count" -lt "$LIMIT" ] || break
                changed=$(printf '%s\n' "$line" | sed "$op")
                [ "$changed" != "$line" ] || continue
                cp "$file" "$WORK/original.nupp"
                sed -i "${n}s/.*/$(printf '%s' "$changed" | sed 's/[&/\\]/\\&/g')/" "$file"
                count=$((count + 1))
                TOTAL=$((TOTAL + 1))
                if (cd "$WORK/packages/$pkg" && "$NUPP" test < /dev/null > "$WORK/log.txt" 2>&1); then
                    echo "survived: ${file#"$WORK"/}:$n: $changed"
                else
                    KILLED=$((KILLED + 1))
                fi
                cp "$WORK/original.nupp" "$file"
            done < "$WORK/ops.txt"
        done < "$WORK/lines.txt"
    done
done

if [ "$TOTAL" -eq 0 ]; then
    echo "mutation.sh: no change applies"
    exit 0
fi
SCORE=$((KILLED * 100 / TOTAL))
echo "mutation.sh: $KILLED of $TOTAL changes killed ($SCORE percent, bar $BAR)"
[ "$SCORE" -ge "$BAR" ]
