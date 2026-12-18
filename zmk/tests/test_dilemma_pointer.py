"""Devicetree contracts of the Dilemma trackpad pointer, checked with the C preprocessor.

The firmware itself is exercised by native_dilemma_pointer.py in the toolchain;
these run anywhere and keep the wiring that test relies on honest.
"""

from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SHIELD = ROOT / "zmk/keyboards/bastardkb/dilemma/boards/shields/dilemma"
CONFIG = ROOT / "zmk/definitions/config.dtsi"
LISTENER = '#include "dilemma_glidepoint_listener.dtsi"'
BASE_PROCESSORS = (
    "<&zip_xy_transform (INPUT_TRANSFORM_XY_SWAP | INPUT_TRANSFORM_X_INVERT | INPUT_TRANSFORM_Y_INVERT)>, "
    "<&zip_xy_scaler 3 2>"
)


def preprocess(listener=True, flags=()):
    """What devicetree sees of the pointer for a role with or without the listener.

    Mirrors the build: the role's overlay comes first, the keymap brings the
    layer names, and the fast pointer follows them.
    """
    compiler = shutil.which("cc") or shutil.which("gcc")
    if not compiler:
        raise unittest.SkipTest("no C preprocessor")
    with tempfile.TemporaryDirectory() as directory:
        stubs = Path(directory)
        for header in ("input/processors.dtsi", "dt-bindings/zmk/input_transform.h"):
            (stubs / header).parent.mkdir(parents=True, exist_ok=True)
            (stubs / header).write_text("")
        source = stubs / "role.dts"
        source.write_text(
            (f'#include "{SHIELD / "dilemma_glidepoint_listener.dtsi"}"\n' if listener else "")
            + f'#include "{CONFIG}"\n#include "{SHIELD / "dilemma_fast_pointer.dtsi"}"\n'
        )
        result = subprocess.run(
            [compiler, "-E", "-P", "-x", "assembler-with-cpp", "-nostdinc", "-undef", "-I", str(stubs),
             *flags, str(source)],
            text=True, capture_output=True,
        )
    # One space between tokens, none before a separator: macros leave both.
    text = re.sub(r" ([,;])", r"\1", " ".join(result.stdout.split()))
    return result.returncode, text, result.stderr


def settings(multiplier=10, invert=0):
    """Build flags that fix both pointer settings, whatever dilemma_config.h holds.

    The header is there to be tuned; a test about one value names it here.
    """
    return [f"-DDILEMMA_NAV_POINTER_MULTIPLIER={multiplier}", f"-DDILEMMA_SCROLL_INVERT={invert}"]


def header(name):
    return re.search(rf"^#define {name} (.+)$", (SHIELD / "dilemma_config.h").read_text(), re.M)[1]


def node(text, name):
    return re.search(rf"\b{name} \{{(.*?)\}};", text)[1]


def layer_index(name):
    return int(re.search(rf"^#define {name} (\d+)$", CONFIG.read_text(), re.M)[1])


