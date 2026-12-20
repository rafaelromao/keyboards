#!/usr/bin/env python3
"""Follow Dilemma trackpad packets through native ZMK, from the sensor to HID.

A test-only Pinnacle register emulator (zmk/tests/native_pinnacle) replays
relative packets on the emulated I2C bus. The Pinnacle driver reads them and
the shield's real input listener turns them into HID mouse reports, with the
production keymap deciding which layers are active.

Run in the ZMK toolchain with --zmk-app, --modules-dir and --build-dir.
"""

import argparse
import hashlib
import re
import shutil
import subprocess
from pathlib import Path

import native_keymap


ROOT = Path(__file__).resolve().parents[2]
SHIELD = ROOT / "zmk/keyboards/bastardkb/dilemma/boards/shields/dilemma"
KEYS = 36  # positions of the production layout; test controls come after them


def packet(x=0, y=0, wheel=0, tapped=False):
    """One relative packet as a devicetree cell, byte 0 first.

    Byte 0 holds the tap (primary button) bit and the X/Y signs, then come the
    X and Y counts and, with IntelliMouse scrolling on, the signed wheel count.
    """
    assert -256 <= x <= 255 and -256 <= y <= 255 and -128 <= wheel <= 127
    flags = 0x08 | (0x10 if x < 0 else 0) | (0x20 if y < 0 else 0) | (0x01 if tapped else 0)
    return flags << 24 | (x & 0xFF) << 16 | (y & 0xFF) << 8 | (wheel & 0xFF)


def trackpad_node(properties=""):
    """The right half's own Pinnacle node, wired to the emulated bus.

    The listener points at the split input device; here that label sits on the
    sensor itself, as the split transport forwards its events unchanged.
    """
    source = SHIELD / "dilemma_right_i2c.dtsi"
    found = re.search(r"glidepoint: glidepoint@2a \{.*?\n\s*\};", source.read_text(), re.S)
    if not found or "&pro_micro" not in found[0]:
        raise SystemExit(f"No glidepoint@2a node on a &pro_micro data-ready pin in {source}")
    node = found[0]
    node = node.replace("&pro_micro", "&gpio0").replace("{", "{ " + properties, 1)
    return "&i2c0 { glidepoint_split: " + node + " };\n"


def trackpad_driver():
    """The driver the right half selects, with the keyboard's own module if it has one."""
    conf = (SHIELD / "dilemma_peripheral_right.conf").read_text()
    lines = [line for line in conf.splitlines() if line.startswith("CONFIG_INPUT_PINNACLE")]
    module = SHIELD.parents[2]
    return "".join(line + "\n" for line in lines), [module] if (module / "zephyr/module.yml").exists() else []


