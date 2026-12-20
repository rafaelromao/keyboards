#!/bin/bash
# Run inside the initialized ZMK toolchain container. Does not fetch or checkout.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP="$ROOT/modules/zmkfirmware/zmk/app"
DISPLAY_MODULE="${ZMK_DONGLE_DISPLAY_MODULE:?Set to the absolute module working-tree path}"
OUTPUT="${ZMK_DISPLAY_BUILD_DIR:-$ROOT/build/display-validation}"
# Relative to where this was started, not to the workspace entered below.
[[ "$OUTPUT" == /* ]] || OUTPUT="$PWD/$OUTPUT"
MODULES="$DISPLAY_MODULE"
for module in rafaelromao/zmk-sentence-case urob/zmk-leader-key urob/zmk-auto-layer \
    urob/zmk-adaptive-key rafaelromao/zmk-layer-morph rafaelromao/zmk-vim-mode \
    rafaelromao/zmk-layer-hud rafaelromao/zmk-os-detection; do
    MODULES+=";$ROOT/modules/$module"
done

# west only knows "build" inside its workspace, wherever this was started from.
cd "$APP"

build() {
    local config="$1" shield="$2" extra="${3:-}"
    local variant="${4:-$shield}"
    local directory="$OUTPUT/$variant"
    local extra_args=()
    # Like scripts/zmk.sh: a keyboard config can carry its own module.
    local modules="$MODULES"
    if [[ -f "$ROOT/zmk/keyboards/$config/zephyr/module.yml" ]]; then
        modules+=";$ROOT/zmk/keyboards/$config"
    fi
    if [[ -n "${5:-}" ]]; then
        extra_args+=("-DEXTRA_CONF_FILE=$5")
    fi
    if [[ -n "${6:-}" ]]; then
        extra_args+=("-DEXTRA_DTC_OVERLAY_FILE=$6")
    fi
    mkdir -p "$OUTPUT"
    if ! west build -s "$APP" -b nice_nano//zmk -d "$directory" -S layer-hud-usb-uart -- \
        "-DSHIELD=$shield $extra" "-DZMK_CONFIG=$ROOT/zmk/keyboards/$config" \
        "-DZMK_EXTRA_MODULES=$modules" "${extra_args[@]}" >"$OUTPUT/$variant.log" 2>&1; then
        tail -100 "$OUTPUT/$variant.log"
        return 1
    fi
    echo "PASS $variant"
}

build bastardkb/dilemma dilemma_central_dongle dongle_display_relay
build bastardkb/dilemma dilemma_peripheral_left dongle_display
build bastardkb/dilemma dilemma_peripheral_right
build bastardkb/dilemma dilemma_central_left dongle_display
build rafaelromao/diamond diamond_central_dongle dongle_display
build rafaelromao/choc_diamond choc_diamond_central_dongle dongle_display
build mabroum/rommana rommana_central_dongle dongle_display

# Config overrides prove that small screens do not lose optional widgets, and
# the same screen/relay supports a 128x64 display on a peripheral as well.
WIDGETS="$ROOT/zmk/tests/fixtures/display-all-widgets.conf"
TALL="$ROOT/zmk/tests/fixtures/display-128x64.overlay"
build bastardkb/dilemma dilemma_peripheral_left dongle_display dilemma_peripheral_all_32 "$WIDGETS"
build bastardkb/dilemma dilemma_peripheral_left dongle_display dilemma_peripheral_all_64 "$WIDGETS" "$TALL"
build bastardkb/dilemma dilemma_central_left dongle_display dilemma_central_all_32 "$WIDGETS"

python3 - "$OUTPUT" "$ROOT" <<'PY'
from pathlib import Path
import os
import re
import subprocess
import sys

root = Path(sys.argv[1])
repository = Path(sys.argv[2])
def config(shield):
    return (root / shield / "zephyr/.config").read_text()
def settings(shield):
    return dict(re.findall(r"^(CONFIG_\w+)=(.*)$", config(shield), re.MULTILINE))
def devicetree(shield):
    return (root / shield / "zephyr/zephyr.dts").read_text()
central = config("dilemma_central_dongle")
left = config("dilemma_peripheral_left")
right = config("dilemma_peripheral_right")
for name in ("ZMK_DISPLAY", "ZMK_BATTERY", "ZMK_BATTERY_REPORTING", "LVGL"):
    assert f"CONFIG_{name}=y" not in central, name
assert "CONFIG_ZMK_DONGLE_DISPLAY_STATUS_SYNC=y" in central
assert "CONFIG_ZMK_SPLIT_BLE_CENTRAL_PERIPHERALS=2" in central
assert "CONFIG_ZMK_SPLIT_ROLE_CENTRAL=y" not in left
assert "CONFIG_ZMK_DISPLAY=y" in left
assert "CONFIG_ZMK_DONGLE_DISPLAY_STATUS_SYNC=y" in left
assert "CONFIG_ZMK_DONGLE_DISPLAY_STATUS_SCREEN=y" not in left
for name in ("ZMK_WPM", "ZMK_HID_INDICATORS"):
    assert f"CONFIG_{name}=y" in central, name
    assert f"CONFIG_{name}=y" not in left, name
assert "CONFIG_ZMK_INPUT_SPLIT=y" in right
for name in ("ZMK_DISPLAY", "DISPLAY", "LVGL"):
    assert f"CONFIG_{name}=y" not in right, name

# Trackpad: the right half builds the keyboard's scrolling copy of the Pinnacle
# driver, not Zephyr's, for the unchanged stock devicetree node.
assert "CONFIG_INPUT_PINNACLE_INTELLIMOUSE=y" in right
assert "CONFIG_INPUT_PINNACLE_INTELLIMOUSE_DIAGNOSTICS=y" not in right
assert "CONFIG_INPUT_PINNACLE=y" not in right
objects = [path.name for path in (root / "dilemma_peripheral_right").rglob("input_pinnacle*.obj")]
assert objects == ["input_pinnacle_intellimouse.c.obj"], objects
trackpad = re.search(r"glidepoint: glidepoint@2a \{(.*?)\};", devicetree("dilemma_peripheral_right"), re.S)[1]
assert 'compatible = "cirque,pinnacle";' in trackpad
assert 'sensitivity = "1x";' in trackpad
assert set(re.findall(r"^\s*([\w#-]+)\s*(?:=|;)", trackpad, re.M)) == {
    "compatible", "reg", "status", "data-ready-gpios", "sensitivity", "phandle"}, trackpad

# Pointer: the roles that own the listener keep the base processors and replace
# them, once, with the multiplied ones on the fast pointer layers. The layers,
# the multiplier and the scroll direction are whatever dilemma_config.h holds;
# the layers are looked up by name, so renumbering them cannot go unnoticed.
definitions = (repository / "zmk/definitions/config.dtsi").read_text()
knobs = (repository / "zmk/keyboards/bastardkb/dilemma/boards/shields/dilemma/dilemma_config.h").read_text()
def knob(name):
    return re.search(rf"^#define {name} (.+)$", knobs, re.M)[1]
def layer_indices(group):
    return [int(re.search(rf"^#define {layer} (\d+)$", definitions, re.M)[1])
            for layer in knob(f"DILEMMA_POINTER_{group}_STEP_LAYERS").split()]
numerator = int(knob("DILEMMA_POINTER_STEP_NUMERATOR"))
denominator = int(knob("DILEMMA_POINTER_STEP_DENOMINATOR"))
inverted = int(knob("DILEMMA_SCROLL_INVERT")) == 1
base_num = int(knob("DILEMMA_POINTER_BASE_NUMERATOR"))
base_den = int(knob("DILEMMA_POINTER_BASE_DENOMINATOR"))
base = f"< &zip_xy_transform 0x7 >, < &zip_xy_scaler {hex(base_num)} {hex(base_den)} >"
step = f"< &zip_xy_scaler {hex(numerator)} {hex(denominator)} >, "
if inverted:
    base += ", < &zip_scroll_transform 0x4 >"
for shield in ("dilemma_central_left", "dilemma_central_dongle"):
    listener = re.search(r"glidepoint_listener: glidepoint_listener \{(.*?faster_pointer \{.*?\};.*?fast_pointer \{.*?\};)\s*\};", devicetree(shield), re.S)[1]
    own = listener.split("faster_pointer {")[0]
    assert "device = < &glidepoint_split >;" in own, shield
    assert f"input-processors = {base};" in own, (shield, own)
    assert listener.index("faster_pointer {") < listener.index("fast_pointer {"), shield
    for name, group, count in (("fast_pointer", "ONE", 1), ("faster_pointer", "TWO", 2)):
        child = re.search(rf"\b{name} \{{(.*?)\}};", listener, re.S)[1]
        indices = layer_indices(group)
        assert f"layers = < {' '.join(hex(index) for index in indices)} >;" in child, (shield, child)
        assert f"input-processors = {step * count}{base};" in child, (shield, child)
    assert "process-next" not in listener, shield
    assert ("zip_scroll" in listener) == inverted, shield
for shield in ("dilemma_peripheral_left", "dilemma_peripheral_right"):
    assert "glidepoint_listener" not in devicetree(shield), shield
    assert "fast_pointer" not in devicetree(shield), shield
    assert "faster_pointer" not in devicetree(shield), shield

# OLED: the left half draws the same screen as the central and as a peripheral
# of the dongle. Only where the status comes from may differ: the central reads
# its own battery (first row), the peripheral is sent everything.
standalone, relayed = settings("dilemma_central_left"), settings("dilemma_peripheral_left")
role_owned = {"CONFIG_ZMK_DONGLE_DISPLAY_DONGLE_BATTERY", "CONFIG_ZMK_DONGLE_DISPLAY_STATUS_SYNC"}
prefixes = ("CONFIG_ZMK_DISPLAY", "CONFIG_ZMK_DONGLE_DISPLAY", "CONFIG_LV_", "CONFIG_LVGL", "CONFIG_SSD1306",
            "CONFIG_DISPLAY")
compared = {name for name in standalone.keys() | relayed.keys() if name.startswith(prefixes)} - role_owned
different = {name: (standalone.get(name), relayed.get(name)) for name in compared
             if standalone.get(name) != relayed.get(name)}
assert not different, different
assert len(compared) > 50, len(compared)
for name in ("CONFIG_ZMK_DISPLAY", "CONFIG_ZMK_DONGLE_DISPLAY_LAYER", "CONFIG_ZMK_DONGLE_DISPLAY_MAC_MODIFIERS",
             "CONFIG_ZMK_DISPLAY_BLANK_ON_IDLE"):
    assert standalone.get(name) == relayed.get(name) == "y", name
assert standalone["CONFIG_ZMK_IDLE_TIMEOUT"] == relayed["CONFIG_ZMK_IDLE_TIMEOUT"] == "60000"
assert standalone.get("CONFIG_ZMK_DONGLE_DISPLAY_DONGLE_BATTERY") == "y"
assert "CONFIG_ZMK_DONGLE_DISPLAY_STATUS_SYNC" not in standalone
assert "CONFIG_ZMK_SLEEP" not in standalone and relayed.get("CONFIG_ZMK_SLEEP") == "y"
nm = Path(os.environ["ZEPHYR_SDK_INSTALL_DIR"]) / "arm-zephyr-eabi/bin/arm-zephyr-eabi-nm"
elf = root / "dilemma_peripheral_left/zephyr/zmk.elf"
symbols = subprocess.check_output([str(nm), str(elf)], text=True)
assert re.search(r" T zmk_display_status_screen$", symbols, re.MULTILINE)
assert re.search(r" t receive_status$", symbols, re.MULTILINE)
assert b"ddstat\0" in elf.read_bytes(), "Split receiver must use its short device name"
central_symbols = subprocess.check_output(
    [str(nm), str(root / "dilemma_central_dongle/zephyr/zmk.elf")], text=True
)
assert "zmk_battery_state_of_charge" not in central_symbols
for variant in ("dilemma_peripheral_all_32", "dilemma_peripheral_all_64", "dilemma_central_all_32"):
    built = config(variant)
    for widget in ("BONGO_CAT", "MODIFIERS", "LAYER", "WPM"):
        assert f"CONFIG_ZMK_DONGLE_DISPLAY_{widget}=y" in built, (variant, widget)
    assert "CONFIG_ZMK_DONGLE_DISPLAY_STATUS_SCREEN=y" not in built
    symbols = subprocess.check_output([str(nm), str(root / variant / "zephyr/zmk.elf")], text=True)
    for widget in ("bongo_cat", "modifiers", "hid_indicators", "layer_status", "wpm_status", "output_status", "dongle_battery_status"):
        assert re.search(rf" T zmk_widget_{widget}_init$", symbols, re.MULTILINE), (variant, widget)
    if "peripheral" in variant:
        assert "zmk_keymap_highest_layer_active" not in symbols
        assert "zmk_wpm_get_state" not in symbols
    dts = (root / variant / "zephyr/zephyr.dts").read_text()
    height = "0x40" if variant.endswith("64") else "0x20"
    assert f"height = < {height} >" in dts, variant
print("PASS generated roles, headless central, and original widgets on 128x32/128x64")
print("PASS trackpad scrolling driver, fast pointer layers, and matching left OLEDs")
PY
# The display module is not pinned: say which revision these builds used.
echo "Display module: $(git -C "$DISPLAY_MODULE" rev-parse HEAD 2>/dev/null || echo "not a git checkout")"
