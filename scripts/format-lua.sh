#!/bin/sh
# Formats every tracked Lua file with StyLua, using .stylua.toml.
#
#   sh scripts/format-lua.sh           # rewrite files in place
#   sh scripts/format-lua.sh --check   # exit nonzero if anything would change
#
# Exits 69 when stylua is not on PATH.
set -eu

ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
cd "$ROOT"

if ! command -v stylua >/dev/null 2>&1; then
    echo "format-lua: stylua not found; install it (brew install stylua)" >&2
    exit 69
fi

git ls-files -z '*.lua' | xargs -0 stylua "$@" --
