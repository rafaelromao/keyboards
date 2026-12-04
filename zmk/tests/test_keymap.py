"""Fast, toolchain-free contracts for the entire keymap and native snapshots."""

import json
import re
import unittest
from native_keymap import ROOT, UNSAFE, hold_taps, layers, snapshot_path


class LayoutContract:
    """Contracts every layout's keymap and native snapshot must satisfy."""

    layout = "romak"

    @classmethod
    def setUpClass(cls):
        cls.layers = layers(cls.layout)
        cls.hold_behaviors = hold_taps(cls.layout)
        cls.snapshots = [json.loads(line) for line in snapshot_path(cls.layout).read_text().splitlines()]
        cls.records = {record["case"]: record["events"] for record in cls.snapshots}

    def test_every_layer_has_all_36_positions(self):
        self.assertEqual(len(self.layers), 31)
        for name, _, bindings in self.layers:
            with self.subTest(layer=name):
                self.assertEqual(len(bindings), 36)

    def test_layer_ids_and_order_match_the_layout_contract(self):
        self.assertEqual(
            [name for name, _, _ in self.layers],
            [
                "default_layer",
                "alt_os_layer",
                "vim_normal_layer",
                "vim_visual_layer",
                "vim_change_layer",
                "vim_insert_layer",
                "vim_replace_layer",
                "vim_cmdline_layer",
                "mehs_layer",
                "alpha1_cp_layer",
                "capsword_layer",
                "capsline_layer",
                "shortcuts_layer",
                "toggles_layer",
                "alpha2_layer",
                "numbers_layer",
                "symbols_layer",
                "ccedil_layer",
                "shifted_alpha2_layer",
                "case_alpha2_layer",
                "case_ccedil_layer",
                "secondary_alternate_repeat_layer",
                "navigation_layer",
                "numbers_copy_layer",
                "symbols_copy_layer",
                "media_layer",
                "navigation_copy_layer",
                "text_layer",
                "functions_layer",
                "macros_layer",
                "held_base_layer",
            ],
        )

    def test_every_safe_binding_has_exactly_one_native_tap_snapshot(self):
        expected = set()
        for name, _, bindings in self.layers:
            for position, binding in enumerate(bindings):
                behavior = binding.split()[0].removeprefix("&")
                if behavior not in UNSAFE:
                    expected.add(f"{name}/{position:02d} {binding.strip()}")
                    if behavior in self.hold_behaviors:
                        expected.add(f"{name}/{position:02d} hold {binding.strip()}")
        actual = {name for name in self.records if not name.startswith("behavior/")}
        self.assertEqual(actual, expected)
        self.assertEqual(len(self.records), len(self.snapshots), "duplicate snapshot IDs")

    def test_all_direct_letter_bindings_emit_the_expected_letter_and_case(self):
        checked = 0
        for name, events in self.records.items():
            match = re.search(r" &kp (?:(LS|RS)\(([A-Z])\)|([A-Z]))$", name)
            if not match:
                continue
            modifier, wrapped, plain = match.groups()
            code = ord(wrapped or plain) - ord("A") + 4
            mods = {None: 0, "LS": 2, "RS": 32}[modifier]
            presses = [event[1:4] for event in events if event[0] == "pressed"]
            self.assertEqual(presses, [[7, code, mods]], name)
            checked += 1
        self.assertGreaterEqual(checked, 26)

    def test_mehs_typing_copy_is_the_base_layout_above_mehs(self):
        by_name = {name: bindings for name, _, bindings in self.layers}
        names = [name for name, _, _ in self.layers]
        self.assertEqual(by_name["alpha1_cp_layer"], by_name["default_layer"])
        self.assertEqual(names.index("mehs_layer"), 8)
        self.assertEqual(names.index("alpha1_cp_layer"), 9)
        # Everything a base key can open must sit above the copy.
        for above in ("capsword_layer", "capsline_layer", "shortcuts_layer", "alpha2_layer",
                      "numbers_layer", "symbols_layer", "navigation_layer", "media_layer"):
            self.assertGreater(names.index(above), 9, above)
        mehs = by_name["mehs_layer"]
        self.assertEqual(mehs[31].strip(), "&ht_alpha1_cp NAV 0")
        self.assertEqual(mehs[34].strip(), "&ht_alpha1_cp MEDIA 0")

    def test_none_bindings_are_inert_on_every_layer(self):
        for name, events in self.records.items():
            if name.endswith(" &none"):
                self.assertEqual(events, [], name)

    def test_bootloader_is_never_executed_in_native_tests(self):
        self.assertFalse(any("&bootloader" in name for name in self.records))
        self.assertEqual(sum("&bootloader" in binding for _, _, bindings in self.layers for binding in bindings), 2)

    def test_snapshot_event_schema(self):
        widths = {"pressed": 5, "released": 5, "layer": 4, "mods": 2, "mouse": 3}
        for name, events in self.records.items():
            for event in events:
                self.assertIn(event[0], widths, name)
                self.assertEqual(len(event), widths[event[0]], name)


