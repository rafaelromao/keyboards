#!/bin/bash
# Shared build-time layout selection.
#
# Romak is the default and the only layout implemented so far. Caster is a
# known future layout, but it must be rejected until its keymaps land: building
# it today would silently produce a firmware with Romak key positions.

layout_validate() {
    local layout="${1:-}"
    case "$layout" in
    romak)
        return 0
        ;;
    caster)
        echo "Layout 'caster' is not implemented yet; only 'romak' is supported." >&2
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

# Keep the default layout's build and artifact paths exactly as they were.
layout_suffix() {
    local layout="${1:-}"
    if [[ -z "$layout" || "$layout" == "romak" ]]; then
        return 0
    fi
    printf -- '-%s' "$layout"
}
