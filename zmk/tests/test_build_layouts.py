"""Build-time layout selection and path isolation contracts."""

import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
HELPER = ROOT / "scripts/layout.sh"


def run_helper(script):
    return subprocess.run(
        ["bash", "-c", f"source {HELPER}; {script}"],
        text=True,
        capture_output=True,
    )


class LayoutHelperTests(unittest.TestCase):
    def test_romak_is_the_supported_default(self):
        result = run_helper("layout_validate romak")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_caster_is_rejected_as_unimplemented(self):
        result = run_helper("layout_validate caster")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("caster", result.stderr)
        self.assertIn("not implemented", result.stderr)
        self.assertIn("romak", result.stderr)

    def test_unknown_layout_is_rejected(self):
        result = run_helper("layout_validate qwerty")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unknown layout", result.stderr)
        self.assertIn("qwerty", result.stderr)

    def test_missing_layout_is_rejected(self):
        result = run_helper("layout_validate")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Missing layout value", result.stderr)

    def test_romak_has_no_path_suffix(self):
        result = run_helper("layout_suffix romak")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_non_default_layout_has_an_isolated_path_suffix(self):
        result = run_helper("layout_suffix caster")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "-caster")


if __name__ == "__main__":
    unittest.main()
