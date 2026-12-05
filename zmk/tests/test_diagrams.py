"""The keymap-drawer diagrams of both layouts show the bindings of their layout definitions.

`keymap-drawer.yaml` is Magic Romak's complete drawing (and the file the layer HUD
reads); `keymap-drawer-caster.yaml` holds only what Magic Caster draws differently.
`draw.sh --layout caster` lays the overlay over the Romak file with yq:

    layers        by name: a Caster layer replaces the Romak layer of that name
    drop_combos   "p|layers" keys of Romak combos that Caster does not draw there
    combos        added to what is left

`merged()` repeats that rule so a test can read the drawing the script produces. The
diagrams are checked against `native_keymap.layers()`, which expands the same
`zmk/definitions/layouts/*.dtsi` the firmware is built from.
"""

import re
import unittest

import yaml

from native_keymap import ROOT, layers
from test_caster import CASTER_DTSI, ROMAK_DTSI, combo_table

DRAWER = ROOT / "docs/img/diagrams/keymap-drawer"
BASE = yaml.safe_load((DRAWER / "keymap-drawer.yaml").read_text())
OVERLAY = yaml.safe_load((DRAWER / "keymap-drawer-caster.yaml").read_text())

# The diagram draws 24 of the 36 positions: no inner index columns, no outer thumbs.
ROW_1, ROW_2, ROW_3, THUMBS = [1, 2, 3, 6, 7, 8], [10, 11, 12, 13, 16, 17, 18, 19], [21, 22, 23, 26, 27, 28], [31, 32, 33, 34]
DRAWN = ROW_1 + ROW_2 + ROW_3 + THUMBS

MOD_GLYPH = {
    "LCTL": "$$mdi:apple-keyboard-control$$",
    "LALT": "$$mdi:apple-keyboard-option$$",
    "LSFT": "$$mdi:apple-keyboard-shift$$",
    "LS(LGUI)": "$$shift_command$$",
    "LGUI": "$$mdi:apple-keyboard-command$$",
}


def merged():
    """The drawing `draw.sh --layout caster` hands to keymap-drawer."""
    drop = set(OVERLAY.get("drop_combos", []))
    kept = [combo for combo in BASE["combos"] if combo_key(combo) not in drop]
    return {"layers": {**BASE["layers"], **OVERLAY.get("layers", {})}, "combos": kept + OVERLAY.get("combos", [])}


def combo_key(combo):
    return ",".join(map(str, combo["p"])) + "|" + ",".join(combo["layers"])


def legend(item):
    if item is None:
        return {}
    if isinstance(item, dict):
        return {key: str(item[key]) for key in ("t", "h", "s") if key in item}
    return {"t": str(item)}


def drawn_keys(layer):
    """{36-model position: legend} of a drawn layer: three rows, then the four thumbs."""
    rows, thumbs = layer[:3], layer[3:]
    assert len(thumbs) == 4, len(thumbs)
    keys = [item for row in rows for item in row] + thumbs
    assert len(keys) == len(DRAWN), len(keys)
    return {position: legend(item) for position, item in zip(DRAWN, keys)}


def bindings(layout, node):
    return {name: [b.strip() for b in body] for name, _, body in layers(layout)}[node]


def letter(token):
    """The letter of a key code: X, LS(X) or RS(X); the second form is the capital."""
    match = re.fullmatch(r"(?:([LR]S)\()?([A-Z])\)?", token)
    return (match.group(2) if match.group(1) else match.group(2).lower()) if match else None


ACCENT = {"atil": "ã", "otil": "õ", "oacu": "ó", "uacu": "ú", "eacu": "é", "aacu": "á", "iacu": "í", "ocir": "ô", "ecir": "ê", "acir": "â"}
KEYCODE = {"SEMICOLON": ";", "UNDER": "_", "HASH": "#", "AT": "@", "DOLLAR": "$", "SPACE": "$$mdi:keyboard-space$$"}
SYMBOL = {
    "mc_tilde": "~", "mc_sqo": "'", "th_comma": ",", "th_dot": ".", "th_sqo": "'", "th_perc": "%", "th_eql": "=", "th_caret_z": "^",
    "th_dqo": '"', "th_qmark": "?", "th_minus": "-", "th_plus": "+", "th_lt": "<", "th_gt": ">", "th_bti": "`", "th_excl": "!",
    "th_slash": "/", "th_star": "*", "th_colon_vim": ":", "key_repeat": "$$mdi:repeat$$", "mc_aotil": "ão", "mc_otiles": "ões",
}
HOLD_LAYER = {"SHORTS": "shortcuts", "FUN": "func", "MACROS": "macros", "NAV": "nav", "MEDIA": "media"}


