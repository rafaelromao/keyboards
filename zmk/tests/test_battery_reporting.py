"""Battery forwarding is enabled on standalone split centrals."""

from pathlib import Path
import unittest


KEYBOARDS = Path(__file__).resolve().parents[1] / "keyboards"
FETCH = "CONFIG_ZMK_SPLIT_BLE_CENTRAL_BATTERY_LEVEL_FETCHING"
PROXY = "CONFIG_ZMK_SPLIT_BLE_CENTRAL_BATTERY_LEVEL_PROXY"


class BatteryReportingTest(unittest.TestCase):
    def test_standalone_split_centrals_forward_batteries(self):
        centrals = sorted(KEYBOARDS.glob("**/*_central_left.conf"))
        centrals += sorted(KEYBOARDS.glob("**/*_central_right.conf"))
        centrals.append(KEYBOARDS / "lowprokb.ca/corneish-zen/corneish_zen_left.conf")
        self.assertCountEqual([p.stem for p in centrals], [
            "choc_diamond_central_left", "choc_diamond_central_right",
            "corneish_zen_left", "diamond_central_left", "dilemma_central_left",
            "prisma_central_left", "rommana_central_left",
        ])
        for central in centrals:
            with self.subTest(target=central.stem):
                lines = central.read_text().splitlines()
                self.assertIn(f"{FETCH}=y", lines)
                self.assertIn(f"{PROXY}=y", lines)

    def test_peripherals_keep_zmk_battery_defaults(self):
        peripherals = sorted(KEYBOARDS.glob("**/*_peripheral_*.conf"))
        peripherals += sorted((KEYBOARDS / "lowprokb.ca").glob("*/corneish_zen_right.conf"))
        peripherals.append(KEYBOARDS / "lowprokb.ca/corneish-zen-with-dongle/corneish_zen_left.conf")
        for peripheral in peripherals:
            with self.subTest(target=peripheral):
                lines = peripheral.read_text().splitlines()
                self.assertNotIn(f"{FETCH}=y", lines)
                self.assertNotIn(f"{PROXY}=y", lines)
                self.assertNotIn("CONFIG_ZMK_BATTERY_REPORTING=n", lines)
                self.assertNotIn("CONFIG_BT_BAS=n", lines)
