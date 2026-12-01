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
        self.assertEqual(len(overlays), 7)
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
            expected = "y" if conf.stem in ("prisma_central_left", "prisma_central_dongle", "prisma_central_dongle_oled") else "n"
            self.assertIn(f"CONFIG_ZMK_SPLIT_ROLE_CENTRAL={expected}", conf.read_text(), conf.name)
        for role, count in (("left", 2), ("dongle", 3), ("dongle_oled", 3)):
            text = (SHIELD / f"prisma_central_{role}.conf").read_text()
            self.assertIn(f"CONFIG_ZMK_SPLIT_BLE_CENTRAL_PERIPHERALS={count}", text)
            self.assertIn(f"CONFIG_BT_MAX_CONN={count + 5}", text)
            self.assertIn(f"CONFIG_BT_MAX_PAIRED={count + 5}", text)

    def test_only_centrals_receive_sensor_events(self):
        left = (SHIELD / "prisma_central_left.overlay").read_text()
        self.assertIn('"prisma_pointing_central.dtsi"', left)
        for suffix in ("", "_oled"):
            overlay = (SHIELD / f"prisma_central_dongle{suffix}.overlay").read_text()
            self.assertIn('"prisma_dongle.dtsi"', overlay)
        self.assertIn('"prisma_pointing_central.dtsi"', (SHIELD / "prisma_dongle.dtsi").read_text())
        central = (SHIELD / "prisma_pointing_central.dtsi").read_text()
        for sensor, device, reg in (("trackball", "trackball", 0), ("trackpad", "glidepoint", 1)):
            self.assertIn(f"{sensor}@{reg}", central)
            self.assertIn(f"device = <&prisma_{sensor}_split>;", central)
            overlay = (SHIELD / f"prisma_peripheral_{sensor}.overlay").read_text()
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

    def test_standalone_shields_share_hardware_but_not_split_roles(self):
        standalone = SHIELD.parent / "prisma_standalone"
        definitions = (standalone / "Kconfig.shield").read_text()
        defaults = (standalone / "Kconfig.defconfig").read_text()
        self.assertEqual(len(list(standalone.glob("*.overlay"))), 2)
        for sensor, device, scale in (("trackball", "trackball", 12), ("trackpad", "glidepoint", 8)):
            variant = sensor
            name = f"prisma_standalone_{variant}"
            overlay = (standalone / f"{name}.overlay").read_text()
            conf = (standalone / f"{name}.conf").read_text()
            split = (SHIELD / f"prisma_peripheral_{variant}.overlay").read_text()
            split_conf = (SHIELD / f"prisma_peripheral_{variant}.conf").read_text()
            hardware = f"prisma_{variant}_hardware.dtsi"
            self.assertIn(f'#include "../prisma/{hardware}"', overlay)
            self.assertIn(f'#include "{hardware}"', split)
            hw = (SHIELD / hardware).read_text()
            self.assertIn('compatible = "zmk,kscan-gpio-direct"', hw)
            self.assertNotIn("zmk,input-split", hw)
            self.assertNotIn("zmk,input-listener", hw)
            self.assertNotIn("zmk,matrix_transform", hw)
            self.assertIn('compatible = "zmk,input-listener"', overlay)
            self.assertIn(f"device = <&{device}>;", overlay)
            self.assertIn(f"&zip_scroll_scaler 1 {scale}", overlay)
            self.assertIn("layers = <1>;", overlay)
            self.assertNotIn("zmk,input-split", overlay)
            self.assertNotIn("prisma_transform", overlay)
            settings = lambda text: {line for line in text.splitlines() if line.startswith("CONFIG_")}
            self.assertEqual(
                settings(conf),
                settings(split_conf.replace("CONFIG_ZMK_SPLIT_ROLE_CENTRAL=n", "CONFIG_ZMK_SPLIT=n"))
                | {"CONFIG_BT_DEVICE_NAME_MAX=17"},
            )
            symbol = "SHIELD_" + name.upper()
            self.assertIn(f"config {symbol}\\n    def_bool $(shields_list_contains,{name})".replace("\\n", "\n"), definitions)
            self.assertIn(symbol, defaults)
        keymap = (standalone / "prisma_standalone.keymap").read_text()
        for binding in ("&mkp LCLK &scroll_or_right 1 RCLK", "&mo>, <&mkp", "key-positions = <0 1>", "&mkp MCLK"):
            self.assertIn(binding, keymap)

    def test_standalone_ble_names_fit_buffer_and_advertising(self):
        standalone = SHIELD.parent / "prisma_standalone"
        defaults = (standalone / "Kconfig.defconfig").read_text()
        for sensor in ("trackball", "trackpad"):
            with self.subTest(sensor=sensor):
                name = f"Prisma {sensor.capitalize()}"
                self.assertIn(f'default "{name}"', defaults)
                conf = (standalone / f"prisma_standalone_{sensor}.conf").read_text()
                limit = int(re.search(r"^CONFIG_BT_DEVICE_NAME_MAX=(\d+)$", conf, re.M)[1])
                self.assertLess(len(name.encode("utf-8")), limit)
                # Appearance (4), flags (3), HID/BAS UUIDs (6), name header (2).
                self.assertLessEqual(15 + len(name.encode("utf-8")), 31)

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
            ])
            standalone_args = builds(f"prisma-{sensor}-standalone")
            self.assertEqual([b[:4] for b in standalone_args], [
                ["rafaelromao/prisma", f"prisma_standalone_{sensor}", "-b", "nice_nano//zmk"],
            ])
            if sensor == "trackball":
                for b in args + standalone_args:
                    self.assertIn("badjeff/zmk-pmw3610-driver:44b4a76b74d293a93cec4ccb7e04cb8d29c10f93", b)
        complete = builds("prisma", "-c")
        self.assertEqual(len(complete), 9)
        self.assertEqual([b[:4] for b in complete[:3]], [
            ["rafaelromao/prisma", "cl", "-b", "xiao_ble//zmk"],
            ["rafaelromao/prisma", "pr", "-b", "xiao_ble//zmk"],
            ["rafaelromao/prisma", "pl", "-b", "xiao_ble//zmk"],
        ])
        headless = ["rafaelromao/prisma", "cd", "-b", "xiao_ble//zmk"]
        oled = ["rafaelromao/prisma", "prisma_central_dongle_oled", "-b", "xiao_ble//zmk"]
        self.assertEqual(complete[3], headless)
        self.assertEqual(builds("prisma-dongle")[0], headless)
        self.assertEqual(complete[4], oled)
        self.assertEqual(builds("prisma-dongle-oled"), [oled])

    def test_xiao_dongles_preserve_topology_and_display_isolation(self):
        common = (SHIELD / "prisma_dongle.dtsi").read_text()
        self.assertIn('"prisma_transform.dtsi"', common)
        self.assertIn('"prisma_pointing_central.dtsi"', common)
        self.assertIn('"zmk,kscan-mock"', common)
        self.assertNotIn("zephyr,display", common)
        for variant in ("headless", "oled"):
            name = "prisma_central_dongle" if variant == "headless" else "prisma_central_dongle_oled"
            overlay = (SHIELD / f"{name}.overlay").read_text()
            conf = (SHIELD / f"{name}.conf").read_text()
            self.assertIn('"prisma_dongle.dtsi"', overlay)
            if variant == "oled":
                self.assertIn('"prisma.keymap"', (SHIELD / f"{name}.keymap").read_text())
            else:
                self.assertTrue((SHIELD / "prisma.keymap").is_file())
            self.assertIn("CONFIG_ZMK_POINTING=y", conf)
            self.assertIn("CONFIG_ZMK_USB=y", conf)
            self.assertIn("CONFIG_ZMK_BLE=y", conf)
            self.assertNotIn("CONFIG_ZMK_DONGLE_DISPLAY_", conf)
            if variant == "headless":
                self.assertIn("CONFIG_ZMK_DISPLAY=n", conf)
                self.assertNotIn("zephyr,display", overlay)
                self.assertNotIn("ssd1306", overlay)
            else:
                self.assertIn("CONFIG_ZMK_DISPLAY=y", conf)
                self.assertIn("CONFIG_ZMK_DISPLAY_STATUS_SCREEN_BUILT_IN=y", conf)
                self.assertIn("height = <32>", overlay)
                self.assertIn("NRF_PSEL(TWIM_SDA, 0, 5)", overlay)
                self.assertIn("NRF_PSEL(TWIM_SCL, 0, 4)", overlay)
        self.assertFalse(list(SHIELD.glob("prisma_central_track*")))
        self.assertFalse(list(SHIELD.glob("prisma_central_dongle_headless*")))
        for path in (SHIELD / "Kconfig.shield", SHIELD / "Kconfig.defconfig"):
            self.assertNotIn("DONGLE_HEADLESS", path.read_text())

    def test_no_xiao_pointing_module_variants(self):
        for directory in (SHIELD, SHIELD.parent / "prisma_standalone"):
            self.assertFalse(list(directory.glob("*_xiao*")))
            for path in (directory / "Kconfig.shield", directory / "Kconfig.defconfig"):
                self.assertNotRegex(path.read_text(), r"(?i)(trackball|trackpad)_xiao")


if __name__ == "__main__":
    unittest.main()