def expected(binding):
    """What a binding of the drawn layers is drawn as: its tap legend and, for a hold, the hold legend."""
    name, *args = binding.split()
    name = name.lstrip("&")
    if name == "none":
        return {"t": None}
    if name == "trans":
        return {"t": "▽"}
    if name == "kp":
        return {"t": letter(args[0]) or KEYCODE[args[0]]}
    if name == "mt":
        return {"t": letter(args[1]), "h": MOD_GLYPH[args[0]]}
    if name == "lt":
        return {"t": letter(args[1]) or KEYCODE[args[1]], "h": HOLD_LAYER[args[0]]}
    if name == "lt_colon_vim":
        return {"t": ":", "h": HOLD_LAYER[args[0]]}
    if name == "ht_repeat":
        return {"t": "$$mdi:repeat$$", "h": HOLD_LAYER[args[0]]}
    if name == "ltn_num_spc":
        return {"t": "$$mdi:keyboard-space$$", "h": "numbers"}
    if name == "sentence_alpha2":
        return {"t": "alpha2", "h": "symbols"}
    if name == "ht_shift":
        return {"t": "$$mdi:apple-keyboard-shift$$", "h": HOLD_LAYER[args[0]]}
    if name == "ht_alpha1_cp":
        return {"t": "alpha1", "h": HOLD_LAYER[args[0]]}
    if name == "mt_meh_spc":
        return {"t": "meh ␣", "h": MOD_GLYPH[args[0]]}
    if name == "mt_meh_ent":
        return {"t": "meh ↵", "h": MOD_GLYPH[args[0]]}
    if name in ("ht_magic", "ht_magic_c"):
        return {"t": "H|V" if name.endswith("_c") else "h|v", "h": MOD_GLYPH[args[0]]}
    if name in ("reversed_magic", "reversed_magic_c"):
        return {"t": "V|H" if name.endswith("_c") else "v|h"}
    if name.startswith("mc_qu"):
        return {"t": "qu" if name == "mc_qu" else "Qu"}
    if name.startswith("mc_ced"):
        return {"t": "ç" if name == "mc_ced" else "Ç"}
    if name.startswith("ac_"):
        _, accent, *case = name.split("_")
        return {"t": ACCENT[accent].upper() if case else ACCENT[accent]}
    if name.startswith(("mc_meh_", "mt_meh_")):
        key = name.split("_meh_")[1]
        return {"t": {"comm": "meh '", "dot": "meh \\"}.get(key, f"meh {key}")}
    if name in SYMBOL:
        return {"t": SYMBOL[name]}
    raise AssertionError(f"no legend rule for {binding}")


def check_layer(case, layer, layout, node, positions=ROW_1 + ROW_2 + ROW_3, expect=expected, fold=False):
    drawing = drawn_keys(layer)
    node_bindings = bindings(layout, node)
    for position in positions:
        with case.subTest(layer=node, position=position):
            want = expect(node_bindings[position])
            got = drawing[position]
            for field, value in want.items():
                shown = got.get(field)
                if fold and value and shown:
                    value, shown = value.lower(), shown.lower()
                case.assertEqual(shown, value, f"{node_bindings[position]} drawn as {got}")


class AlphaLegendTests(unittest.TestCase):
    def test_caster_alpha1_shows_the_caster_base_layer(self):
        check_layer(self, merged()["layers"]["alpha1"], "caster", "default_layer", ROW_1 + ROW_2 + ROW_3 + THUMBS)

    def test_the_same_reading_passes_on_the_romak_drawing(self):
        check_layer(self, BASE["layers"]["alpha1"], "romak", "default_layer")
        check_layer(self, BASE["layers"]["shifted1"], "romak", "capsword_layer")

    def test_caster_shifted1_shows_the_caster_caps_layers(self):
        for node in ("capsword_layer", "capsline_layer"):
            check_layer(self, merged()["layers"]["shifted1"], "caster", node)


