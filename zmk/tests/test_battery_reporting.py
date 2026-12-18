"""Battery forwarding is enabled on standalone split centrals."""

from pathlib import Path
import unittest


KEYBOARDS = Path(__file__).resolve().parents[1] / "keyboards"
FETCH = "CONFIG_ZMK_SPLIT_BLE_CENTRAL_BATTERY_LEVEL_FETCHING"
PROXY = "CONFIG_ZMK_SPLIT_BLE_CENTRAL_BATTERY_LEVEL_PROXY"
REPORTING = "CONFIG_ZMK_BATTERY_REPORTING"
BAS = "CONFIG_BT_BAS"
BATTERY_OPTIONS = (FETCH, PROXY, REPORTING, BAS)
ZEN = KEYBOARDS / "lowprokb.ca/corneish-zen"


def battery_options(path):
    options = {}
    for line in path.read_text().splitlines():
        if line.startswith("# CONFIG_") and line.endswith(" is not set"):
            key, value = line.removeprefix("# ").removesuffix(" is not set"), "n"
        else:
            key, _, value = line.partition("=")
        if key in BATTERY_OPTIONS:
            options[key] = value
    return options


class BatteryReportingTest(unittest.TestCase):
    def test_standalone_split_centrals_forward_batteries(self):
        centrals = sorted(KEYBOARDS.glob("**/*_central_left.conf"))
        centrals += sorted(KEYBOARDS.glob("**/*_central_right.conf"))
        centrals.append(ZEN / "corneish_zen_left.conf")
        self.assertCountEqual([p.stem for p in centrals], [
            "choc_diamond_central_left", "choc_diamond_central_right",
            "corneish_zen_left", "diamond_central_left", "dilemma_central_left",
            "prisma_central_left", "rommana_central_left",
        ])
        for central in centrals:
            with self.subTest(target=central.stem):
                options = battery_options(central)
                if central.parent == ZEN:
                    options = battery_options(ZEN / "corneish_zen.conf") | options
                self.assertEqual(options.get(FETCH), "y")
                self.assertEqual(options.get(PROXY), "y")
                self.assertNotEqual(options.get(REPORTING), "n")
                self.assertNotEqual(options.get(BAS), "n")

    def test_peripherals_keep_zmk_battery_defaults(self):
        peripherals = sorted(KEYBOARDS.glob("**/*_peripheral_*.conf"))
        peripherals += sorted((KEYBOARDS / "lowprokb.ca").glob("*/corneish_zen_right.conf"))
        peripherals.append(KEYBOARDS / "lowprokb.ca/corneish-zen-with-dongle/corneish_zen_left.conf")
        # The standalone right half uses only the shared Zen configuration.
        peripherals.append(ZEN / "corneish_zen.conf")
        for peripheral in peripherals:
            with self.subTest(target=peripheral):
                options = battery_options(peripheral)
                base = peripheral.with_name("corneish_zen.conf")
                if peripheral.stem.startswith("corneish_zen_"):
                    options = battery_options(base) | options
                self.assertNotEqual(options.get(FETCH), "y")
                self.assertNotEqual(options.get(PROXY), "y")
                self.assertNotEqual(options.get(REPORTING), "n")
                self.assertNotEqual(options.get(BAS), "n")

    def test_native_receivers_preserve_their_battery_options(self):
        fetch = {FETCH: "y"}
        proxy = {FETCH: "y", PROXY: "y"}
        no_bas = {FETCH: "y", BAS: "n"}
        expected = {
            "choc_diamond_central_dongle": no_bas,
            "corneish_zen_dongle": proxy,
            "diamond_central_dongle": no_bas,
            "dilemma_central_dongle": {**proxy, REPORTING: "n", BAS: "n"},
            "prisma_central_dongle": proxy,
            "prisma_central_dongle_oled": proxy,
            "rommana_central_dongle": no_bas,
        }
        actual = {
            path.stem: battery_options(path)
            for path in KEYBOARDS.glob("**/*dongle*.conf")
        }
        # ZMK loads the shared configuration after the native receiver shield.
        shared = ZEN.with_name("corneish-zen-with-dongle") / "corneish_zen.conf"
        actual["corneish_zen_dongle"] |= battery_options(shared)
        self.assertEqual(actual, expected)
