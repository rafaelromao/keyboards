"""Prisma's renamed shields must select their Kconfig and local includes."""
from pathlib import Path
import re
import unittest


SHIELD = Path(__file__).resolve().parents[1] / "keyboards/rafaelromao/prisma/boards/shields/prisma"


class PrismaShieldTest(unittest.TestCase):
    def test_each_overlay_selects_its_own_kconfig(self):
        definitions = (SHIELD / "Kconfig.shield").read_text()
        defaults = (SHIELD / "Kconfig.defconfig").read_text()
        overlays = sorted(SHIELD.glob("*.overlay"))
        self.assertEqual(len(overlays), 8)
        for overlay in overlays:
            symbol = "SHIELD_" + overlay.stem.upper()
            with self.subTest(shield=overlay.stem):
                self.assertIn(f"config {symbol}\n    def_bool $(shields_list_contains,{overlay.stem})", definitions)
                self.assertIn(symbol, defaults)

    def test_all_local_includes_exist_and_old_name_is_gone(self):
        for path in SHIELD.iterdir():
            if not path.is_file():
                continue
            text = path.read_text()
            with self.subTest(file=path.name):
                self.assertNotIn("slim_diamond", text.lower())
                self.assertNotIn("Slim Diamond", text)
                for include in re.findall(r'^#include "([^"]+)"', text, re.M):
                    self.assertTrue((path.parent / include).is_file(), include)

    def test_only_left_and_dongle_can_be_central(self):
        for conf in SHIELD.glob("*.conf"):
            expected = "y" if conf.stem in ("prisma_central_left", "prisma_central_dongle") else "n"
            self.assertIn(f"CONFIG_ZMK_SPLIT_ROLE_CENTRAL={expected}", conf.read_text(), conf.name)
        for role, count in (("left", 2), ("dongle", 3)):
            text = (SHIELD / f"prisma_central_{role}.conf").read_text()
            self.assertIn(f"CONFIG_ZMK_SPLIT_BLE_CENTRAL_PERIPHERALS={count}", text)
            self.assertIn(f"CONFIG_BT_MAX_CONN={count + 5}", text)
            self.assertIn(f"CONFIG_BT_MAX_PAIRED={count + 5}", text)

    def test_only_centrals_receive_sensor_events(self):
        for role in ("left", "dongle"):
            overlay = (SHIELD / f"prisma_central_{role}.overlay").read_text()
            self.assertIn('"prisma_pointing_central.dtsi"', overlay)
        central = (SHIELD / "prisma_pointing_central.dtsi").read_text()
        for sensor, device, reg in (("trackball", "trackball", 0), ("trackpad", "glidepoint", 1)):
            self.assertIn(f"{sensor}@{reg}", central)
            self.assertIn(f"device = <&prisma_{sensor}_split>;", central)
            for suffix in ("", "_xiao"):
                overlay = (SHIELD / f"prisma_peripheral_{sensor}{suffix}.overlay").read_text()
                self.assertIn(f"{sensor}@{reg}", overlay)
                self.assertIn(f"reg = <{reg}>;", overlay)
                self.assertIn(f"device = <&{device}>;", overlay)
                self.assertNotIn('"zmk,input-listener"', overlay)
                self.assertIn("col-offset = <24>", overlay)
                self.assertIn("zmk,matrix_transform = &default_transform;", overlay)

    def test_module_keys_fill_only_unused_mouse_positions(self):
        transform = (SHIELD / "prisma_transform.dtsi").read_text()
        self.assertIn("columns = <26>", transform)
        mapping = re.search(r"map = <(.*?)>;", transform, re.S)[1]
        positions = [(int(row), int(col)) for row, col in re.findall(r"RC\((\d+),(\d+)\)", mapping)]
        self.assertEqual(len(positions), 36)
        self.assertEqual(len(set(positions)), 36)
        self.assertEqual(positions[30], (0, 25))
        self.assertEqual(positions[35], (0, 24))
        self.assertEqual({col for row, col in positions if row == 0}, set(range(26)))

    def test_build_entry_points_cover_the_pointing_modules(self):
        from test_dongle import DongleTests
        builds = DongleTests().builds
        self.assertEqual([b[:2] for b in builds("prisma-dongle")], [
            ["rafaelromao/prisma", "cd"], ["rafaelromao/prisma", "pl"],
            ["rafaelromao/prisma", "pr"],
        ])
        for sensor in ("trackball", "trackpad"):
            args = builds(f"prisma-{sensor}")
            self.assertEqual([b[:4] for b in args], [
                ["rafaelromao/prisma", f"prisma_peripheral_{sensor}", "-b", "nice_nano//zmk"],
                ["rafaelromao/prisma", f"prisma_peripheral_{sensor}_xiao", "-b", "xiao_ble//zmk"],
            ])
        self.assertEqual(len(builds("prisma", "-c")), 8)


if __name__ == "__main__":
    unittest.main()
