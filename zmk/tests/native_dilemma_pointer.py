#!/usr/bin/env python3
"""Follow Dilemma trackpad packets through native ZMK, from the sensor to HID.

A test-only Pinnacle register emulator (zmk/tests/native_pinnacle) replays
relative packets on the emulated I2C bus. The Pinnacle driver reads them and
the shield's real input listener turns them into HID mouse reports, with the
production keymap deciding which layers are active.

Run in the ZMK toolchain with --zmk-app, --modules-dir and --build-dir.
"""

import argparse
import re
import subprocess
from pathlib import Path

import native_keymap


ROOT = Path(__file__).resolve().parents[2]
SHIELD = ROOT / "zmk/keyboards/bastardkb/dilemma/boards/shields/dilemma"
KEYS = 36  # positions of the production layout; test controls come after them


def packet(x=0, y=0):
    """One relative packet as a devicetree cell, byte 0 first."""
    assert -256 <= x <= 255 and -256 <= y <= 255
    flags = 0x08 | (0x10 if x < 0 else 0) | (0x20 if y < 0 else 0)
    return flags << 24 | (x & 0xFF) << 16 | (y & 0xFF) << 8


def trackpad_node():
    """The right half's own Pinnacle node, wired to the emulated bus.

    The listener points at the split input device; here that label sits on the
    sensor itself, as the split transport forwards its events unchanged.
    """
    text = (SHIELD / "dilemma_right_i2c.dtsi").read_text()
    node = re.search(r"glidepoint: glidepoint@2a \{.*?\n    \};", text, re.S)[0]
    assert "&pro_micro" in node
    return "&i2c0 { glidepoint_split: " + node.replace("&pro_micro", "&gpio0") + " };\n"