class Scenario:
    """Key events for the mocked matrix and what each packet must produce."""

    def press(self, key, wait=10):
        self.steps.append(("PRESS", key, wait))

    def release(self, key, wait=10):
        self.steps.append(("RELEASE", key, wait))

    def tap(self, key, wait=10):
        self.press(key)
        self.release(key, wait)

    def __init__(self, scroll_sign=1, step=(2, 1), diagnostics=False, circular=False):
        self.steps, self.expected, self.scroll_sign, self.step = [], [], scroll_sign, step
        self.diagnostics = diagnostics
        self.circular = circular

    def report(self, raw, hid, layers=(), wheel=0, tapped=False, button=None):
        """The sensor reports raw (x, y) and wheel steps; HID must move by hid (x, y).

        HID scrolls by the wheel steps, in the direction the build is set to.
        button is the HID button state the report must set, None for no change.
        """
        value = packet(*raw, wheel=wheel, tapped=tapped)
        self.tap(f"&pinnacle_packet 0x{value:08x}")
        # One report per packet: scroll if any, movement, button change if any,
        # then ZMK clears scroll and movement for the next one.
        frames = [("scroll", 0, wheel * self.scroll_sign)] if wheel else []
        frames.append(("movement", *hid))
        if button is not None:
            frames.append(("buttons", button))
        self.expected.append({
            "name": f"packet {len(self.expected) + 1}: raw {raw} wheel {wheel} on {sorted(layers) or 'no fast layer'}",
            "packet": value,
            "layers": frozenset(layers),
            "read": (0x12, 4),
            "frames": frames + [("scroll", 0, 0), ("movement", 0, 0)],
        })

    def absolute_report(self, x, y, z, hid=(0, 0), wheel=0, layers=()):
        """Replay an absolute packet and check nonzero HID data only."""
        # PacketByte4 carries X high nibble and Y high nibble.
        value = ((x & 255) << 24) | ((y & 255) << 16) | (((x >> 8) | ((y >> 8) << 4)) << 8) | z
        self.tap(f"&pinnacle_packet 0x{value:08x}")
        frames = []
        if wheel:
            frames.append(("scroll", 0, wheel * self.scroll_sign))
        if hid != (0, 0):
            frames.append(("movement", *hid))
        self.expected.append({
            "name": f"absolute packet {len(self.expected) + 1}: ({x}, {y}, {z})",
            "packet": value, "layers": frozenset(layers), "read": (0x14, 4), "frames": frames,
        })

    def controls(self):
        """Bindings appended after the production keys of every layer."""
        return sorted({key for _, key, _ in self.steps if isinstance(key, str)})

    def events(self):
        position = {key: KEYS + index for index, key in enumerate(self.controls())}
        return " ".join(
            f"ZMK_MOCK_{action}(0,{position.get(key, key)},{wait})" for action, key, wait in self.steps
        )


def base_pointer(scenario):
    """Today's pointer: axes swapped, both inverted, 2x speed."""
    scenario.tap("&none", wait=100)
    scenario.report((2, 0), (0, -4))
    scenario.report((0, 2), (-4, 0))
    scenario.report((-4, 6), (-12, 8))
    # Every odd count scales exactly with the integer base speed.
    scenario.report((1, 0), (0, -2))
    scenario.report((1, 0), (0, -2))
    scenario.report((-1, 0), (0, 2))
    scenario.report((-1, 0), (0, 2))
    # The largest deltas a packet can carry.
    scenario.report((-256, 254), (-508, 512))
    scenario.report((0, 255), (-510, 0))
    scenario.report((0, 1), (-2, 0))
    scenario.tap("&none", wait=100)


ONE_STEP_LAYERS = ("NAV", "NAV_CP", "SHORTS", "MEDIA", "NUM", "NUM_CP", "SYM", "SYM_CP")
TWO_STEP_LAYERS = ("TEXT", "FUN", "MACROS")
FAST_LAYERS = ONE_STEP_LAYERS + TWO_STEP_LAYERS


def tier_pointer(scenario):
    """The highest active tier wins, independent of any other active layers."""
    # Multiples of 8 also avoid fractional remainders for the 3/2 test step.
    # The base speed is 2x. Verify the exact expected output at each tier.
    def check(layers, raw=(8, 16), wheel=0):
        tier = 2 if set(layers).intersection(TWO_STEP_LAYERS) else int(bool(set(layers).intersection(ONE_STEP_LAYERS)))
        num, den = scenario.step
        def scale(value):
            numerator, denominator = value * 2 * num ** tier, den ** tier
            assert numerator % denominator == 0
            return numerator // denominator
        scenario.report(raw, (-scale(raw[1]), -scale(raw[0])), layers, wheel=wheel)

    for layer in FAST_LAYERS:
        scenario.tap(f"&tog {layer}")
        check({layer}, wheel=3)
        check({layer}, (-8, -16), wheel=-2)
        scenario.tap(f"&tog {layer}")
        check(set())

    # Stack all one-step layers, then all two-step layers; remove in reverse
    # order to check that the exact lower tier is restored.
    held = set()
    for layer in FAST_LAYERS:
        scenario.tap(f"&tog {layer}")
        held.add(layer)
        check(held)
    for layer in reversed(FAST_LAYERS):
        check(held)
        scenario.tap(f"&tog {layer}")
        held.remove(layer)
        check(held)

    # Largest negative delta and near-maximum positive delta; values
    # divisible by 8 test both tiers without carrying fractional remainders.
    for layer in ("NAV", "TEXT"):
        scenario.tap(f"&tog {layer}")
        check({layer}, (-256, 248))
        check({layer}, (248, -256))
        scenario.tap(f"&tog {layer}")
    check(set())


