#!/bin/sh
# Runs one nupp subcommand for one package, from that package's directory,
# through the compiler wrapper.
#
#   sh scripts/pkg.sh <package-directory> <check|build|test|bench|run> [nupp arguments...]
set -eu

ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
exec sh "$ROOT/scripts/package-command.sh" "$ROOT/bin/nupp" "$@"
