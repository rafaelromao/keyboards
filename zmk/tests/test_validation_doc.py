"""The two-layout validation report (docs/magic-caster-validation.md) cannot silently omit a target.

It is compared with the build entry points, not with any firmware output.
"""

import re
import unittest

from native_keymap import ROOT

DOC = (ROOT / "docs/magic-caster-validation.md").read_text()
BUILD = (ROOT / "scripts/b.sh").read_text()


def keyboards():
    """Every keyboard name `b.sh --help` offers."""
    match = re.search(r"Available keyboards: ([^\"]+)\"", BUILD)
    assert match, "scripts/b.sh no longer prints an 'Available keyboards: ...' help line"
    return [name.strip() for name in match[1].split(",") if name.strip() != "all"]


class ValidationDocTests(unittest.TestCase):
    def test_every_build_target_has_a_row_for_both_layouts(self):
        names = keyboards()
        self.assertIn("prisma", names)  # the list was parsed
        for name in names:
            with self.subTest(keyboard=name):
                self.assertRegex(DOC, rf"(?m)^\| `{re.escape(name)}` \|")

    def test_every_row_reports_both_layouts_with_a_status(self):
        for row in re.findall(r"(?m)^\| `[\w-]+` \|.*$", DOC):
            with self.subTest(row=row[:40]):
                cells = [cell.strip() for cell in row.strip("|").split("|")]
                self.assertGreaterEqual(len(cells), 4, row)
                for status in cells[-2:]:
                    self.assertRegex(status, r"^(built|not run)\b", row)

    def test_the_doc_separates_simulation_from_hardware_and_lists_manual_checks(self):
        for heading in ("## Not verified", "## Manual checklist"):
            self.assertIn(heading, DOC)
        self.assertIn("physical keyboard", DOC)
        self.assertIn("HUD", DOC)


if __name__ == "__main__":
    unittest.main()
