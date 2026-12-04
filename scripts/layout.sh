#!/bin/bash
# Shared build-time layout selection.
#
# Romak is the default. Caster is complete for ZMK (alpha layers MC-03, Symbols,
# MEHS and the alpha combos MC-05) but the QMK port is MC-06 (#49). So the ZMK
# scripts accept it with a note (layout_validate_zmk) while QMK keeps rejecting
# it (layout_validate): a QMK build would silently carry Romak key positions.

layout_validate() {
    local layout="${1:-}"
    case "$layout" in
    romak)
        return 0
        ;;
    caster)
        echo "Layout 'caster' is not implemented for QMK yet; only 'romak' is supported." >&2
        return 2
        ;;
    "")
        echo "Missing layout value; only 'romak' is supported." >&2
        return 2
        ;;
    *)
        echo "Unknown layout: '$layout'. Supported layouts: romak (default)." >&2
        return 2
        ;;
    esac
}

# ZMK builds: romak, or the caster layout, announced on stderr so a build log
# never reads as a layout that exists for QMK too.
layout_validate_zmk() {
    local layout="${1:-}"
    case "$layout" in
    caster)
        echo "NOTE: layout 'caster' is ZMK only; the QMK port is pending (#49)." >&2
        return 0
        ;;
    "")
        echo "Missing layout value; supported layouts: romak (default), caster." >&2
        return 2
        ;;
    romak) return 0 ;;
    *)
        echo "Unknown layout: '$layout'. Supported layouts: romak (default), caster." >&2
        return 2
        ;;
    esac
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
