#!/bin/bash
# Shared build-time layout selection.
#
# Romak is the default. Caster (Magic Caster) is built for ZMK and QMK alike:
# ZMK selects it with -DLAYOUT_CASTER through the devicetree preprocessor
# (layout_dts_flag), QMK with RR_LAYOUT=caster, which the userspace rules.mk
# turns into -DLAYOUT_CASTER (layout_qmk_flag).

layout_validate() {
    local layout="${1:-}"
    case "$layout" in
    romak | caster)
        return 0
        ;;
    "")
        echo "Missing layout value; supported layouts: romak (default), caster." >&2
        return 2
        ;;
    *)
        echo "Unknown layout: '$layout'. Supported layouts: romak (default), caster." >&2
        return 2
        ;;
    esac
}

# ZMK and QMK accept the same layouts; the ZMK scripts keep their own name.
layout_validate_zmk() {
    layout_validate "$@"
}

# The devicetree preprocessor flag that selects a layout's definitions
# (zmk/definitions/includes.h); nothing for the default layout.
layout_dts_flag() {
    case "${1:-}" in
    caster) printf 'DTS_EXTRA_CPPFLAGS=-DLAYOUT_CASTER' ;;
    esac
}

# Keep the default layout's build and artifact paths exactly as they were.
layout_suffix() {
    local layout="${1:-}"
    if [[ -z "$layout" || "$layout" == "romak" ]]; then
        return 0
    fi
    printf -- '-%s' "$layout"
}

# The make variable that selects a layout's definitions for `qmk compile -e`
# (qmk/users/rafaelromao/rules.mk); nothing for the default layout.
layout_qmk_flag() {
    case "${1:-}" in
    caster) printf 'RR_LAYOUT=caster' ;;
    esac
}