class Scenario:
    """Key events for the mocked matrix and what each packet must produce."""

    def __init__(self):
        self.steps, self.expected = [], []

    def press(self, key, wait=10):
        self.steps.append(("PRESS", key, wait))

    def release(self, key, wait=10):
        self.steps.append(("RELEASE", key, wait))

    def tap(self, key, wait=10):
        self.press(key)
        self.release(key, wait)

    def report(self, raw, hid, layers=()):
        """The sensor reports raw (x, y); HID must move by hid (x, y)."""
        key = f"&pinnacle_packet 0x{packet(*raw):08x}"
        self.tap(key)
        self.expected.append({
            "name": f"packet {len(self.expected) + 1}: raw {raw} on {sorted(layers) or 'no fast layer'}",
            "packet": packet(*raw),
            "layers": frozenset(layers),
            # One report: the movement, then ZMK clears scroll and movement.
            "frames": [("movement", *hid), ("scroll", 0, 0), ("movement", 0, 0)],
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
    """Today's pointer: axes swapped, both inverted, 3/2 speed."""
    scenario.tap("&none", wait=100)
    scenario.report((2, 0), (0, -3))
    scenario.report((0, 2), (-3, 0))
    scenario.report((-4, 6), (-9, 6))
    # An odd count leaves half a step, which the next packet picks up.
    scenario.report((1, 0), (0, -1))
    scenario.report((1, 0), (0, -2))
    scenario.report((-1, 0), (0, 1))
    scenario.report((-1, 0), (0, 2))
    # The largest deltas a packet can carry.
    scenario.report((-256, 254), (-381, 384))
    scenario.report((0, 255), (-382, 0))
    scenario.report((0, 1), (-2, 0))
    scenario.tap("&none", wait=100)


FAST_LAYERS = ("NAV", "NAV_CP", "SHORTS", "MEDIA")


def fast_pointer(scenario):
    """Navigation (and its copy), shortcuts and media move the pointer 10 times faster."""
    for layer in FAST_LAYERS:
        scenario.tap(f"&tog {layer}")
        scenario.report((2, 4), (-60, -30), {layer})
        scenario.report((-2, -4), (60, 30), {layer})
        scenario.tap(f"&tog {layer}")
        scenario.report((2, 4), (-6, -3))
    # Several fast layers at once are still 10 times, not 100 or more.
    held = set()
    for layer in FAST_LAYERS:
        scenario.tap(f"&tog {layer}")
        held.add(layer)
        scenario.report((2, 4), (-60, -30), held)
    for layer in FAST_LAYERS:
        scenario.report((2, 4), (-60, -30), held)
        scenario.tap(f"&tog {layer}")
        held.discard(layer)
    scenario.report((2, 4), (-6, -3))
    # Another layer on top does not hide a fast layer, and is not fast itself.
    scenario.tap("&tog FUN")
    scenario.report((2, 4), (-6, -3), {"FUN"})
    scenario.tap("&tog NAV")
    scenario.report((2, 4), (-60, -30), {"NAV", "FUN"})
    scenario.tap("&tog FUN")
    # The largest deltas still fit a report: 255 and -256 become 3825 and 3840 counts.
    scenario.report((-256, 255), (-3825, 3840), {"NAV"})
    scenario.report((255, -256), (3840, -3825), {"NAV"})
    scenario.tap("&tog NAV")
    scenario.report((2, 4), (-6, -3))


def production_holds(scenario):
    """The keys that reach those layers on the keyboard turn the fast pointer on."""
    idle = lambda: scenario.tap("&none", wait=400)  # hold-taps want a pause before a hold
    idle()
    scenario.press(31, wait=400)  # left outer thumb: navigation
    scenario.report((2, 4), (-60, -30), {"NAV"})
    scenario.release(31)
    scenario.report((2, 4), (-6, -3))
    idle()
    scenario.press(10, wait=400)  # left pinky: shortcuts
    scenario.report((2, 4), (-60, -30), {"SHORTS"})
    scenario.release(10)
    scenario.report((2, 4), (-6, -3))
    idle()
    scenario.press(34, wait=400)  # right outer thumb: media
    scenario.report((2, 4), (-60, -30), {"MEDIA"})
    scenario.press(31)  # on media, the left thumb holds the navigation copy
    scenario.report((2, 4), (-60, -30), {"MEDIA", "NAV_CP"})
    scenario.release(34)  # the copy stays while its own thumb is down
    scenario.report((2, 4), (-60, -30), {"NAV_CP"})
    scenario.release(31)
    scenario.report((2, 4), (-6, -3))
    scenario.tap("&none", wait=100)


def multiplier_one(scenario):
    """Built with DILEMMA_NAV_POINTER_MULTIPLIER=1, a fast layer is as slow as no layer."""
    scenario.tap("&none", wait=100)
    scenario.report((2, 4), (-6, -3))
    scenario.tap("&tog NAV")
    scenario.report((2, 4), (-6, -3), {"NAV"})
    scenario.report((1, 0), (0, -1), {"NAV"})
    scenario.report((1, 0), (0, -2), {"NAV"})
    scenario.tap("&tog NAV")
    scenario.report((2, 4), (-6, -3))
    scenario.tap("&none", wait=100)


# Firmware builds to run: name, extra build arguments, and what to do with each.
VARIANTS = (
    ("default", (), (base_pointer, fast_pointer, production_holds)),
    ("multiplier-1", ("-DDTS_EXTRA_CPPFLAGS=-DDILEMMA_NAV_POINTER_MULTIPLIER=1",), (multiplier_one,)),
)


def fixture(directory, scenario):
    """Production definitions verbatim, plus the sensor and the test controls."""
    source = directory / "source"
    for name in ("definitions", "features"):
        native_keymap.shutil.copytree(ROOT / "zmk" / name, source / name, dirs_exist_ok=True)
    controls = scenario.controls()
    text = (
        '#include <behaviors.dtsi>\n#include <dt-bindings/zmk/keys.h>\n'
        '#include <dt-bindings/zmk/bt.h>\n#include <dt-bindings/zmk/kscan_mock.h>\n'
        '#include <dt-bindings/gpio/gpio.h>\n'
        + trackpad_node()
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
    (directory / "native_sim.conf").write_text("CONFIG_ZMK_POINTING=y\nCONFIG_EMUL=y\n")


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
            packets.append({"packet": int(match[1], 16), "layers": frozenset(active), "frames": []})
        elif match := re.search(r"PINNACLE_EMUL (write|era_write) \w+=0x([0-9a-f]+) value=0x([0-9a-f]+)", line):
            if not packets:
                setup.append((match[1], int(match[2], 16), int(match[3], 16)))
        elif packets and (match := re.search(r"Mouse (movement|scroll) set to (-?\d+)/(-?\d+)", line)):
            packets[-1]["frames"].append((match[1], int(match[2]), int(match[3])))
    return setup, packets


def check(scenario, log):
    setup, packets = observe(log)
    failures = []
    # Pointer settings of the sensor: feed on in relative mode, 2x sensitivity
    # (low bits of the extended register kept), no sleep.
    for wanted in (("write", 0x04, 0x01), ("era_write", 0x0187, 0x55), ("write", 0x03, 0x00)):
        if wanted not in setup:
            failures.append(f"sensor setup lacks {wanted[0]} 0x{wanted[1]:02x} = 0x{wanted[2]:02x}")
    if len(packets) != len(scenario.expected):
        failures.append(f"expected {len(scenario.expected)} packets, the sensor reported {len(packets)}")
    for wanted, seen in zip(scenario.expected, packets):
        for field in ("packet", "layers", "frames"):
            if wanted[field] != seen[field]:
                failures.append(f"{wanted['name']}: {field} expected {wanted[field]}, got {seen[field]}")
    return failures


def run(app, modules, build, arguments, scenario):
    """Build one firmware variant, run it, and return what failed."""
    config = build / "config"
    fixture(config, scenario)
    command = ["west", "build", "-s", str(app), "-d", str(build / "firmware"), "-b", "native_sim//zmk_test_mock",
               "--", f"-DZMK_CONFIG={config}", f"-DZMK_EXTRA_MODULES={';'.join(map(str, modules))}",
               "-DCONFIG_ASSERT=y", *arguments]
    with (build / "build.log").open("w") as log:
        result = subprocess.run(command, cwd=app, stdout=log, stderr=subprocess.STDOUT)
    if result.returncode:
        raise SystemExit(f"Native Dilemma pointer build failed; see {build / 'build.log'}")
    result = subprocess.run([str(build / "firmware/zephyr/zmk.exe"), "-no-rt"], text=True, capture_output=True,
                            check=True, timeout=120)
    (build / "events.log").write_text(result.stdout + result.stderr)
    return check(scenario, result.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zmk-app", type=Path, required=True)
    parser.add_argument("--modules-dir", type=Path, required=True)
    parser.add_argument("--build-dir", type=Path, required=True)
    args = parser.parse_args()
    app = args.zmk_app.resolve()
    defaults = re.search(r"^DEF_MODULES=\((.*?)\)$", (ROOT / "scripts/zmk.sh").read_text(), re.M)[1].split()
    modules = [args.modules_dir.resolve() / name for name in defaults] + [ROOT / "zmk/tests/native_pinnacle"]
    failed = packets = 0
    for name, arguments, parts in VARIANTS:
        scenario = Scenario()
        for part in parts:
            part(scenario)
        build = args.build_dir.resolve() / name
        build.mkdir(parents=True, exist_ok=True)
        failures = run(app, modules, build, arguments, scenario)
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
