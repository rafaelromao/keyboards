#!/bin/bash

set -euo pipefail

# Override with an absolute path to test the module's working tree before publishing.
DISPLAY_MODULE="${ZMK_DONGLE_DISPLAY_MODULE:-rafaelromao/zmk-dongle-display}"
if [[ -z "${ZMK_DONGLE_DISPLAY_MODULE:-}" && -f "$HOME/projects/zmk-dongle-display/zephyr/module.yml" ]]; then
    DISPLAY_MODULE="$HOME/projects/zmk-dongle-display"
fi

# --- Build Functions ---

build_reset() {
    echo "--- Building Reset ---"
    ./scripts/zmk.sh "-s" "settings_reset" "$@"
}

build_rommana() {
    echo "--- Building Rommana ---"
    ./scripts/zmk.sh "mabroum/rommana" "cl" "$@"
    if [[ "$complete" == "true" ]]; then
        ./scripts/zmk.sh "mabroum/rommana" "pr" "$@"
        ./scripts/zmk.sh "mabroum/rommana" "pl" "$@"
        ./scripts/zmk.sh "mabroum/rommana" "cd" "-e" "dongle_display" "-m" "$DISPLAY_MODULE" "$@"
    fi
}

build_wired_rommana() {
    echo "--- Building Wired Rommana ---"
    ./scripts/zmk.sh "mabroum/wired_rommana" "l" "-b" "xiao_rp2040//zmk" "$@"
    if [[ "$complete" == "true" ]]; then
        ./scripts/zmk.sh "mabroum/wired_rommana" "r" "-b" "xiao_rp2040//zmk" "$@"
    fi
}

build_diamond() {
    echo "--- Building Diamond ---"
    ./scripts/zmk.sh "rafaelromao/diamond" "cd" "-e" "dongle_display" "-m" "$DISPLAY_MODULE" "$@"
    if [[ "$complete" == "true" ]]; then
        ./scripts/zmk.sh "rafaelromao/diamond" "pr" "$@"
        ./scripts/zmk.sh "rafaelromao/diamond" "pl" "$@"
        ./scripts/zmk.sh "rafaelromao/diamond" "cl" "$@"
    fi
}

build_wired_diamond() {
    echo "--- Building Wired Diamond ---"
    ./scripts/zmk.sh "rafaelromao/wired_diamond" "l" "-b" "xiao_rp2040//zmk" "$@"
    if [[ "$complete" == "true" ]]; then
        ./scripts/zmk.sh "rafaelromao/wired_diamond" "r" "-b" "xiao_rp2040//zmk" "$@"
    fi
}

build_choc_diamond() {
    echo "--- Building Choc Diamond ---"
    ./scripts/zmk.sh "rafaelromao/choc_diamond" "cr" "$@"
    if [[ "$complete" == "true" ]]; then
        ./scripts/zmk.sh "rafaelromao/choc_diamond" "pr" "$@"
        ./scripts/zmk.sh "rafaelromao/choc_diamond" "pl" "$@"
        ./scripts/zmk.sh "rafaelromao/choc_diamond" "cd" "-e" "dongle_display" "-m" "$DISPLAY_MODULE" "$@"
    fi
}

build_prisma() {
    echo "--- Building Prisma ---"
    ./scripts/zmk.sh "rafaelromao/prisma" "cl" "-b" "xiao_ble//zmk" "$@"
    if [[ "$complete" == "true" ]]; then
        ./scripts/zmk.sh "rafaelromao/prisma" "pr" "-b" "xiao_ble//zmk" "$@"
        ./scripts/zmk.sh "rafaelromao/prisma" "pl" "-b" "xiao_ble//zmk" "$@"
        ./scripts/zmk.sh "rafaelromao/prisma" "cd" "-b" "xiao_ble//zmk" "$@"
        build_prisma_dongle_oled "$@"
        build_prisma_trackball "$@"
        build_prisma_trackpad "$@"
        build_prisma_trackball_standalone "$@"
        build_prisma_trackpad_standalone "$@"
    fi
}
# Build the same peripheral firmware for either central topology. The trackball
# driver revision matches the Prisma hardware repository's west manifest.
build_prisma_trackball() {
    ./scripts/zmk.sh "rafaelromao/prisma" "prisma_peripheral_trackball" "-b" "nice_nano//zmk" "-m" "badjeff/zmk-pmw3610-driver:44b4a76b74d293a93cec4ccb7e04cb8d29c10f93" "$@"
}

