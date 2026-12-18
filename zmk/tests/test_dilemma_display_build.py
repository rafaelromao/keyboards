"""Regression tests for the Dilemma display build entry points."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SHIELD = ROOT / "zmk/keyboards/bastardkb/dilemma/boards/shields/dilemma"


class DilemmaDisplayBuildTests(unittest.TestCase):
    def builds(self, *args):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "scripts").mkdir()
            shutil.copy(ROOT / "scripts/b.sh", root / "scripts/b.sh")
            stub = root / "scripts/zmk.sh"
            stub.write_text("#!/usr/bin/env python3\nimport json, sys\nprint('BUILD ' + json.dumps(sys.argv[1:]))\n")
            stub.chmod(0o755)
            output = subprocess.check_output(
                ["bash", "scripts/b.sh", *args], cwd=root, text=True,
                env={**os.environ, "ZMK_DONGLE_DISPLAY_MODULE": "/display-module"},
            )
            return [json.loads(line[6:]) for line in output.splitlines() if line.startswith("BUILD ")]

    def test_peripheral_override_uses_fork_and_display_shield(self):
        build, = self.builds("m", "-s", "pl")
        self.assertEqual(build[:2], ["bastardkb/dilemma", "cl"])
        self.assertIn("dongle_display", build)
        self.assertIn("/display-module", build)
        self.assertEqual(build[-2:], ["-s", "pl"])

    def test_complete_build_covers_all_roles_with_relay(self):
        builds = self.builds("m", "-c")
        self.assertEqual([build[1] for build in builds], ["cl", "pr", "pl", "cd"])
        self.assertIn("dongle_display", builds[2])
        self.assertIn("dongle_display_relay", builds[3])
        self.assertIn("/display-module", builds[2])
        self.assertIn("/display-module", builds[3])

    def test_layer_enabled_on_display_peripheral_not_on_headless_central(self):
        left = (SHIELD / "dilemma_peripheral_left.conf").read_text()
        central = (SHIELD / "dilemma_central_dongle.conf").read_text()
        for setting in ("CONFIG_ZMK_DISPLAY=y", "CONFIG_ZMK_DONGLE_DISPLAY_LAYER=y",
                        "CONFIG_ZMK_DONGLE_DISPLAY_STATUS_SYNC=y",
                        "CONFIG_ZMK_DONGLE_DISPLAY_BONGO_CAT=n",
                        "CONFIG_ZMK_DONGLE_DISPLAY_MODIFIERS=n"):
            self.assertIn(setting, left)
        for setting in ("CONFIG_ZMK_DISPLAY=n", "CONFIG_ZMK_BATTERY=n",
                        "CONFIG_ZMK_DONGLE_DISPLAY_STATUS_SYNC=y"):
            self.assertIn(setting, central)

    def settings(self, role):
        lines = (SHIELD / f"dilemma_{role}.conf").read_text().splitlines()
        return dict(line.split("=", 1) for line in lines if line.startswith("CONFIG_"))

    def test_both_left_oleds_are_set_up_to_look_the_same(self):
        central, peripheral = self.settings("central_left"), self.settings("peripheral_left")
        # Where the status comes from differs by role, not what is drawn: the
        # central reads its own battery and state, the peripheral is sent both.
        # The stack size is one the peripheral's file spells out and the central
        # gets by default; validate-displays.sh checks the generated values match.
        role_owned = {
            "CONFIG_ZMK_DONGLE_DISPLAY_DONGLE_BATTERY",
            "CONFIG_ZMK_DONGLE_DISPLAY_STATUS_SYNC",
            "CONFIG_ZMK_DISPLAY_DEDICATED_THREAD_STACK_SIZE",
        }
        display = {name for name in central.keys() | peripheral.keys()
                   if name.startswith(("CONFIG_ZMK_DISPLAY", "CONFIG_ZMK_DONGLE_DISPLAY", "CONFIG_LV_"))}
        for name in sorted(display - role_owned):
            self.assertEqual(central.get(name), peripheral.get(name), name)
        for widget, value in (("LAYER", "y"), ("MAC_MODIFIERS", "y"), ("MODIFIERS", "n"), ("BONGO_CAT", "n")):
            self.assertEqual(central[f"CONFIG_ZMK_DONGLE_DISPLAY_{widget}"], value, widget)
        # Both screens blank after the same idle time.
        self.assertEqual(central["CONFIG_ZMK_IDLE_TIMEOUT"], "60000")
        self.assertEqual(peripheral["CONFIG_ZMK_IDLE_TIMEOUT"], "60000")

    def test_left_roles_keep_their_own_power_and_split_policy(self):
        central, peripheral = self.settings("central_left"), self.settings("peripheral_left")
        # The central holds the layer state, so it never deep sleeps; its first
        # battery row is its own battery, the second the right half's.
        self.assertEqual(central["CONFIG_ZMK_SLEEP"], "n")
        self.assertEqual(central["CONFIG_ZMK_DONGLE_DISPLAY_DONGLE_BATTERY"], "y")
        self.assertEqual(central["CONFIG_ZMK_SPLIT_BLE_CENTRAL_PERIPHERALS"], "1")
        self.assertNotIn("CONFIG_ZMK_DONGLE_DISPLAY_STATUS_SYNC", central)
        self.assertEqual(peripheral["CONFIG_ZMK_SLEEP"], "y")
        self.assertEqual(peripheral["CONFIG_ZMK_DONGLE_DISPLAY_STATUS_SYNC"], "y")
        self.assertNotIn("CONFIG_ZMK_DONGLE_DISPLAY_DONGLE_BATTERY", peripheral)


if __name__ == "__main__":
    unittest.main()
