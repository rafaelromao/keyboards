"""The alternate repeat benchmark (scripts/alt-repeat-benchmark) stays honest.

These checks need neither LayerBench, the network nor the corpora: they compare the
benchmark's inputs with the firmware, and its committed results with the document.
"""

import re
import subprocess
import sys
import unittest

from native_keymap import ROOT
from test_alt_repeat import CASTER_RULES

BENCH = ROOT / "scripts/alt-repeat-benchmark"
SOURCE = (BENCH / "benchmark.test.ts").read_text()
CASTER_DTSI = (ROOT / "zmk/definitions/layouts/caster.dtsi").read_text()
DOC = (ROOT / "docs/magic-caster-alt-repeat-benchmark.md").read_text()

ACCENTS = {"til": {"a": "ã", "o": "õ"}, "acu": {"a": "á", "e": "é", "i": "í", "o": "ó", "u": "ú"}, "cir": {"a": "â", "e": "ê", "o": "ô"}}
# The issue's matrix: which rules each candidate has.
MATRIX = {
    "conservative": ["A_H", "Y_C", "I_APOS"],
    "balanced": ["A_H", "Y_C", "I_APOS", "R_L", "H_R"],
    "aggressive": ["A_H", "Y_C", "I_APOS", "R_L", "H_R", "L_H", "G_S"],
}


def letter(binding):
    """The letter a Caster binding types, as the benchmark names it."""
    words = binding.split()
    name = words[0]
    if name == "&ht_magic":
        return "H*"
    if name == "&reversed_magic":
        return "V*"
    if name in ("&th_comma", "&th_dot"):
        return "," if name == "&th_comma" else "."
    if name == "&mc_qu":
        return "qu"
    if name == "&mc_ced":
        return "ç"
    if name == "&none" or name == "&trans":
        return None
    accent = re.fullmatch(r"&ac_([aeiou])(til|acu|cir)", name)
    if accent:
        return ACCENTS[accent.group(2)][accent.group(1)]
    last = re.sub(r"^RS\((\w)\)$", r"\1", words[-1])
    return last.lower() if len(last) == 1 else None


def rows(prefix):
    out = []
    for n in (1, 2, 3):
        text = re.search(rf"^#define LAYOUT_{prefix}_ROW_{n} (.+)$", CASTER_DTSI, re.M)[1]
        out.append([letter(b.strip()) for b in re.findall(r"&[^&]+", text)])
    return out


def typed_table(ts_name):
    body = re.search(rf"export const {ts_name}: Record<string, string> = \{{(.*?)\}};", SOURCE, re.S)[1]
    return dict(re.findall(r"(\w+): '([^']+)'", body))


def positions(layout_rows):
    """Position ids (LTR ... RBR) to letters for the three rows of ten, letters only."""
    names = [["LTR", "LTM", "LTI"], ["LHP", "LHR", "LHM", "LHI"], ["LBR", "LBM", "LBI"]]
    right = [["RTI", "RTM", "RTR"], ["RHI", "RHM", "RHR", "RHP"], ["RBI", "RBM", "RBR"]]
    columns = [(1, 6), (0, 6), (1, 6)]
    table = {}
    for row, (left_start, right_start) in enumerate(columns):
        for i, pid in enumerate(names[row]):
            table[pid] = layout_rows[row][left_start + i]
        for i, pid in enumerate(right[row]):
            table[pid] = layout_rows[row][right_start + i]
    return {pid: ch for pid, ch in table.items() if ch}


class BenchmarkInputTests(unittest.TestCase):
    def test_caster_alpha1_letters_equal_the_firmware_tables(self):
        self.assertEqual(typed_table("CASTER_ALPHA1"), positions(rows("ALPHA1")))

    def test_caster_alpha2_letters_equal_the_firmware_tables(self):
        self.assertEqual(typed_table("CASTER_ALPHA2"), positions(rows("ALPHA2")))

    def test_the_rule_matrix_is_the_issues(self):
        sets = {}
        for name in ("CONSERVATIVE", "BALANCED", "AGGRESSIVE"):
            body = re.search(rf"const {name} = \[(.*?)\];", SOURCE)[1]
            sets[name.lower()] = [x for part in body.split(",") for x in (sets[part.strip()[3:].lower()] if part.strip().startswith("...") else [part.strip().strip("'")])]
        self.assertEqual(sets, MATRIX)

    def test_each_matrix_rule_pairs_the_issues_letters(self):
        pairs = {"A_H": ("a", "h"), "Y_C": ("y", "c"), "I_APOS": ("I", "'"), "R_L": ("r", "l"), "H_R": ("h", "r"), "L_H": ("l", "h"), "G_S": ("g", "s")}
        for rule, (after, out) in pairs.items():
            with self.subTest(rule=rule):
                self.assertRegex(SOURCE, rf"{rule}: \[after\('{after}', \"?'?{re.escape(out)}\"?'?\)\]")

    def test_the_proposed_firmware_rules_are_the_conservative_set_plus_vxj(self):
        outputs = {name: (trigger, out) for name, (out, trigger) in CASTER_RULES.items()}
        self.assertEqual(outputs["a_h"], ("A", "&kp H"))
        self.assertEqual(outputs["y_c"], ("Y", "&kp C"))
        self.assertEqual(outputs["i_sqo_s"], ("LS(I)", "&mc_sqo"))
        self.assertEqual(outputs["v_os2"], ("V X J", "&sl ALPHA2"))


class BenchmarkResultsTests(unittest.TestCase):
    @staticmethod
    def report():
        return subprocess.run([sys.executable, str(BENCH / "report.py")], capture_output=True, text=True, check=True).stdout.strip()

    def test_report_renders_every_section_from_the_committed_results(self):
        report = self.report()
        for heading in (
            "Corpora and settings", "Reference check", "Layouts side by side", "under both doubled-letter assumptions",
            "Utilization and literal repeat conflicts", "Accent-specific repeat and V/X/J", "Thumb and finger load",
            "Case folded against case modelled",
        ):
            with self.subTest(section=heading):
                self.assertIn(heading, report)

    def test_results_record_how_they_were_made(self):
        import json

        data = json.loads((BENCH / "results.json").read_text())
        self.assertEqual(data["layerbench"], re.search(r'LAYERBENCH_COMMIT="(\w{40})"', (BENCH / "run.sh").read_text())[1])
        self.assertEqual(data["sample"], 100000)
        self.assertEqual({"pt", "en", "mix"}, set(data["corpora"]))
        self.assertTrue(all(len(data["corpora"][k].get("sha256") or "x" * 16) == 16 for k in ("pt", "en")))
        self.assertEqual(data["sets"]["conservative"], ["A_H", "Y_C", "I_APOS"])

    def test_the_document_holds_the_report_output(self):
        block = re.search(r"<!-- results:begin -->\n(.*?)\n<!-- results:end -->", DOC, re.S)[1].strip()
        self.assertEqual(block, self.report(), "regenerate the block with `python3 scripts/alt-repeat-benchmark/report.py --update-doc`")


if __name__ == "__main__":
    unittest.main()