def production_holds(scenario):
    """The keys that reach those layers on the keyboard turn the fast pointer on."""
    idle = lambda: scenario.tap("&none", wait=400)  # hold-taps want a pause before a hold
    idle()
    scenario.press(31, wait=400)  # left outer thumb: navigation
    scenario.report((8, 16), (-64, -32), {"NAV"})
    scenario.release(31)
    scenario.report((8, 16), (-32, -16))
    idle()
    scenario.press(10, wait=400)  # left pinky: shortcuts
    scenario.report((8, 16), (-64, -32), {"SHORTS"})
    scenario.release(10)
    scenario.report((8, 16), (-32, -16))
    idle()
    scenario.press(34, wait=400)  # right outer thumb: media
    scenario.report((8, 16), (-64, -32), {"MEDIA"})
    scenario.press(31)  # on media, the left thumb holds the navigation copy
    scenario.report((8, 16), (-64, -32), {"MEDIA", "NAV_CP"})
    scenario.release(34)  # the copy stays while its own thumb is down
    scenario.report((8, 16), (-64, -32), {"NAV_CP"})
    scenario.release(31)
    scenario.report((8, 16), (-32, -16))
    scenario.tap("&none", wait=100)


def scrolling(scenario):
    """The sensor's own edge scrolling reaches HID as wheel steps, one for one."""
    scenario.tap("&none", wait=100)
    for wheel in (1, -1, 127, -128):
        scenario.report((0, 0), (0, 0), wheel=wheel)
    # Movement in the same packet keeps its speed; one report carries both.
    scenario.report((8, 16), (-32, -16), wheel=3)
    # A fast pointer layer speeds up the pointer, never the wheel.
    held = set()
    for layer in FAST_LAYERS:
        scenario.tap(f"&tog {layer}")
        held.add(layer)
        expected = (-128, -64) if any(layer in held for layer in TWO_STEP_LAYERS) else (-64, -32)
        scenario.report((8, 16), expected, held, wheel=3)
        scenario.report((0, 0), (0, 0), held, wheel=-2)
    for layer in FAST_LAYERS:
        scenario.tap(f"&tog {layer}")
    scenario.report((0, 0), (0, 0), wheel=5)
    # Taps are off on the keyboard: a tapped packet presses nothing.
    scenario.report((8, 16), (-32, -16), tapped=True)
    scenario.tap("&none", wait=100)



