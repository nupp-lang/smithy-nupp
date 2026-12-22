#!/bin/sh
# The nightly and checkpoint fuzz: every target that rewrite/check.json's
# author fuzz "list" prints, each run with its "run" command. FUZZ=long, the
# nightly, gives each target 300 seconds; FUZZ=checkpoint splits 60 seconds
# over all of them, at least 1 each. With no list yet it says so and passes.
#
#   FUZZ=long|checkpoint sh scripts/fuzz.sh
set -eu
ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
cd "$ROOT"
read_leg() {
    python3 -c 'import json,sys; v=json.load(open("rewrite/check.json"))["author"]["fuzz"].get(sys.argv[1]); print("" if v is None else v)' "$1"
}
LIST=$(read_leg list)
RUN=$(read_leg run)
if [ -z "$LIST" ] || [ -z "$RUN" ]; then
    echo "fuzz.sh: no fuzz targets yet: rewrite/check.json has no fuzz list or run"
    exit 0
fi
TARGETS=$(sh -c "$LIST" | awk '{print $1}')
COUNT=$(printf '%s\n' "$TARGETS" | grep -c . || true)
if [ "$COUNT" -eq 0 ]; then
    echo "fuzz.sh: the fuzz list printed no targets"
    exit 0
fi
case "${FUZZ:-long}" in
    long) SECONDS_EACH=300 ;;
    checkpoint) SECONDS_EACH=$((60 / COUNT)); [ "$SECONDS_EACH" -ge 1 ] || SECONDS_EACH=1 ;;
    *) echo "fuzz.sh: FUZZ is long or checkpoint" >&2; exit 2 ;;
esac
FAILED=0
for target in $TARGETS; do
    command=$(printf '%s' "$RUN" | sed "s|{case}|$target|g; s|{seconds}|$SECONDS_EACH|g; s|{path}||g")
    if sh -c "$command"; then
        echo "fuzz.sh: pass $target"
    else
        echo "fuzz.sh: FAIL $target" >&2
        FAILED=1
    fi
done
exit "$FAILED"
