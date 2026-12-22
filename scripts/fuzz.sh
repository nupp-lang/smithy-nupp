#!/bin/sh
# The nightly and checkpoint fuzz; scripts/fuzz.py says how it runs.
#
#   FUZZ=long|checkpoint sh scripts/fuzz.sh CHECK_JSON [--root DIR]
set -eu
exec python3 "$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)/fuzz.py" "$@"