build_prisma_trackpad() {
    ./scripts/zmk.sh "rafaelromao/prisma" "prisma_peripheral_trackpad" "-b" "nice_nano//zmk" "$@"
}

# Standalone pointing devices connect directly to the host (not the split).
build_prisma_trackball_standalone() {
    ./scripts/zmk.sh "rafaelromao/prisma" "prisma_standalone_trackball" "-b" "nice_nano//zmk" "-m" "badjeff/zmk-pmw3610-driver:44b4a76b74d293a93cec4ccb7e04cb8d29c10f93" "$@"
}

build_prisma_trackpad_standalone() {
    ./scripts/zmk.sh "rafaelromao/prisma" "prisma_standalone_trackpad" "-b" "nice_nano//zmk" "$@"
}

# Optional OLED carrier variant.
build_prisma_dongle_oled() {
    ./scripts/zmk.sh "rafaelromao/prisma" "prisma_central_dongle_oled" "-b" "xiao_ble//zmk" "$@"
}

build_prisma_dongle() {
    ./scripts/zmk.sh "rafaelromao/prisma" "cd" "-b" "xiao_ble//zmk" "$@"
    ./scripts/zmk.sh "rafaelromao/prisma" "pl" "-b" "xiao_ble//zmk" "$@"
    ./scripts/zmk.sh "rafaelromao/prisma" "pr" "-b" "xiao_ble//zmk" "$@"
}


build_zen() {
    echo "--- Building Corneish Zen ---"
    ./scripts/zmk.sh "lowprokb.ca/corneish-zen" "-b" "corneish_zen_left//zmk" "$@"
    if [[ "$complete" == "true" ]]; then
        ./scripts/zmk.sh "lowprokb.ca/corneish-zen" "-b" "corneish_zen_right//zmk" "$@"
        ./scripts/zmk.sh "lowprokb.ca/corneish-zen-with-dongle" "corneish_zen_dongle" "$@"
        ./scripts/zmk.sh "lowprokb.ca/corneish-zen-with-dongle" "-b" "corneish_zen_left//zmk" "$@"
        ./scripts/zmk.sh "lowprokb.ca/corneish-zen-with-dongle" "-b" "corneish_zen_right//zmk" "$@"
    fi
}

# Resolve the effective role before selecting extra shields. Without this,
# a forwarded -s pr overrides the positional cl but keeps cl's OLED shield.
dilemma_role_override() {
    local OPTIND=1 OPTARG opt role=""
    # Match zmk.sh's options; only -s affects Dilemma role routing.
    while getopts ":k:s:b:z:r:n:e:d:m:pv" opt; do
        case "$opt" in
            s) role="$OPTARG" ;;
            :|\?) echo "Invalid ZMK build option: -$OPTARG" >&2; return 2 ;;
        esac
    done
    printf '%s' "$role"
}

build_dilemma_role() {
    local role="$1"
    shift
    case "$role" in
        cl|dilemma_central_left|pl|dilemma_peripheral_left)
            ./scripts/zmk.sh "bastardkb/dilemma" "$role" "-e" "dongle_display" "-m" "$DISPLAY_MODULE" "$@"
            ;;
        cd|dilemma_central_dongle)
            ./scripts/zmk.sh "bastardkb/dilemma" "$role" "-e" "dongle_display_relay" "-m" "$DISPLAY_MODULE" "$@"
            ;;
        pr|dilemma_peripheral_right)
            ./scripts/zmk.sh "bastardkb/dilemma" "$role" "$@"
            ;;
        *)
            echo "Unknown Dilemma role: $role (expected cl, pl, pr or cd)" >&2
            return 2
            ;;
    esac
}

build_dilemma() {
    echo "--- Building Dilemma ---"
    local role
    role="$(dilemma_role_override "$@")"
    if [[ -n "$role" ]]; then
        build_dilemma_role "$role" "$@"
        return
    fi
    build_dilemma_role cl "$@"
    if [[ "$complete" == "true" ]]; then
        build_dilemma_role pr "$@"
        build_dilemma_role pl "$@"
        build_dilemma_role cd "$@"
    fi
}

# The optional three-device setup leaves the normal left-central build intact.
build_dilemma_dongle() {
    echo "--- Building Dilemma with dongle ---"
    local role
    role="$(dilemma_role_override "$@")"
    if [[ -n "$role" ]]; then
        build_dilemma_role "$role" "$@"
        return
    fi
    build_dilemma_role cd "$@"
    build_dilemma_role pl "$@"
    build_dilemma_role pr "$@"
}

