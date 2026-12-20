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
    "<&zip_xy_scaler {base_num} {base_den}>"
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


def settings(numerator=2, denominator=1, invert=0, base_num=2, base_den=1):
    return [f"-DDILEMMA_POINTER_STEP_NUMERATOR={numerator}",
            f"-DDILEMMA_POINTER_STEP_DENOMINATOR={denominator}",
            f"-DDILEMMA_SCROLL_INVERT={invert}",
            f"-DDILEMMA_POINTER_BASE_NUMERATOR={base_num}",
            f"-DDILEMMA_POINTER_BASE_DENOMINATOR={base_den}"]


def header(name):
    return re.search(rf"^#define {name} (.+)$", (SHIELD / "dilemma_config.h").read_text(), re.M)[1]


def node(text, name):
    return re.search(rf"\b{name} \{{(.*?)\}};", text)[1]


def layer_index(name):
    return int(re.search(rf"^#define {name} (\d+)$", CONFIG.read_text(), re.M)[1])


class DilemmaPointerTests(unittest.TestCase):
    def assert_processors(self, text, numerator, denominator, invert=0, base_num=2, base_den=1):
        base = BASE_PROCESSORS.format(base_num=base_num, base_den=base_den) + (", <&zip_scroll_transform INPUT_TRANSFORM_Y_INVERT>" if invert else "")
        step = f"<&zip_xy_scaler {numerator} {denominator}>, "
        self.assertIn(f"input-processors = {base};", node(text, "glidepoint_listener"))
        for name, count in (("fast_pointer", 1), ("faster_pointer", 2)):
            self.assertIn(f"input-processors = {step * count}{base};", node(text, name))
            self.assertNotIn("process-next", node(text, name))

    def test_layer_groups_are_named_not_numbered_and_highest_tier_first(self):
        code, text, error = preprocess()
        self.assertEqual(code, 0, error)
        for name, group, expected in (
            ("fast_pointer", "ONE", ["NAV", "NAV_CP", "SHORTS", "MEDIA", "NUM", "NUM_CP", "SYM", "SYM_CP"]),
            ("faster_pointer", "TWO", ["TEXT", "FUN", "MACROS"]),
        ):
            names = header(f"DILEMMA_POINTER_{group}_STEP_LAYERS").split()
            self.assertEqual(names, expected)
            self.assertIn(f"layers = <{' '.join(str(layer_index(layer)) for layer in names)}>;", node(text, name))
        self.assertLess(text.index("faster_pointer {"), text.index("fast_pointer {"))
        self.assertNotRegex((SHIELD / "dilemma_fast_pointer.dtsi").read_text(), r"layers\s*=\s*<\s*\d")

    def test_one_and_two_steps_preserve_base_processors(self):
        code, text, error = preprocess(flags=settings())
        self.assertEqual(code, 0, error)
        self.assert_processors(text, 2, 1)

    def test_step_can_be_set_for_one_build(self):
        code, text, error = preprocess(flags=settings(5, 4))
        self.assertEqual(code, 0, error)
        self.assert_processors(text, 5, 4)

    def test_a_build_that_sets_nothing_uses_the_settings_header(self):
        numerator = int(header("DILEMMA_POINTER_STEP_NUMERATOR"))
        denominator = int(header("DILEMMA_POINTER_STEP_DENOMINATOR"))
        base_num = int(header("DILEMMA_POINTER_BASE_NUMERATOR"))
        base_den = int(header("DILEMMA_POINTER_BASE_DENOMINATOR"))
        invert = int(header("DILEMMA_SCROLL_INVERT"))
        code, text, error = preprocess()
        self.assertEqual(code, 0, error)
        self.assertEqual((code, text), preprocess(flags=settings(numerator, denominator, invert, base_num, base_den))[:2])
        self.assert_processors(text, numerator, denominator, invert, base_num, base_den)

    def test_base_and_step_are_independent(self):
        code, text, error = preprocess(flags=settings(3, 2, base_num=3, base_den=2))
        self.assertEqual(code, 0, error)
        self.assert_processors(text, 3, 2, base_num=3, base_den=2)

    def test_unsafe_base_ratios_stop_the_build(self):
        for num, den in ((0, 1), (1, 0), (5, 2), (4, 5), (1, 2), (-1, 1)):
            code, _, error = preprocess(flags=settings(base_num=num, base_den=den))
            self.assertNotEqual(code, 0, (num, den))
            self.assertIn("Dilemma pointer base must be a ratio from 1 to 4", error)

    def test_unsafe_step_ratios_stop_the_build(self):
        for numerator, denominator in ((1, 1), (16, 4), (16, 16), (3, 2)):
            code, _, error = preprocess(flags=settings(numerator, denominator))
            self.assertEqual(code, 0, error)
        for numerator, denominator in ((0, 1), (1, 0), (17, 5), (1, 17), (1, 2), (5, 1), (-1, 1)):
            code, _, error = preprocess(flags=settings(numerator, denominator))
            self.assertNotEqual(code, 0, (numerator, denominator))
            self.assertIn("Dilemma pointer step must be a ratio from 1 to 4", error)

    def test_scroll_direction_is_untouched_unless_inverted(self):
        code, text, error = preprocess(flags=settings(invert=0))
        self.assertEqual(code, 0, error)
        self.assertNotIn("zip_scroll_transform", text)

    def test_inverted_scroll_flips_the_wheel_at_all_pointer_speeds(self):
        code, text, error = preprocess(flags=settings(invert=1))
        self.assertEqual(code, 0, error)
        self.assert_processors(text, 2, 1, invert=1)

    def test_scroll_invert_is_a_switch(self):
        code, _, error = preprocess(flags=["-DDILEMMA_SCROLL_INVERT=2"])
        self.assertNotEqual(code, 0)
        self.assertIn("DILEMMA_SCROLL_INVERT must be 0 or 1", error)

    def test_only_roles_with_the_listener_get_the_fast_pointer(self):
        code, text, _ = preprocess(listener=False)
        self.assertEqual(code, 0)
        self.assertNotIn("fast_pointer", text)
        self.assertNotIn("faster_pointer", text)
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

    def test_scroll_diagnostics_are_opt_in_and_read_only(self):
        kconfig = (self.MODULE / "Kconfig").read_text()
        diag = kconfig.split("config INPUT_PINNACLE_INTELLIMOUSE_DIAGNOSTICS", 1)[1].split("\nconfig ", 1)[0]
        self.assertIn("depends on INPUT_PINNACLE_INTELLIMOUSE && LOG", diag)
        self.assertIn("default n", diag)
        right = (SHIELD / "dilemma_peripheral_right.conf").read_text()
        self.assertNotIn("CONFIG_INPUT_PINNACLE_INTELLIMOUSE_DIAGNOSTICS=y", right)
        driver = (self.MODULE / "drivers/input/input_pinnacle_intellimouse.c").read_text()
        init = driver.split("static void pinnacle_scroll_diag_init", 1)[1].split("static void pinnacle_scroll_diag_sample", 1)[0]
        for reg in ("FEED_CONFIG2", "PRODUCT_ID", "FIRMWARE_VERSION"):
            self.assertIn(f"pinnacle_read(dev, PINNACLE_REG_{reg}", init)
        self.assertNotIn("pinnacle_write", init)
        self.assertIn("pinnacle_scroll_diag_sample(drv_data, sample->rel_wheel);", driver)

    def test_scroll_diagnostic_overrides_require_explicit_opt_in(self):
        kconfig = (self.MODULE / "Kconfig").read_text()
        right = (SHIELD / "dilemma_peripheral_right.conf").read_text()
        driver = (self.MODULE / "drivers/input/input_pinnacle_intellimouse.c").read_text()
        for suffix in ("ALLOW_TAPS", "1X"):
            option = f"INPUT_PINNACLE_INTELLIMOUSE_DIAGNOSTIC_{suffix}"
            block = kconfig.split(f"config {option}\n", 1)[1].split("\nconfig ", 1)[0]
            self.assertIn("depends on INPUT_PINNACLE_INTELLIMOUSE_DIAGNOSTICS", block)
            self.assertIn("default n", block)
            self.assertNotIn(f"CONFIG_{option}=y", right)
            self.assertIn(f"IS_ENABLED(CONFIG_{option})", driver)
        self.assertIn("adc_config_written=0x%02x", driver)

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