class DilemmaPointerTests(unittest.TestCase):
    def test_fast_pointer_layers_are_named_not_numbered(self):
        names = header("DILEMMA_FAST_POINTER_LAYERS").split()
        self.assertEqual(names, ["NAV", "NAV_CP", "SHORTS", "MEDIA"])
        code, text, error = preprocess()
        self.assertEqual(code, 0, error)
        self.assertIn(f"layers = <{' '.join(str(layer_index(name)) for name in names)}>;",
                      node(text, "fast_pointer"))
        self.assertNotRegex((SHIELD / "dilemma_fast_pointer.dtsi").read_text(), r"layers\s*=\s*<\s*\d")

    def test_fast_pointer_is_the_base_pointer_times_the_multiplier_applied_once(self):
        _, text, _ = preprocess(flags=settings(multiplier=10))
        self.assertIn(f"input-processors = {BASE_PROCESSORS};", node(text, "glidepoint_listener"))
        fast = node(text, "fast_pointer")
        self.assertIn(f"input-processors = <&zip_xy_scaler 10 1>, {BASE_PROCESSORS};", fast)
        # ZMK repeats a process-next override for every active layer it names.
        self.assertNotIn("process-next", fast)

    def test_multiplier_can_be_set_for_one_build(self):
        _, text, _ = preprocess(flags=settings(multiplier=4))
        self.assertIn(f"input-processors = <&zip_xy_scaler 4 1>, {BASE_PROCESSORS};", node(text, "fast_pointer"))

    def test_a_build_that_sets_nothing_uses_the_settings_header(self):
        multiplier, invert = int(header("DILEMMA_NAV_POINTER_MULTIPLIER")), int(header("DILEMMA_SCROLL_INVERT"))
        code, text, error = preprocess()
        self.assertEqual(code, 0, error)
        self.assertEqual((code, text), preprocess(flags=settings(multiplier, invert))[:2])
        self.assertIn(f"<&zip_xy_scaler {multiplier} 1>", node(text, "fast_pointer"))

    def test_multiplier_outside_1_to_16_stops_the_build(self):
        # 16 is the largest scaler parameter ZMK supports; with it the largest
        # packet (256 counts) still stays far inside a 16-bit report.
        for value in (1, 16):
            code, _, error = preprocess(flags=[f"-DDILEMMA_NAV_POINTER_MULTIPLIER={value}"])
            self.assertEqual(code, 0, error)
        for value in (0, 17, -1):
            code, _, error = preprocess(flags=[f"-DDILEMMA_NAV_POINTER_MULTIPLIER={value}"])
            self.assertNotEqual(code, 0, value)
            self.assertIn("DILEMMA_NAV_POINTER_MULTIPLIER must be between 1 and 16", error)

    def test_scroll_direction_is_untouched_unless_inverted(self):
        code, text, error = preprocess(flags=settings(invert=0))
        self.assertEqual(code, 0, error)
        self.assertIn("fast_pointer", text)
        self.assertNotIn("zip_scroll_transform", text)

    def test_inverted_scroll_flips_the_wheel_at_both_pointer_speeds(self):
        inverted = BASE_PROCESSORS + ", <&zip_scroll_transform INPUT_TRANSFORM_Y_INVERT>"
        _, text, _ = preprocess(flags=settings(multiplier=10, invert=1))
        self.assertIn(f"input-processors = {inverted};", node(text, "glidepoint_listener"))
        self.assertIn(f"input-processors = <&zip_xy_scaler 10 1>, {inverted};", node(text, "fast_pointer"))

    def test_scroll_invert_is_a_switch(self):
        code, _, error = preprocess(flags=["-DDILEMMA_SCROLL_INVERT=2"])
        self.assertNotEqual(code, 0)
        self.assertIn("DILEMMA_SCROLL_INVERT must be 0 or 1", error)

    def test_only_roles_with_the_listener_get_the_fast_pointer(self):
        code, text, _ = preprocess(listener=False)
        self.assertEqual(code, 0)
        self.assertNotIn("fast_pointer", text)
        self.assertNotIn("glidepoint_listener", text)
        for role, owns_listener in (("central_left", True), ("central_dongle", True),
                                    ("peripheral_left", False), ("peripheral_right", False)):
            overlay = (SHIELD / f"dilemma_{role}.overlay").read_text()
            self.assertEqual(LISTENER in overlay, owns_listener, role)

    def test_keymap_adds_the_fast_pointer_after_the_layer_definitions(self):
        keymap = (SHIELD / "dilemma.keymap").read_text()
        definitions = keymap.index('definitions/keymap.dtsi"')
        self.assertGreater(keymap.index('#include "dilemma_fast_pointer.dtsi"'), definitions)


class DilemmaTrackpadDriverTests(unittest.TestCase):
    """The right half swaps Zephyr's Pinnacle driver for the keyboard's scrolling copy."""

    MODULE = SHIELD.parents[2]

    def test_only_the_trackpad_half_selects_the_scrolling_driver(self):
        right = (SHIELD / "dilemma_peripheral_right.conf").read_text().splitlines()
        # Both lines: the two drivers bind to the same devicetree node.
        self.assertIn("CONFIG_INPUT_PINNACLE=n", right)
        self.assertIn("CONFIG_INPUT_PINNACLE_INTELLIMOUSE=y", right)
        for role in ("central_left", "central_dongle", "peripheral_left"):
            self.assertNotIn("INPUT_PINNACLE", (SHIELD / f"dilemma_{role}.conf").read_text(), role)

    def test_driver_ships_as_a_module_of_the_keyboard_config(self):
        # The build scripts add zmk/keyboards/<config> as a module when it has
        # this file; the Dilemma builds in validate-displays.sh depend on it.
        self.assertTrue((self.MODULE / "zephyr/module.yml").is_file())
        kconfig = (self.MODULE / "Kconfig").read_text()
        self.assertIn("config INPUT_PINNACLE_INTELLIMOUSE", kconfig)
        self.assertIn("depends on !INPUT_PINNACLE", kconfig)
        self.assertIn("zephyr_library_sources(drivers/input/input_pinnacle_intellimouse.c)",
                      (self.MODULE / "CMakeLists.txt").read_text())

    def test_driver_copy_keeps_its_license_and_names_its_base(self):
        driver = (self.MODULE / "drivers/input/input_pinnacle_intellimouse.c").read_text()
        self.assertIn("Copyright (c) 2024 Ilia Kharin", driver)
        self.assertIn("SPDX-License-Identifier: Apache-2.0", driver)
        self.assertRegex(driver, r"Base-SHA256: [0-9a-f]{64}\n")
        self.assertIn("#define DT_DRV_COMPAT cirque_pinnacle", driver)

    def test_trackpad_node_uses_the_stock_binding_unchanged(self):
        found = re.search(r"glidepoint: glidepoint@2a \{(.*?)\n\s*\};",
                          (SHIELD / "dilemma_right_i2c.dtsi").read_text(), re.S)
        self.assertIsNotNone(found, "no glidepoint@2a node in dilemma_right_i2c.dtsi")
        node = found[1]
        properties = set(re.findall(r"^\s*([\w#-]+)\s*(?:=|;)", node, re.M))
        self.assertEqual(properties, {"compatible", "reg", "status", "data-ready-gpios", "sensitivity"})
        self.assertIn('compatible = "cirque,pinnacle";', node)


if __name__ == "__main__":
    unittest.main()