def tapping(scenario):
    """With taps enabled on the sensor, a tap is button 1, also with scroll and on a fast layer."""
    num, den = scenario.step
    fast = (-32 * num // den, -16 * num // den)
    scenario.tap("&none", wait=100)
    scenario.report((8, 16), (-32, -16), tapped=True, button=1)
    scenario.report((8, 16), (-32, -16), button=0)
    scenario.report((0, 0), (0, 0), wheel=2, tapped=True, button=1)
    scenario.report((0, 0), (0, 0), wheel=-2, button=0)
    # A fast pointer layer speeds up the movement of a tapped packet, and
    # leaves its button and its wheel steps as they are.
    scenario.tap("&tog NAV")
    scenario.report((8, 16), fast, {"NAV"}, wheel=1, tapped=True, button=1)
    scenario.report((8, 16), fast, {"NAV"}, button=0)
    scenario.tap("&tog NAV")
    scenario.tap("&none", wait=100)


def neutral_step(scenario):
    """When the step is 1/1, both higher tiers have base speed."""
    scenario.tap("&none", wait=100)
    scenario.report((8, 16), (-32, -16))
    scenario.tap("&tog NAV")
    scenario.report((8, 16), (-32, -16), {"NAV"})
    scenario.report((1, 0), (0, -2), {"NAV"})
    scenario.report((1, 0), (0, -2), {"NAV"})
    scenario.tap("&tog NAV")
    scenario.report((8, 16), (-32, -16))
    scenario.tap("&tog TEXT")
    scenario.report((8, 16), (-32, -16), {"TEXT"})
    scenario.tap("&tog TEXT")
    scenario.tap("&none", wait=100)


def circular_scrolling(scenario):
    """Absolute packets become either local XY movement or wheel counts."""
    scenario.tap("&none", wait=100)
    # Center movement; release resets the origin.
    scenario.absolute_report(1024, 768, 10)
    scenario.absolute_report(1052, 790, 10, hid=(16, -16))
    scenario.absolute_report(0, 0, 0)
    # Clockwise full turn, including angle wrap, then counterclockwise.
    scenario.absolute_report(1920, 768, 10)
    for x, y in ((1024, 1472), (128, 768), (1024, 64), (1920, 768)):
        scenario.absolute_report(x, y, 10, wheel=-6)
    scenario.absolute_report(1024, 64, 10, wheel=6)
    scenario.absolute_report(0, 0, 0)
    # Fast navigation layer still scales only pointer movement.
    scenario.tap("&tog NAV")
    scenario.absolute_report(1024, 768, 10, layers={"NAV"})
    scenario.absolute_report(1052, 790, 10, hid=(32, -32), layers={"NAV"})
    scenario.absolute_report(0, 0, 0, layers={"NAV"})
    scenario.absolute_report(128, 768, 10, layers={"NAV"})
    scenario.absolute_report(1024, 1472, 10, wheel=6, layers={"NAV"})
    scenario.absolute_report(0, 0, 0, layers={"NAV"})
    scenario.tap("&tog NAV")
    scenario.tap("&none", wait=100)


# FeedConfig2 as the sensor must receive it: IntelliMouse scrolling on, scroll
# not disabled, GlideExtend and secondary tap off, and all taps off unless the
# node enables the primary tap.
INTELLIMOUSE, ALL_TAPS_OFF, SECONDARY_TAP_OFF, SCROLL_OFF, GLIDE_EXTEND_OFF = 0x01, 0x02, 0x04, 0x08, 0x10

# Firmware variants: default speed steps, neutral step with inverted wheel
# and taps, and default step with taps. All use native IntelliMouse packets.
VARIANTS = (
    ("step-2-1", "", INTELLIMOUSE | ALL_TAPS_OFF | SECONDARY_TAP_OFF | GLIDE_EXTEND_OFF, 1, (2, 1),
     (base_pointer, tier_pointer, production_holds, scrolling)),
    ("step-1-1-inverted-taps", "primary-tap-enable;", INTELLIMOUSE | SECONDARY_TAP_OFF | GLIDE_EXTEND_OFF, -1, (1, 1),
     (neutral_step, tapping)),
    ("step-2-1-taps", "primary-tap-enable;", INTELLIMOUSE | SECONDARY_TAP_OFF | GLIDE_EXTEND_OFF, 1, (2, 1),
     (tapping,)),
    ("step-3-2", "", INTELLIMOUSE | ALL_TAPS_OFF | SECONDARY_TAP_OFF | GLIDE_EXTEND_OFF, 1, (3, 2),
     (tier_pointer,)),
    ("step-4-1", "", INTELLIMOUSE | ALL_TAPS_OFF | SECONDARY_TAP_OFF | GLIDE_EXTEND_OFF, 1, (4, 1),
     (tier_pointer,)),
    ("circular", "", ALL_TAPS_OFF | SECONDARY_TAP_OFF | GLIDE_EXTEND_OFF | SCROLL_OFF, 1, (2, 1),
     (circular_scrolling,)),
)


def fixture(directory, scenario, properties):
    """Production definitions verbatim, plus the sensor and the test controls."""
    source = directory / "source"
    for name in ("definitions", "features"):
        shutil.copytree(ROOT / "zmk" / name, source / name, dirs_exist_ok=True)
    controls = scenario.controls()
    text = (
        '#include <behaviors.dtsi>\n#include <dt-bindings/zmk/keys.h>\n'
        '#include <dt-bindings/zmk/bt.h>\n#include <dt-bindings/zmk/kscan_mock.h>\n'
        '#include <dt-bindings/gpio/gpio.h>\n'
        + trackpad_node(properties)
        + f'#include "{SHIELD / "dilemma_glidepoint_listener.dtsi"}"\n'
        f'#include "{source / "definitions/keymap.dtsi"}"\n'
        f'#include "{SHIELD / "dilemma_fast_pointer.dtsi"}"\n'
        '/ { behaviors { pinnacle_packet: pinnacle_packet { '
        'compatible = "test,pinnacle-packet"; #binding-cells = <1>; }; }; };\n'
    )
    for name, _, bindings in native_keymap.layers():
        assert len(bindings) == KEYS, name
        text += f'&{{/keymap/{name}}} {{ bindings = <{" ".join(bindings)} {" ".join(controls)}>; }};\n'
    text += f"&kscan {{ rows = <1>; columns = <{KEYS + len(controls)}>; events = <{scenario.events()}>; }};\n"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "native_sim.keymap").write_text(text)
    conf = "CONFIG_ZMK_POINTING=y\nCONFIG_EMUL=y\n" + trackpad_driver()[0]
    if scenario.diagnostics:
        conf += "CONFIG_LOG=y\nCONFIG_INPUT_PINNACLE_INTELLIMOUSE_DIAGNOSTICS=y\nCONFIG_INPUT_LOG_LEVEL_INF=y\n"
    if scenario.circular:
        conf += ("CONFIG_INPUT_PINNACLE_CIRCULAR_SCROLL=y\n"
                 "CONFIG_INPUT_PINNACLE_CIRCULAR_RIM_PERCENT=10\n"
                 "CONFIG_INPUT_PINNACLE_CIRCULAR_STEPS_PER_TURN=24\n"
                 "CONFIG_INPUT_PINNACLE_CIRCULAR_POINTER_DIVISOR=4\n")
    (directory / "native_sim.conf").write_text(conf)