class SecondaryLayerLegendTests(unittest.TestCase):
    def test_caster_alpha2_and_its_case_layers_show_the_caster_accents_and_thumbs(self):
        rows_and_thumbs = ROW_1 + ROW_2 + ROW_3 + THUMBS
        check_layer(self, merged()["layers"]["alpha2"], "caster", "alpha2_layer", rows_and_thumbs)
        for node in ("shifted_alpha2_layer", "case_alpha2_layer"):
            check_layer(self, merged()["layers"]["shifted2"], "caster", node, rows_and_thumbs)

    def test_caster_c_cedilla_extension_swallows_everything_but_atilde_and_otilde(self):
        check_layer(self, merged()["layers"]["ç-extension"], "caster", "ccedil_layer")
        check_layer(self, merged()["layers"]["ç-extension"], "caster", "case_ccedil_layer", fold=True)

    def test_caster_symbols_move_the_colon_the_semicolon_and_the_at_sign(self):
        check_layer(self, merged()["layers"]["symbols"], "caster", "symbols_layer")

    def test_the_same_reading_passes_on_the_romak_drawing(self):
        check_layer(self, BASE["layers"]["alpha2"], "romak", "alpha2_layer", ROW_1 + ROW_2 + ROW_3)
        check_layer(self, BASE["layers"]["shifted2"], "romak", "shifted_alpha2_layer", ROW_1 + ROW_2 + ROW_3)
        check_layer(self, BASE["layers"]["ç-extension"], "romak", "ccedil_layer")
        check_layer(self, BASE["layers"]["symbols"], "romak", "symbols_layer")


def slots(layer):
    """The 24 drawn keys of a layer, in drawing order (three rows, then the thumbs)."""
    return [item for row in layer[:3] for item in row] + list(layer[3:])


def slot_letters(mehs):
    """{slot: letter} of the Meh letters a MEHS drawing shows."""
    return {i: legend(item)["t"][4:] for i, item in enumerate(slots(mehs)) if re.fullmatch(r"meh [a-z]", legend(item).get("t", ""))}


EDITOR_LAYERS = ["intellij-meh", "intellij-hyper", "vscode-meh", "vscode-hyper", "nvim-meh", "mehs_excalidraw"]


class MehsTests(unittest.TestCase):
    def test_caster_mehs_shows_the_caster_meh_letters(self):
        check_layer(self, merged()["layers"]["mehs"], "caster", "mehs_layer", ROW_1 + ROW_2 + ROW_3 + THUMBS)

    def test_the_same_reading_passes_on_the_romak_drawing(self):
        check_layer(self, BASE["layers"]["mehs"], "romak", "mehs_layer")

    def test_every_editor_action_stays_on_its_meh_letter(self):
        """The editors bind Meh+letter, so the actions move with the letters and the hosts stay as they are."""
        layers_ = merged()["layers"]
        romak, caster = slot_letters(BASE["layers"]["mehs"]), slot_letters(layers_["mehs"])
        self.assertEqual(sorted(romak.values()), sorted(caster.values()))
        where = {letter_: slot for slot, letter_ in caster.items()}
        for name in EDITOR_LAYERS:
            before, after = slots(BASE["layers"][name]), slots(layers_[name])
            for slot, item in enumerate(before):
                with self.subTest(layer=name, slot=slot):
                    self.assertEqual(after[where[romak[slot]] if slot in romak else slot], item)

    def test_caster_draws_its_meh_chords_on_their_masks(self):
        table = combo_table(CASTER_DTSI)
        want = {}
        for name in (f"cb_meh_{x}" for x in CHORDS):
            positions, output, _ = table[name]
            want[tuple(sorted(DRAWN.index(p) for p in positions))] = "meh " + output.split("_")[-1]
        got = {tuple(c["p"]): c["k"] for c in merged()["combos"] if c["layers"] == ["mehs"] and re.fullmatch(r"meh [a-z]", str(c["k"]))}
        self.assertEqual(got, want)

    def test_every_editor_chord_stays_on_its_meh_letter(self):
        def chord_of(combos):
            return {tuple(c["p"]): c["k"].upper() for c in combos if c["layers"] == ["alpha1"] and isinstance(c["k"], str) and len(c["k"]) == 1}
        romak, caster = chord_of(BASE["combos"]), chord_of(merged()["combos"])
        mask = {letter_: p for p, letter_ in caster.items()}
        for combo in BASE["combos"]:
            if set(combo["layers"]) <= set(EDITOR_LAYERS) and tuple(combo["p"]) in romak:
                moved = {**combo, "p": list(mask[romak[tuple(combo["p"])]])}
                with self.subTest(combo=combo["k"], layers=combo["layers"]):
                    self.assertIn(moved, merged()["combos"])


