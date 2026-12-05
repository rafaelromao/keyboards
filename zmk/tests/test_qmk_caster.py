"""The QMK Magic Caster tables, read against the ZMK ones and the QMK combos.

Both layouts are plain text, so this runs without a toolchain. It checks what
the QMK host tests cannot: that the QMK letters and home-row modifiers are the
ones caster.dtsi has, and that the QMK combo table only names positions whose
keycodes are unique (QMK matches combos by keycode, not by position).
"""

import re
import unittest

from native_keymap import ROOT

QMK = ROOT / "qmk/users/rafaelromao"
CASTER_H = (QMK / "definitions/layouts/caster.h").read_text()
ROMAK_H = (QMK / "definitions/layouts/romak.h").read_text()
COMBOS_C = (QMK / "features/combos.c").read_text()
CASTER_DTSI = (ROOT / "zmk/definitions/layouts/caster.dtsi").read_text()

# The ZMK modifier names, as QMK spells them on a mod-tap.
MODS = {"LCTL": "LCTL_T", "LALT": "LALT_T", "LSFT": "LSFT_T", "LGUI": "LGUI_T", "LS(LGUI)": "LSG_T"}


def defines(text):
    return dict(re.findall(r"^#define (\w+)[ \t]+(.+?)\s*(?://.*)?$", text, re.M))


def expand(value, table):
    """Replace every defined name in `value` until none is left."""
    for _ in range(8):
        new = re.sub(r"\b\w+\b", lambda m: table.get(m.group(0), m.group(0)), value)
        if new == value:
            break
        value = new
    return value


def split_top_level(text):
    """Split on the commas outside parentheses (LT(_SHORTS, KC_C) is one cell)."""
    cells, depth, current = [], 0, ""
    for char in text:
        depth += char == "("
        depth -= char == ")"
        if char == "," and depth == 0:
            cells.append(current.strip())
            current = ""
        else:
            current += char
    return cells + [current.strip()]


def qmk_row(layout_h, name):
    table = defines(layout_h)
    return split_top_level(expand(table[name], table))


def zmk_row(name):
    text = defines(CASTER_DTSI)[name]
    return [b.strip() for b in re.findall(r"&[^&]+", text)]


def zmk_key(binding):
    """(modifier, letter) of a ZMK binding, or None when it is not a letter key."""
    m = re.fullmatch(r"&kp ([A-Z])", binding)
    if m:
        return ("", m.group(1))
    m = re.fullmatch(r"&mt (LS\(LGUI\)|\w+) ([A-Z])", binding)
    if m:
        return (MODS[m.group(1)], m.group(2))
    m = re.fullmatch(r"&lt SHORTS ([A-Z])", binding)
    if m:
        return ("LT", m.group(1))
    return None


def qmk_key(cell):
    m = re.fullmatch(r"KC_([A-Z])", cell)
    if m:
        return ("", m.group(1))
    m = re.fullmatch(r"(\w+_T)\(KC_([A-Z])\)", cell)
    if m:
        return (m.group(1), m.group(2))
    # LT(0, I) is the bottom-right I: a stand-in whose Shortcuts hold taphold.c
    # intercepts, so that no combo key repeats the home-row I.
    m = re.fullmatch(r"LT\((?:_SHORTS|0), KC_([A-Z])\)", cell)
    if m:
        return ("LT", m.group(1))
    return None


class CasterLettersTests(unittest.TestCase):
    def rows(self, zmk_names, qmk_names):
        zmk = [b for name in zmk_names for b in zmk_row(name)]
        qmk = [c for name in qmk_names for c in qmk_row(CASTER_H, name)]
        self.assertEqual(len(zmk), len(qmk))
        return zip(zmk, qmk)

    def test_alpha1_letters_and_home_row_modifiers_are_the_zmk_ones(self):
        zmk = ["LAYOUT_ALPHA1_ROW_1", "LAYOUT_ALPHA1_ROW_2", "LAYOUT_ALPHA1_ROW_3"]
        # QMK blocks are left then right per row: L1 R1 L2 R2 L3 R3
        qmk = ["ALPHA1_L1", "ALPHA1_R1", "ALPHA1_L2", "ALPHA1_R2", "ALPHA1_L3", "ALPHA1_R3"]
        pairs = [(z, q) for z, q in self.rows(zmk, qmk) if zmk_key(z)]
        self.assertGreaterEqual(len(pairs), 25)
        for z, q in pairs:
            with self.subTest(zmk=z, qmk=q):
                self.assertEqual(zmk_key(z), qmk_key(q))

    def test_alpha2_letters_are_the_zmk_ones(self):
        zmk = ["LAYOUT_ALPHA2_ROW_1", "LAYOUT_ALPHA2_ROW_2", "LAYOUT_ALPHA2_ROW_3"]
        qmk = ["ALPHA2_L1", "ALPHA2_R1", "ALPHA2_L2", "ALPHA2_R2", "ALPHA2_L3", "ALPHA2_R3"]
        pairs = [(z, q) for z, q in self.rows(zmk, qmk) if zmk_key(z)]
        self.assertGreaterEqual(len(pairs), 8)
        for z, q in pairs:
            with self.subTest(zmk=z, qmk=q):
                self.assertEqual(zmk_key(z), qmk_key(q))

    def test_the_eight_chord_letters_are_the_zmk_ones(self):
        zmk = defines(CASTER_DTSI)
        qmk = defines(CASTER_H)
        for mask in "KWVQXZJY":
            z = zmk[f"LAYOUT_COMBO_{mask}_OUTPUT"]
            q = qmk[f"LAYOUT_COMBO_{mask}_OUTPUT"]
            with self.subTest(mask=mask):
                zl = re.fullmatch(r"&kp ([A-Z])", z)
                if zl:
                    self.assertEqual(q, f"KC_{zl.group(1)}")
                else:
                    # ht_j, ht_k, ht_w_ca, ht_y: the letter is in the behavior name
                    name = re.match(r"&ht_(\w+) 0 0", z).group(1)[0].upper()
                    self.assertRegex(q, rf"\(KC_{name}\)$")
                    held = {"J": "LSA_T", "K": "LSA_T", "W": "LCA_T", "Y": "LCA_T"}[name]
                    self.assertTrue(q.startswith(held), q)


class ComboPositionsTests(unittest.TestCase):
    """QMK combos match by keycode: the positions a combo names must be unique."""

    def combo_positions(self):
        body = COMBOS_C[COMBOS_C.index("#define COMBO_LIST") : COMBOS_C.index("// clang-format on")]
        return set(re.findall(r"\bP_[A-Z0-9]+\b", body))

    def check(self, layout_h):
        table = defines(layout_h)
        used = self.combo_positions()
        keycodes = {}
        for position in sorted(used):
            keycodes.setdefault(expand(table[position], defines(layout_h)), []).append(position)
        return {k: v for k, v in keycodes.items() if len(v) > 1}

    def test_every_combo_position_has_its_own_keycode_on_romak(self):
        self.assertEqual(self.check(ROMAK_H), {})

    def test_every_combo_position_has_its_own_keycode_on_caster(self):
        self.assertEqual(self.check(CASTER_H), {})

    def test_the_caster_bottom_right_pinky_is_not_a_combo_position(self):
        self.assertNotIn("P_RBP", self.combo_positions())
        self.assertIn("P_RHP", self.combo_positions())
        table = defines(CASTER_H)
        self.assertNotEqual(table["P_RBP"], table["P_RHP"])


if __name__ == "__main__":
    unittest.main()