def layer_names():
    """Layer symbols by index; config.dtsi defines them before any other number."""
    config = (ROOT / "zmk/definitions/config.dtsi").read_text()
    names = {}
    for name, index in re.findall(r"^#define (\w+) (\d+)$", config, re.M):
        names.setdefault(int(index), name)
    return {index: names[index] for index in range(len(native_keymap.layers()))}


def observe(log):
    """Split the firmware log into sensor setup and one record per packet."""
    names, active, setup, packets = layer_names(), set(), [], []
    for line in log.splitlines():
        if match := re.search(r"layer_changed: layer (\d+) state (\d+)", line):
            (active.add if int(match[2]) else active.discard)(names.get(int(match[1]), match[1]))
        elif match := re.search(r"PINNACLE_EMUL packet 0x([0-9a-f]{8})", line):
            packets.append({"packet": int(match[1], 16), "layers": frozenset(active), "read": None, "frames": []})
        elif match := re.search(r"PINNACLE_EMUL packet_read reg=0x([0-9a-f]+) len=(\d+)", line):
            packets[-1]["read"] = (int(match[1], 16), int(match[2]))
        elif match := re.search(r"PINNACLE_EMUL (write|era_write) \w+=0x([0-9a-f]+) value=0x([0-9a-f]+)", line):
            if not packets:
                setup.append((match[1], int(match[2], 16), int(match[3], 16)))
        elif packets and (match := re.search(r"Mouse (movement|scroll) set to (-?\d+)/(-?\d+)", line)):
            packets[-1]["frames"].append((match[1], int(match[2]), int(match[3])))
        elif packets and (match := re.search(r"Mouse buttons set to 0x([0-9A-Fa-f]+)", line)):
            packets[-1]["frames"].append(("buttons", int(match[1], 16)))
    return setup, packets


