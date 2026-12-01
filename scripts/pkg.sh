#!/bin/sh
# Runs one nupp subcommand for one package, from that package's directory,
# through the compiler wrapper.
#
#   sh scripts/pkg.sh <package-directory> <check|build|test|bench|run> [nupp arguments...]
set -eu

ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
SUBCOMMANDS="check build test bench run"

usage() {
    echo "usage: sh scripts/pkg.sh <package-directory> <$(echo "$SUBCOMMANDS" | tr ' ' '|')> [nupp arguments...]" >&2
}

if [ $# -lt 2 ]; then
    usage
    exit 2
fi
pkg=$1
sub=$2
shift 2

case "$pkg" in
    */*|.|..|'') known=no ;;
    *) if [ -d "$ROOT/packages/$pkg" ]; then known=yes; else known=no; fi ;;
esac
if [ "$known" != yes ]; then
    echo "pkg.sh: unknown package '$pkg'; allowed: $(cd "$ROOT/packages" 2>/dev/null && ls -d -- */ 2>/dev/null | tr -d / | tr '\n' ' ')" >&2
    exit 2
fi
case " $SUBCOMMANDS " in
    *" $sub "*) ;;
    *) echo "pkg.sh: unknown subcommand '$sub'; allowed: $SUBCOMMANDS" >&2; exit 2 ;;
esac

cd "$ROOT/packages/$pkg"
exec ../../bin/nupp "$sub" "$@"
