# Sourced by bin/nupp and check-all.sh with ROOT set to the Smithy checkout.
PIN_FILE="$ROOT/nupp.pin.json"

if [ -z "${NUPP_HOME:-}" ]; then
    echo "bin/nupp: NUPP_HOME is not set; set it to a Nupp checkout" >&2
    exit 64
fi
if [ ! -x "$NUPP_HOME/bin/nupp" ]; then
    echo "bin/nupp: NUPP_HOME ($NUPP_HOME) does not hold an executable bin/nupp" >&2
    exit 64
fi
COMPILER=$(CDPATH= cd -- "$NUPP_HOME" && pwd)/bin/nupp

verify_compiler_pin() {
    if [ ! -f "$PIN_FILE" ]; then
        echo "bin/nupp: nupp.pin.json is missing at $PIN_FILE" >&2
        exit 64
    fi
    expected=$(sed -n 's/.*"compilerCommit"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$PIN_FILE" | head -n 1)
    case "$expected" in
        *[!0-9a-f]*|'') valid=no ;;
        *) if [ ${#expected} -eq 40 ]; then valid=yes; else valid=no; fi ;;
    esac
    if [ "$valid" != yes ]; then
        echo "bin/nupp: nupp.pin.json compilerCommit is not 40 lowercase hexadecimal characters" >&2
        exit 64
    fi

    if ! actual=$(git -C "$NUPP_HOME" rev-parse HEAD 2>/dev/null); then
        echo "bin/nupp: NUPP_HOME ($NUPP_HOME) is not a git checkout" >&2
        exit 64
    fi
    if [ "$actual" != "$expected" ]; then
        echo "bin/nupp: compiler commit mismatch: expected $expected, actual $actual" >&2
        exit 65
    fi

    NUPP_COMPILER_COMMIT=$actual
    NUPP_PIN_FILE=$PIN_FILE
    export NUPP_COMPILER_COMMIT NUPP_PIN_FILE
}

run_compat() (
    cd "$ROOT/packages/smithy-compat" || exit 1
    exec "$COMPILER" run src/smithy/compat/main.nupp "$@"
)
