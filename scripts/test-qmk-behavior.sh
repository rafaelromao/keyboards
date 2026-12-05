#!/bin/bash
# Host test of the QMK behavior code (taphold, adaptive, smart, vim) on both
# layouts, against a recording stub of the QMK API.
set -euo pipefail
ulimit -c 0

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TEST_DIR="$(mktemp -d "${TMPDIR:-/tmp}/qmk-behavior-test.XXXXXX")"
trap 'rm -rf "$TEST_DIR"' EXIT

U="$ROOT/qmk/users/rafaelromao"
for layout in romak caster; do
    flags=()
    [[ "$layout" == caster ]] && flags=(-DLAYOUT_CASTER)
    "${CC:-cc}" -std=c11 -Wall -Wextra -Werror -Wno-unused-function -Wno-unused-parameter \
        -DTAPPING_TERM=250 -DQUICK_TAP_TERM=175 -DFLOW_TAP_TERM=175 \
        -DRR_MEHS_ENABLE -DRR_VIM_ENABLE -DRR_MACROS_ENABLE "${flags[@]}" \
        -DQMK_KEYBOARD_H='"qmk_stub.h"' \
        -I"$ROOT/qmk/tests/behavior" -I"$U" \
        "$ROOT/qmk/tests/behavior/test.c" \
        "$U/rafaelromao.c" "$U/features/taphold.c" "$U/features/adaptive.c" \
        "$U/features/smart.c" "$U/features/vim.c" \
        -o "$TEST_DIR/test-$layout"
    echo "== $layout"
    "$TEST_DIR/test-$layout"
done
