#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=scripts/layout.sh
source "$ROOT/scripts/layout.sh"

LAYOUT="romak"
ARGS=()
while [[ $# -gt 0 ]]; do
    case "$1" in
    --layout)
        if [[ $# -lt 2 || "$2" == -* ]]; then
            echo "Missing layout value; supported layouts: romak (default), caster." >&2
            exit 2
        fi
        LAYOUT="$2"
        shift 2
        ;;
    --layout=*)
        LAYOUT="${1#*=}"
        shift
        ;;
    -l)
        if [[ $# -lt 2 || "$2" == -* ]]; then
            echo "Missing layout value; supported layouts: romak (default), caster." >&2
            exit 2
        fi
        LAYOUT="$2"
        shift 2
        ;;
    -l*)
        LAYOUT="${1#-l}"
        shift
        ;;
    -h | --help)
        echo "Usage: $(basename "$0") [--layout|-l <layout>]"
        echo
        echo "Runs the test suite. The fast suite covers every layout; the native ZMK"
        echo "test accepts a layout (default: romak; caster is the ZMK port of Magic Caster)."
        exit 1
        ;;
    *)
        echo "Unknown option: $1" >&2
        exit 2
        ;;
    esac
done

if ! layout_validate_zmk "$LAYOUT"; then
    exit 2
fi

APP="${ZMK_APP:-$ROOT/modules/zmkfirmware/zmk/app}"
MODULES="${ZMK_MODULES_DIR:-$ROOT/modules}"
OUTPUT="${ZMK_TEST_BUILD_DIR:-$ROOT/build/zmk-tests$(layout_suffix "$LAYOUT")}"

python3 -m unittest discover -s "$ROOT/zmk/tests" -v
python3 "$MODULES/rafaelromao/zmk-sentence-case/tests/run.py" \
    --zmk-app "$APP" --build-dir "$OUTPUT/sentence"
python3 "$ROOT/zmk/tests/native_keymap.py" \
    --zmk-app "$APP" --modules-dir "$MODULES" --build-dir "$OUTPUT/keymap" \
    --layout "$LAYOUT"
