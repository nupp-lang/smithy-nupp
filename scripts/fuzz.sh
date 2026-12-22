#!/bin/sh
# The nightly and checkpoint fuzz; scripts/fuzz.py says how it runs.
#
#   sh scripts/fuzz.sh CHECK_JSON [--mode long|checkpoint] [--root DIR]
set -eu
exec python3 "$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)/fuzz.py" "$@"
