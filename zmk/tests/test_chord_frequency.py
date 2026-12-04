"""The chord overlap report (scripts/chord-frequency, docs/magic-caster-chords.md) stays honest.

Needs neither the corpora nor the network: it compares the report's key pairs with the
firmware's tables and the committed results with the document.
"""

import importlib.util
import json
import re
import unittest

from native_keymap import ROOT, layers

SCRIPT = ROOT / "scripts/chord-frequency/report.py"
DOC = (ROOT / "docs/magic-caster-chords.md").read_text()
SPEC = importlib.util.spec_from_file_location("chord_report", SCRIPT)
REPORT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REPORT)
RESULTS = json.loads((ROOT / "scripts/chord-frequency/results.json").read_text())

# The mask of each chord, by the letter the report names it with: Caster's output letter, Romak's.
MASKS = {
    "caster": {"x": (2, 3), "j": (12, 13), "v": (22, 23), "q": (6, 7), "k": (16, 17), "z": (26, 27), "w": (11, 12), "y": (17, 18)},
    "romak": {"k": (2, 3), "w": (12, 13), "v": (22, 23), "q": (11, 12), "x": (6, 7), "z": (16, 17), "j": (26, 27), "y": (17, 18)},
}


def typed(binding):
    """The character a base-layer binding types, as the report spells it."""
    words = binding.split()
    if words[0] == "&ht_magic":
        return "h"
    if words[0] == "&th_comma":
        return ","
    return words[-1].lower()


class ChordFrequencyTests(unittest.TestCase):
    def test_the_report_names_the_keys_each_chord_presses(self):
        for layout, masks in MASKS.items():
            base = next(bindings for name, _, bindings in layers(layout) if name == "default_layer")
            for letter, positions in masks.items():
                with self.subTest(layout=layout, chord=letter):
                    pair = "".join(typed(base[position].strip()) for position in positions)
                    self.assertEqual(REPORT.LAYOUTS[layout][letter], pair)

    def test_the_report_covers_all_eight_chords_of_both_layouts(self):
        for layout in ("caster", "romak"):
            self.assertEqual(sorted(RESULTS["layouts"][layout]), sorted("xjvqkzwy"))

    def test_the_document_carries_the_committed_results(self):
        block = re.search(r"<!-- chord-frequency:begin -->\n(.*?)\n<!-- chord-frequency:end -->", DOC, re.S)
        self.assertIsNotNone(block)
        self.assertEqual(block[1], REPORT.table(RESULTS))

    def test_the_results_name_their_corpora_by_hash(self):
        for key in ("pt", "en"):
            self.assertRegex(RESULTS["corpora"][key]["sha256"], r"^[0-9a-f]{64}$")

    def test_the_document_proposes_and_changes_nothing(self):
        self.assertIn("Status: report only", DOC)
        self.assertIn("COMBO_TERM", DOC)
        timings = (ROOT / "zmk/definitions/config.dtsi").read_text()
        self.assertIn("#define COMBO_TERM 30", timings)


if __name__ == "__main__":
    unittest.main()
