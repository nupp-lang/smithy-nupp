#!/bin/sh
# The dependency check: every import between packages against the
# architecture's ## Levels table, the rules files and the side rule.
# Usage: sh scripts/depcheck/run.sh [--root DIR] [--spec FILE]
set -eu
HERE=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(CDPATH='' cd -- "$HERE/../.." && pwd)
if [ "$#" -eq 0 ]; then
    set -- --root "$ROOT"
fi
exec python3 "$HERE/depcheck.py" "$@"