CHORDS = {"k": "cb_k", "w": "cb_w", "v": "cb_v", "q": "cb_q", "x": "cb_x", "z": "cb_z", "j": "cb_j", "y": "cb_y"}


def chord_letter(output):
    """The letter a chord types: `&kp X`, `&kp RS(X)`, `&ht_w 0 0` or `&ht_w_ca 0 0`."""
    match = re.match(r"&(?:kp (?:RS\()?|ht_)([A-Za-z])", output)
    return match.group(1)


def drawn_chords(combos, layer):
    """{drawn positions: legend} of the single-letter combos drawn on exactly `layer`."""
    return {tuple(c["p"]): c["k"] for c in combos if c["layers"] == [layer] and isinstance(c["k"], str) and len(c["k"]) == 1}


class ChordComboTests(unittest.TestCase):
    def test_caster_draws_its_eight_letter_chords_on_their_masks(self):
        table = combo_table(CASTER_DTSI)
        for layer, suffix, shape in (("alpha1", "", str.lower), ("shifted1", "c", str.upper)):
            want = {}
            for name in CHORDS.values():
                positions, output, _ = table[name + suffix]
                want[tuple(sorted(DRAWN.index(p) for p in positions))] = shape(chord_letter(output))
            with self.subTest(layer=layer):
                self.assertEqual(drawn_chords(merged()["combos"], layer), want)


class OverlayShapeTests(unittest.TestCase):
    def test_every_dropped_combo_is_a_romak_combo(self):
        base_keys = [combo_key(c) for c in BASE["combos"]]
        for key in OVERLAY["drop_combos"]:
            with self.subTest(key=key):
                self.assertEqual(base_keys.count(key), 1)

    def test_no_position_and_layer_pair_is_drawn_twice(self):
        keys = [combo_key(c) for c in merged()["combos"]]
        self.assertEqual(sorted(k for k in set(keys) if keys.count(k) > 1), [])

    def test_the_overlay_only_names_layers_the_romak_drawing_has(self):
        self.assertLessEqual(set(OVERLAY["layers"]), set(BASE["layers"]))
        for combo in OVERLAY["combos"]:
            self.assertLessEqual(set(combo["layers"]), set(merged()["layers"]))


# The layers whose bindings differ between the layouts, and the drawing that shows each.
DRAWN_AS = {
    "default_layer": "alpha1", "capsword_layer": "shifted1", "capsline_layer": "shifted1",
    "alpha2_layer": "alpha2", "shifted_alpha2_layer": "shifted2", "case_alpha2_layer": "shifted2",
    "ccedil_layer": "ç-extension", "case_ccedil_layer": "ç-extension", "symbols_layer": "symbols", "mehs_layer": "mehs",
}
# Typing copies and Vim command layers: the diagrams never draw them (Vim draws the normal layer only).
NOT_DRAWN = {"held_base_layer", "alpha1_cp_layer", "symbols_copy_layer", "vim_replace_layer", "vim_insert_layer", "vim_cmdline_layer"}


class ParityTests(unittest.TestCase):
    def test_every_layer_that_differs_between_the_layouts_is_drawn_by_the_overlay_or_listed_as_not_drawn(self):
        romak, caster = dict((n, b) for n, _, b in layers("romak")), dict((n, b) for n, _, b in layers("caster"))
        differing = {name for name in romak if romak[name] != caster[name]}
        self.assertEqual(differing - set(DRAWN_AS) - NOT_DRAWN, set(), "a layer changed and no diagram shows it")
        self.assertEqual(set(DRAWN_AS) | NOT_DRAWN, differing, "a listed layer no longer differs")

    def test_the_overlay_draws_only_what_differs(self):
        editor = set(EDITOR_LAYERS)
        self.assertEqual(set(OVERLAY["layers"]), set(DRAWN_AS.values()) | editor)

    def test_the_hud_sees_the_same_layers_in_both_layouts(self):
        """Layer ids, order and display names come from the shared keymap; the HUD sends positions, never labels."""
        names = lambda layout: [(i, node, display) for i, (node, display, _) in enumerate(layers(layout))]
        self.assertEqual(names("caster"), names("romak"))


if __name__ == "__main__":
    unittest.main()
