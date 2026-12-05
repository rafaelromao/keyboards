#!/bin/bash
# Host test of the QMK layout tables, once per layout (romak, then caster).
set -euo pipefail
ulimit -c 0

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TEST_DIR="$(mktemp -d "${TMPDIR:-/tmp}/qmk-layout-test.XXXXXX")"
trap 'rm -rf "$TEST_DIR"' EXIT

for layout in romak caster; do
    flags=()
    [[ "$layout" == caster ]] && flags=(-DLAYOUT_CASTER)
    "${CC:-cc}" -std=c11 -Wall -Wextra -Werror \
        -DRR_MEHS_ENABLE -DRR_VIM_ENABLE -DRR_MACROS_ENABLE "${flags[@]}" \
        -DQMK_KEYBOARD_H='"qmk_stub.h"' \
        -I"$ROOT/qmk/tests/layout" -I"$ROOT/qmk/users/rafaelromao" \
        "$ROOT/qmk/tests/layout/test.c" -o "$TEST_DIR/test-$layout"
    echo "== $layout"
    "$TEST_DIR/test-$layout"
done