def check(scenario, log, feed_config2):
    setup, packets = observe(log)
    failures = []
    if scenario.circular:
        assert not feed_config2 & INTELLIMOUSE and feed_config2 & SCROLL_OFF
    else:
        assert feed_config2 & INTELLIMOUSE and not feed_config2 & SCROLL_OFF
    # Relative mode, configured ADC attenuation (preserve low register bits),
    # no sleep, then the scroll and tap features.
    adc_config = 0x15  # 1x attenuation, with the emulated register's low bits preserved
    for wanted in (("write", 0x04, 0x03 if scenario.circular else 0x01), ("era_write", 0x0187, adc_config), ("write", 0x03, 0x00),
                   ("write", 0x05, feed_config2)):
        if wanted not in setup:
            failures.append(f"sensor setup lacks {wanted[0]} 0x{wanted[1]:02x} = 0x{wanted[2]:02x}"
                            f" (it has {[hex(value) for kind, reg, value in setup if (kind, reg) == wanted[:2]]})")
    if scenario.circular and ("write", 0x0A, 3) not in setup:
        failures.append("absolute mode must enable Z-idle release packets")
    if scenario.diagnostics:
        diagnostics = re.findall(
            r"Native scroll: FeedConfig2=0x([0-9a-f]+) rc=(-?\d+) HCO=0x([0-9a-f]+) rc=(-?\d+) "
            r"fw=0x([0-9a-f]+) rc=(-?\d+) packets=(\d+) wheel_packets=(\d+) last_nonzero_wheel=(-?\d+) "
            r"adc_config_written=0x([0-9a-f]+)",
            log,
        )
        if not diagnostics:
            failures.append("missing opt-in native scroll diagnostics")
        elif not all(int(d[0], 16) == feed_config2 and d[1] == d[3] == d[5] == "0"
                     and int(d[2], 16) == 0x42 and int(d[4], 16) == 0x25
                     and int(d[9], 16) == adc_config for d in diagnostics):
            failures.append(f"unexpected diagnostic register readback: {diagnostics}")
        if not any(int(d[7]) > 0 and int(d[8]) != 0 for d in diagnostics):
            failures.append("diagnostics did not observe a native wheel byte")
    elif "Native scroll: FeedConfig2=" in log:
        failures.append("native scroll diagnostics unexpectedly enabled")
    if len(packets) != len(scenario.expected):
        failures.append(f"expected {len(scenario.expected)} packets, the sensor reported {len(packets)}")
    for wanted, seen in zip(scenario.expected, packets):
        if scenario.circular:
            # Zero clearing reports are implementation detail; reject all
            # extra nonzero movement, wheel or button reports.
            seen["frames"] = [frame for frame in seen["frames"] if frame[0] == "buttons" or any(frame[1:])]
        for field in ("packet", "layers", "read", "frames"):
            if wanted[field] != seen[field]:
                failures.append(f"{wanted['name']}: {field} expected {wanted[field]}, got {seen[field]}")
    return failures


def driver_drift(app):
    """The keyboard's driver is a patched copy: say so when its base moves on."""
    copy = SHIELD.parents[2] / "drivers/input/input_pinnacle_intellimouse.c"
    base = app.parent / "zephyr/drivers/input/input_pinnacle.c"
    recorded = re.search(r"Base-SHA256: ([0-9a-f]{64})", copy.read_text())
    if not recorded:
        return [f"{copy} does not name its base with a Base-SHA256 line"]
    if not base.is_file():
        return [f"{base}, the file {copy.name} was derived from, is not in this Zephyr"]
    if hashlib.sha256(base.read_bytes()).hexdigest() == recorded[1]:
        return []
    return [f"{base} is no longer the file {copy.name} was derived from; "
            "re-derive the copy from it and update its Base-SHA256"]