# The QMK boards build with the QMK toolchain that the image carries next to
# the ZMK one. qmk-build.sh takes only -p (pristine), so the zmk.sh options
# that `b all -v` or similar pass along are dropped here rather than rejected.
build_qmk() {
    local board="$1"
    shift
    if ! command -v qmk >/dev/null 2>&1; then
        echo "The qmk CLI is not in this image. Rebuild it from the Containerfile:"
        echo "  podman build -t localhost/zmk-toolchain:0.17.0 ."
        echo "or build from the host with: scripts/qmk.sh $board"
        exit 1
    fi
    local args=()
    for arg in "$@"; do
        if [[ "$arg" == "-p" ]]; then
            args+=("-p")
        fi
    done
    ./scripts/qmk-build.sh "$board" ${args[@]+"${args[@]}"}
}

build_bm40() {
    echo "--- Building BM40 (QMK) ---"
    build_qmk "bm40" "$@"
}

build_xd75() {
    echo "--- Building XD75 (QMK) ---"
    build_qmk "xd75" "$@"
}

# --- Main Script ---

complete=false

if [[ -z "${1:-}" || "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
    echo "Usage: $(basename "$0") <keyboard> [-c|--complete] [zmk.sh options]"
    echo
    echo "This script builds the firmware for a given keyboard, calling the underlying"
    echo "zmk.sh script (ZMK boards) or qmk-build.sh script (QMK boards) with the"
    echo "correct parameters."
    echo "Additional arguments are passed to zmk.sh; the QMK boards only take -p."
    echo "universal-dongle (u) builds the pinned standalone BLE HID receiver submodule in the same container."
    echo
    echo "Available keyboards: all, reset, rommana, wired_rommana, diamond, wired_diamond, choc_diamond, prisma, prisma-dongle, prisma-dongle-oled, prisma-trackball, prisma-trackpad, prisma-trackball-standalone, prisma-trackpad-standalone, zen, dilemma, dilemma-dongle, universal-dongle, bm40, xd75"
    echo
    echo "Examples:"
    echo "  $(basename "$0") rommana"
    echo "  $(basename "$0") rommana -c"
    echo "  $(basename "$0") rommana -c -v"
    echo "  $(basename "$0") bm40 -p"
    echo "  $(basename "$0") dilemma-dongle"
    echo "  $(basename "$0") u"
    exit 1
fi

if [[ "${2:-}" == "-c" || "${2:-}" == "--complete" ]]; then
    complete=true
    KEYBOARD="$1"
    shift 2
else
    KEYBOARD="$1"
    shift 1
fi

case "$KEYBOARD" in
    all|a)
        build_reset "$@"
        build_rommana "$@"
        build_wired_rommana "$@"
        build_diamond "$@"
        build_wired_diamond "$@"
        build_choc_diamond "$@"
        build_prisma "$@"
        build_zen "$@"
        build_dilemma "$@"
        build_bm40 "$@"
        build_xd75 "$@"
        ;;
    reset|s)
        build_reset "$@"
        ;;
    rommana|r)
        build_rommana "$@"
        ;;
    wired_rommana|wr)
        build_wired_rommana "$@"
        ;;
    diamond|d)
        build_diamond "$@"
        ;;
    wired_diamond|wd)
        build_wired_diamond "$@"
        ;;
    choc_diamond|cd|c)
        build_choc_diamond "$@"
        ;;
    prisma|p)
        build_prisma "$@"
        ;;
    prisma-dongle)
        build_prisma_dongle "$@"
        ;;
    prisma-dongle-oled)
        build_prisma_dongle_oled "$@"
        ;;
    prisma-trackball)
        build_prisma_trackball "$@"
        ;;
    prisma-trackpad)
        build_prisma_trackpad "$@"
        ;;
    prisma-trackball-standalone)
        build_prisma_trackball_standalone "$@"
        ;;
    prisma-trackpad-standalone)
        build_prisma_trackpad_standalone "$@"
        ;;
    zen|z)
        build_zen "$@"
        ;;
    dilemma|m)
        build_dilemma "$@"
        ;;
    dilemma-dongle|md)
        build_dilemma_dongle "$@"
        ;;
    universal-dongle|u)
        ./scripts/universal-dongle.sh "$@"
        ;;
    bm40|bm)
        build_bm40 "$@"
        ;;
    xd75|xd)
        build_xd75 "$@"
        ;;
    *)
        echo "Unknown Keyboard: '$KEYBOARD'"
        exit 1
        ;;
esac