class KeymapTests(LayoutContract, unittest.TestCase):
    layout = "romak"

    def test_base_modtap_modifiers_match_the_unmorphed_base_layout(self):
        base = next(bindings for name, _, bindings in self.layers if name == "held_base_layer")
        self.assertEqual(base[11].strip(), "&mt LCTL N")
        self.assertEqual(base[18].strip(), "&mt LCTL E")
        self.assertEqual(base[21].strip(), "&mt LS(LGUI) F")
        self.assertEqual(base[22].strip(), "&mt LS(LGUI) C")
        self.assertFalse(any(binding.strip().startswith("&base_mod_") for binding in base))

    def test_romak_symbols_layers_are_unchanged(self):
        """Romak's Symbols rows moved behind layout hooks; their bindings did not change."""
        by_name = {name: [b.strip() for b in bindings] for name, _, bindings in self.layers}
        rows = {
            "symbols_layer": ("&lt MACROS UNDER", "&lt MACROS UNDER"),
            "symbols_copy_layer": ("&kp UNDER", "&kp UNDER"),
        }
        for name, (right_2, right_3) in rows.items():
            with self.subTest(layer=name):
                self.assertEqual(by_name[name][:10], ["&none", "&mc_tilde", "&kp HASH", "&th_sqo 0 0", "&none", "&none", "&th_perc 0 0", "&th_eql 0 0", "&th_colon_vim 0 0", "&none"])
                self.assertEqual(by_name[name][10:20], ["&kp AT", "&th_caret_z 0 0", "&kp DOLLAR", "&th_dqo 0 0", "&none", "&none", "&th_qmark 0 0", "&th_minus 0 0", "&th_plus 0 0", right_2])
                self.assertEqual(by_name[name][20:30], ["&kp AT", "&th_lt 0 0", "&th_gt 0 0", "&th_bti 0 0", "&none", "&none", "&th_excl 0 0", "&th_slash 0 0", "&th_star 0 0", right_3])

    def test_combo_positions_and_layer_references_exist(self):
        config = (ROOT / "zmk/definitions/config.dtsi").read_text()
        combos = (ROOT / "zmk/features/combos.dtsi").read_text()
        layout_data = (ROOT / "zmk/definitions/layouts/romak.dtsi").read_text()
        layout_outputs = dict(re.findall(
            r"^#define (LAYOUT_(?:MEHS_)?COMBO_[A-Z_]+_OUTPUT)\s+(.+)$",
            layout_data,
            re.M,
        ))
        self.assertEqual(len(layout_outputs), 25)  # 24 letter outputs and the semicolon combo's
        symbols = dict(re.findall(r"^\s*#define (\w+) ([^\n/]+)", config + "\n" + combos, re.M))

        def expand(name):
            if name.isdecimal():
                return [int(name)]
            self.assertIn(name, symbols)
            return [value for token in symbols[name].split() for value in expand(token)]

        matches = re.findall(
            r"^\s*COMBO\((\w+),\s*([^,]+),\s*([^,]+),\s*([^\)]+)\)",
            combos,
            re.M,
        )
        self.assertGreater(len(matches), 90)
        self.assertEqual(len({name for name, _, _, _ in matches}), len(matches))
        self.assertEqual(
            {output.strip() for _, _, output, _ in matches if output.strip().startswith("LAYOUT_")},
            set(layout_outputs),
        )
        for name, positions, _, active_layers in matches:
            keys = [value for token in positions.split() for value in expand(token)]
            indices = [value for token in active_layers.split() for value in expand(token)]
            self.assertGreaterEqual(len(keys), 2, name)
            self.assertEqual(len(keys), len(set(keys)), name)
            self.assertTrue(all(0 <= value < 36 for value in keys), name)
            self.assertTrue(all(0 <= value < len(self.layers) for value in indices), name)

    def test_meh_space_and_enter_combos_cover_every_vim_layer(self):
        combos = (ROOT / "zmk/features/combos.dtsi").read_text()
        for name in ("cb_meh_spc", "cb_meh_ent"):
            match = re.search(rf"COMBO\({name},.*?,\s*([^)]*)\)", combos)
            self.assertIsNotNone(match, name)
            self.assertIn("VIM_LAYERS", match[1], name)
        self.assertRegex(combos, r"#define VIM_LAYERS\s+VIM_LAYERS_BASE VIM_LAYERS_VIM")


class CasterKeymapTests(LayoutContract, unittest.TestCase):
    layout = "caster"


if __name__ == "__main__":
    unittest.main()