def run(app, modules, build, properties, feed_config2, scenario):
    """Build one firmware variant, run it, and return what failed."""
    config = build / "config"
    fixture(config, scenario, properties)
    # All settings are given to the build, so the scenarios keep their numbers
    # when dilemma_config.h is tuned.
    settings = ("-DDILEMMA_POINTER_BASE_NUMERATOR=2;-DDILEMMA_POINTER_BASE_DENOMINATOR=1;"
                f"-DDILEMMA_POINTER_STEP_NUMERATOR={scenario.step[0]};"
                f"-DDILEMMA_POINTER_STEP_DENOMINATOR={scenario.step[1]};"
                f"-DDILEMMA_SCROLL_INVERT={int(scenario.scroll_sign < 0)}")
    command = ["west", "build", "-s", str(app), "-d", str(build / "firmware"), "-b", "native_sim//zmk_test_mock",
               "--", f"-DZMK_CONFIG={config}", f"-DZMK_EXTRA_MODULES={';'.join(map(str, modules))}",
               "-DCONFIG_ASSERT=y", f"-DDTS_EXTRA_CPPFLAGS={settings}"]
    with (build / "build.log").open("w") as log:
        result = subprocess.run(command, cwd=app, stdout=log, stderr=subprocess.STDOUT)
    if result.returncode:
        raise SystemExit(f"Native Dilemma pointer build failed; see {build / 'build.log'}")
    # The log is written whatever happens to the firmware, so a crash or a hang
    # leaves what it printed behind.
    as_text = lambda output: output.decode(errors="replace") if isinstance(output, bytes) else output or ""
    try:
        result = subprocess.run([str(build / "firmware/zephyr/zmk.exe"), "-no-rt"], text=True, capture_output=True,
                                timeout=120)
    except subprocess.TimeoutExpired as stuck:
        (build / "events.log").write_text(as_text(stuck.stdout) + as_text(stuck.stderr))
        return ["the firmware was still running after 120 s"]
    (build / "events.log").write_text(result.stdout + result.stderr)
    crashed = [f"the firmware exited with status {result.returncode}"] if result.returncode else []
    return crashed + check(scenario, result.stdout, feed_config2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zmk-app", type=Path, required=True)
    parser.add_argument("--modules-dir", type=Path, required=True)
    parser.add_argument("--build-dir", type=Path, required=True)
    args = parser.parse_args()
    app = args.zmk_app.resolve()
    defaults = re.search(r"^DEF_MODULES=\((.*?)\)$", (ROOT / "scripts/zmk.sh").read_text(), re.M)
    if not defaults:
        raise SystemExit("scripts/zmk.sh no longer lists its default modules as DEF_MODULES=(...)")
    modules = [args.modules_dir.resolve() / name for name in defaults[1].split()]
    modules.append(ROOT / "zmk/tests/native_pinnacle")
    modules += trackpad_driver()[1]
    drift = driver_drift(app)
    for failure in drift:
        print(f"FAIL {failure}")
    failed, packets = len(drift), 0
    for name, properties, feed_config2, scroll_sign, step, parts in VARIANTS:
        scenario = Scenario(scroll_sign, step, diagnostics=(name == "step-2-1"), circular=(name == "circular"))
        for part in parts:
            part(scenario)
        build = args.build_dir.resolve() / name
        build.mkdir(parents=True, exist_ok=True)
        failures = run(app, modules, build, properties, feed_config2, scenario)
        for failure in failures:
            print(f"FAIL {name}: {failure}")
        if failures:
            print(f"  see {build / 'events.log'}")
        failed += len(failures)
        packets += len(scenario.expected)
    if failed:
        raise SystemExit(f"{failed} Dilemma pointer checks failed.")
    print(f"PASS: {packets} trackpad packets reached HID as expected in {len(VARIANTS)} firmware builds.")


if __name__ == "__main__":
    main()
