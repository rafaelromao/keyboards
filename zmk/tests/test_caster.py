"""Magic Caster alpha layers, checked as readable tables without the toolchain.

Each table is the 36 positions of a layer in physical order: three rows of ten
and the six thumbs. The extended finger positions are checked alongside the compact layout.
"""

import re
import unittest

from native_keymap import ROOT, hold_taps, layers

CONFIG = (ROOT / "zmk/definitions/config.dtsi").read_text()
COMBOS = (ROOT / "zmk/features/combos.dtsi").read_text()
CASTER_DTSI = (ROOT / "zmk/definitions/layouts/caster.dtsi").read_text()
ROMAK_DTSI = (ROOT / "zmk/definitions/layouts/romak.dtsi").read_text()
DEFINES = dict(re.findall(r"^\s*#define (\w+) ([^\n/]+)", CONFIG + "\n" + COMBOS, re.M))


def expand(name):
    """The numbers a position or layer name stands for (groups expand to their members)."""
    if name.isdecimal():
        return [int(name)]
    return [value for token in DEFINES[name].split() for value in expand(token)]


def combo_table(layout_data):
    """Every combo as {name: (positions, output, layers)}, the layout's output hooks substituted."""
    hooks = dict(re.findall(r"^#define (LAYOUT_(?:MEHS_)?COMBO_[A-Z_]+_OUTPUT)\s+(.+)$", layout_data, re.M))
    enabled = "#define LAYOUT_HAS_ALPHA_COMBOS" in layout_data
    text = COMBOS if enabled else re.sub(r"#ifdef LAYOUT_HAS_ALPHA_COMBOS.*?#endif", "", COMBOS, flags=re.S)
    table = {}
    for name, keys, output, layers_ in re.findall(r"^\s*COMBO(?:_IDLE)?\((\w+),\s*([^,]+),\s*([^,]+),\s*([^\)]+?)(?:,\s*\d+)?\)", text, re.M):
        table[name] = (
            tuple(value for token in keys.split() for value in expand(token)),
            hooks.get(output.strip(), output.strip()),
            {value for token in layers_.split() for value in expand(token)},
        )
    return table


CASTER = {name: [b.strip() for b in bindings] for name, _, bindings in layers("caster")}
ROMAK = {name: [b.strip() for b in bindings] for name, _, bindings in layers("romak")}


def table(*rows):
    bindings = [b.strip() for row in rows for b in re.findall(r"&[^&]+", row)]
    assert len(bindings) == 36, len(bindings)
    return bindings


ALPHA1_THUMBS = "&mkp RCLK &ht_repeat NAV 0 &ltn_num_spc 0 0 &sentence_alpha2 &ht_shift MEDIA 0 &mkp LCLK"
ALPHA2_THUMBS = "&none &mc_sqo &kp UNDER &kp SPACE &key_repeat &none"

ALPHA1 = table(
    #    pinky  ring   middle index  inner  inner  index  middle ring   pinky
    "&kp W  &kp G  &kp D  &kp L  &kp X  &kp Q  &kp P  &kp O  &kp U  &kp SEMICOLON",
    "&lt SHORTS C  &mt LCTL S  &mt LALT T  &mt LSFT R  &kp J  &kp K  &mt LSFT N  &mt LALT E  &mt LCTL A  &lt SHORTS I",
    "&kp V  &mt LS(LGUI) F  &mt LS(LGUI) M  &ht_magic LGUI 0  &mc_sqo  &kp Z  &mt LGUI B  &th_comma 0 0  &th_dot 0 0  &kp Y",
    ALPHA1_THUMBS,
)
BASE = table(
    "&kp W  &kp G  &kp D  &kp L  &kp X  &kp Q  &kp P  &kp O  &kp U  &kp SEMICOLON",
    "&kp C  &mt LCTL S  &mt LALT T  &mt LSFT R  &kp J  &kp K  &mt LSFT N  &mt LALT E  &mt LCTL A  &kp I",
    "&kp V  &mt LS(LGUI) F  &mt LS(LGUI) M  &ht_magic LGUI 0  &mc_sqo  &kp Z  &mt LGUI B  &th_comma 0 0  &th_dot 0 0  &kp Y",
    ALPHA1_THUMBS,
)
CAPS_THUMBS = {
    "capsword_layer": "&trans &trans &msk_spc NUM 0 &msl_case2 SYM 0 &lt_cancel MEDIA 0 &trans",
    "capsline_layer": "&trans &trans &trans &msl_case2 SYM 0 &lt_cancel MEDIA 0 &trans",
}


def caps(thumbs):
    return table(
        "&kp RS(W)  &kp RS(G)  &kp RS(D)  &kp RS(L)  &kp RS(X)  &kp RS(Q)  &kp RS(P)  &kp RS(O)  &kp RS(U)  &trans",
        "&lt SHORTS RS(C)  &mt LCTL RS(S)  &mt LALT RS(T)  &mt LSFT RS(R)  &kp RS(J)  &kp RS(K)  &mt LSFT RS(N)  &mt LALT RS(E)  &mt LCTL RS(A)  &lt SHORTS RS(I)",
        "&kp RS(V)  &mt LS(LGUI) RS(F)  &mt LS(LGUI) RS(M)  &ht_magic_c LGUI 0  &mc_sqo  &kp RS(Z)  &mt LGUI RS(B)  &th_comma 0 0  &th_dot 0 0  &kp RS(Y)",
        thumbs,
    )


def alpha2(shift, qu, cced, magic, k, accents):
    """shift(x) spells a letter; accents are (atil, oacu, uacu, otil, eacu, aacu, iacu, ocir, ecir, acir)."""
    atil, oacu, uacu, otil, eacu, aacu, iacu, ocir, ecir, acir = accents
    return table(
        f"&none  {shift('Q')}  {qu}  {shift('X')}  &none  &none  {otil}  {oacu}  {uacu}  &none",
        f"{shift('Y')}  {shift('Z')}  {shift('W')}  {k}  &none  &none  {atil}  {eacu}  {aacu}  {iacu}",
        f"{shift('Y')}  {shift('J')}  {cced}  {magic}  &none  &none  {ocir}  {ecir}  {acir}  {iacu}",
        ALPHA2_THUMBS,
    )


ALPHA2 = alpha2(
    lambda x: f"&kp {x}", "&mc_qu", "&mc_ced", "&reversed_magic", "&kp K",
    ("&ac_atil", "&ac_oacu", "&ac_uacu", "&ac_otil", "&ac_eacu", "&ac_aacu", "&ac_iacu", "&ac_ocir", "&ac_ecir", "&ac_acir"),
)
SHIFTED_ALPHA2 = alpha2(
    lambda x: f"&kp LS({x})", "&mc_qu_s", "&mc_ced_s", "&reversed_magic_c", "&kp LS(K)",
    ("&ac_atil_s", "&ac_oacu_s", "&ac_uacu_s", "&ac_otil_s", "&ac_eacu_s", "&ac_aacu_s", "&ac_iacu_s", "&ac_ocir_s", "&ac_ecir_s", "&ac_acir_s"),
)
CASE_ALPHA2 = alpha2(
    lambda x: f"&kp RS({x})", "&mc_qu_c", "&mc_ced_c", "&reversed_magic_c", "&kp RS(K)",
    ("&ac_atil_c", "&ac_oacu_c", "&ac_uacu_c", "&ac_otil_c", "&ac_eacu_c", "&ac_aacu_c", "&ac_iacu_c", "&ac_ocir_c", "&ac_ecir_c", "&ac_acir_c"),
)


def alpha3(atil, otil, thumb):
    return table(
        f"&none  &none  &none  &none  &none  &none  {otil}  &trans  &trans  &none",
        f"&none  &none  &none  &none  &none  &none  {atil}  &none  &trans  &none",
        "&none  &none  &none  &none  &none  &none  &none  &trans  &trans  &none",
        thumb,
    )


CCEDIL = alpha3("&ac_atil", "&ac_otil", "&none &sl ALPHA2 &trans &trans &trans &none")
CASE_CCEDIL = alpha3("&ac_atil_c", "&ac_otil_c", "&none &sl CASE_A2 &trans &trans &trans &none")

INSERT = table(
    "&trans  &trans  &trans  &trans  &trans  &trans  &trans  &trans  &trans  &trans",
    "&lt_c_ins_vim SHORTS 0  &trans  &trans  &trans  &trans  &trans  &trans  &trans  &trans  &trans",
    "&trans  &trans  &trans  &trans  &trans  &trans  &trans  &trans  &trans  &trans",
    "&trans &trans &trans &trans &trans &trans",
)

SYMBOLS_THUMBS = "&none &trans &hlt NUM_CP SPACE &none &trans &none"
SYMBOLS_COPY_THUMBS = "&none &trans &kp SPACE &kp SPACE &trans &none"
SYM_ROW_1 = "&none  &mc_tilde  &kp HASH  &th_sqo 0 0  &none  &none  &th_perc 0 0  &th_eql 0 0  &kp AT  &none"
SYM_ROW_2 = "{l}  &th_caret_z 0 0  &kp DOLLAR  &th_dqo 0 0  &none  &none  &th_qmark 0 0  &th_minus 0 0  &th_plus 0 0  {r}"
SYM_ROW_3 = "{l}  &th_lt 0 0  &th_gt 0 0  &th_bti 0 0  &none  &none  &th_excl 0 0  &th_slash 0 0  &th_star 0 0  {r}"


def symbols(left, right, thumbs):
    return table(SYM_ROW_1, SYM_ROW_2.format(l=left, r=right), SYM_ROW_3.format(l=left, r=right), thumbs)


# Left pinky: ; on tap, Functions on hold. Right pinky: the Vim-aware : on tap, Macros on hold.
SYMBOLS = symbols("&lt FUN SEMICOLON", "&lt_colon_vim MACROS 0", SYMBOLS_THUMBS)
SYMBOLS_COPY = symbols("&kp SEMICOLON", "&lm_colon_vim", SYMBOLS_COPY_THUMBS)

CHANGED = {
    "symbols_layer": SYMBOLS,
    "symbols_copy_layer": SYMBOLS_COPY,
    "default_layer": ALPHA1,
    "alpha1_cp_layer": ALPHA1,
    "vim_replace_layer": table(
        " ".join(BASE[0:10]),
        " ".join(BASE[10:20]),
        " ".join(BASE[20:30]),
        "&mkp RCLK &ht_repeat NAV 0 &ltn_num_spc 0 0 &sentence_alpha2 &ht_sft_vim MEDIA 0 &mkp LCLK",
    ),
    "held_base_layer": BASE,
    "capsword_layer": caps(CAPS_THUMBS["capsword_layer"]),
    "capsline_layer": caps(CAPS_THUMBS["capsline_layer"]),
    "alpha2_layer": ALPHA2,
    "shifted_alpha2_layer": SHIFTED_ALPHA2,
    "case_alpha2_layer": CASE_ALPHA2,
    "ccedil_layer": CCEDIL,
    "case_ccedil_layer": CASE_CCEDIL,
    "vim_insert_layer": INSERT,
    "vim_cmdline_layer": INSERT,
    "mehs_layer": table(
        "&mc_meh_w  &mc_meh_g  &mc_meh_d  &mc_meh_l  &mc_meh_x  &mc_meh_q  &mc_meh_p  &mc_meh_o  &mc_meh_u  &none",
        "&mc_meh_c  &mc_meh_s  &mc_meh_t  &mc_meh_r  &mc_meh_j  &mc_meh_k  &mc_meh_n  &mc_meh_e  &mc_meh_a  &mc_meh_i",
        "&mc_meh_v  &mt_meh_f LGUI 0  &mt_meh_m LGUI 0  &mt_meh_h LGUI 0  &none  &mc_meh_z  &mt_meh_b LGUI 0  &mt_meh_comm LGUI 0  &mt_meh_dot LGUI 0  &mc_meh_y",
        "&none &ht_alpha1_cp NAV 0 &mt_meh_spc LGUI 0 &mt_meh_ent LGUI 0 &ht_alpha1_cp MEDIA 0 &none",
    ),
}


def layer_set(*names):
    return {value for name in names for value in expand(name)}


# (positions, plain output, caps output, MEHS output, hold) per approved chord; the combo
# names are the Romak mask names (the hooks keep them), see the table in caster.dtsi.
CHORDS = {
    "cb_k": ((2, 3), "&kp X", "&kp RS(X)", "&mc_meh_x", None),      # D+L
    "cb_w": ((12, 13), "&ht_j 0 0", "&kp RS(J)", "&mc_meh_j", ("LSFT", "LALT")),  # T+R
    "cb_v": ((22, 23), "&kp V", "&kp RS(V)", "&mc_meh_v", None),    # M+H*
    "cb_x": ((6, 7), "&kp Q", "&kp RS(Q)", "&mc_meh_q", None),      # P+O
    "cb_z": ((16, 17), "&ht_k 0 0", "&kp RS(K)", "&mc_meh_k", ("LSFT", "LALT")),  # N+E
    "cb_j": ((26, 27), "&kp Z", "&kp RS(Z)", "&mc_meh_z", None),    # B+,
    "cb_q": ((11, 12), "&ht_w_ca 0 0", "&kp RS(W)", "&mc_meh_w", ("LCTL", "LALT")),  # S+T
    "cb_y": ((17, 18), "&ht_y 0 0", "&kp RS(Y)", "&mc_meh_y", ("LALT", "LCTL")),  # E+A
}
CAPS_NAME = {"cb_k": "cb_kc", "cb_w": "cb_wc", "cb_v": "cb_vc", "cb_x": "cb_xc", "cb_z": "cb_zc", "cb_j": "cb_jc", "cb_q": "cb_qc", "cb_y": "cb_yc"}
MEHS_NAME = {name: name.replace("cb_", "cb_meh_") for name in CHORDS}


class CasterChordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.combos = combo_table(CASTER_DTSI)

    def test_d_plus_l_types_x(self):
        positions, output, layers_ = self.combos["cb_k"]
        self.assertEqual(positions, (2, 3))  # LTM LTI
        self.assertEqual(output, "&kp X")
        self.assertTrue(layer_set("ALPHA1_BASE", "ALTREP2", "VIM_LAYERS_BASE") <= layers_)

    def test_the_eight_chords_type_their_letters_on_every_typing_state(self):
        typing = layer_set("ALPHA1", "ALT_OS", "ALPHA1_CP", "ALTREP2", "VIM_INSERT", "VIM_REPLACE", "VIM_CMDLINE")
        for name, (positions, plain, caps, meh, _) in CHORDS.items():
            with self.subTest(chord=name):
                got = self.combos[name]
                self.assertEqual((sorted(got[0]), got[1]), (sorted(positions), plain))
                self.assertEqual(got[2], typing)
                got = self.combos[CAPS_NAME[name]]
                self.assertEqual((sorted(got[0]), got[1]), (sorted(positions), caps))
                self.assertEqual(got[2], layer_set("CASE_A1", "CPLK_A1"))
                got = self.combos[MEHS_NAME[name]]
                self.assertEqual((sorted(got[0]), got[1]), (sorted(positions), meh))
                self.assertEqual(got[2], layer_set("MEHS"))

    def test_a_chord_hold_is_the_modifiers_of_its_two_home_row_mod_taps(self):
        base = CASTER["default_layer"]
        holds = {}
        for name, hold, _ in re.findall(r"COMBO_MUST_TAP\((\w+)\s*,\s*([^,]+),\s*(&kp \w)\)", COMBOS):
            holds[name] = tuple(re.findall(r"&kp (\w+)", hold))
        for name, (positions, plain, _, _, hold) in CHORDS.items():
            with self.subTest(chord=name):
                mods = tuple(base[i].split()[1] for i in positions if base[i].startswith("&mt L") and "(" not in base[i])
                if hold is None:
                    self.assertFalse(plain.startswith("&ht_"))
                else:
                    self.assertEqual(holds[plain.split()[0][1:]], hold)
                    self.assertEqual(tuple(sorted(mods)), tuple(sorted(hold)))

    def test_every_other_combo_is_the_romak_combo(self):
        romak = combo_table(ROMAK_DTSI)
        letters = set(CHORDS) | set(CAPS_NAME.values()) | set(MEHS_NAME.values())
        self.assertEqual(set(self.combos), set(romak))
        self.assertEqual(self.combos["cb_semi"][1], "&th_semi_colon 0 0")  # the proposal; Romak keeps &th_semi
        self.assertEqual(romak["cb_semi"][1], "&th_semi 0 0")
        self.assertEqual(self.combos["cb_semi"][:1] + self.combos["cb_semi"][2:], romak["cb_semi"][:1] + romak["cb_semi"][2:])
        for name, combo in romak.items():
            if name not in letters and name != "cb_semi":
                with self.subTest(combo=name):
                    self.assertEqual(self.combos[name], combo)
        for name in letters:  # the masks and layers are shared; only the outputs differ
            with self.subTest(letter_combo=name):
                self.assertEqual(self.combos[name][0], romak[name][0])
                self.assertEqual(self.combos[name][2], romak[name][2])


class CasterTableTests(unittest.TestCase):
    def test_caster_keeps_the_romak_layer_ids_and_order(self):
        self.assertEqual([name for name, _, _ in layers("caster")], [name for name, _, _ in layers("romak")])
        self.assertEqual([display for _, display, _ in layers("caster")], [display for _, display, _ in layers("romak")])

    def test_every_layer_has_all_36_positions(self):
        for name, bindings in CASTER.items():
            with self.subTest(layer=name):
                self.assertEqual(len(bindings), 36)

    def test_each_adapted_layer_matches_its_table(self):
        for name, expected in CHANGED.items():
            with self.subTest(layer=name):
                self.assertEqual(CASTER[name], expected)

    def test_every_other_layer_is_the_romak_layer(self):
        for name, bindings in ROMAK.items():
            if name not in CHANGED:
                with self.subTest(layer=name):
                    self.assertEqual(CASTER[name], bindings)

    def test_base_modtap_modifiers_match_the_unmorphed_base_layout(self):
        base = CASTER["held_base_layer"]
        self.assertEqual(base[11], "&mt LCTL S")
        self.assertEqual(base[18], "&mt LCTL A")
        self.assertEqual(base[21], "&mt LS(LGUI) F")
        self.assertEqual(base[22], "&mt LS(LGUI) M")
        self.assertFalse(any(binding.startswith("&base_mod_") for binding in base))

    def test_magic_keys_sit_on_the_bottom_row_index(self):
        self.assertEqual(CASTER["default_layer"][23], "&ht_magic LGUI 0")  # H*: H, V after vowels
        self.assertEqual(CASTER["alpha2_layer"][23], "&reversed_magic")  # V*: V, H after vowels

    def test_extended_alpha1_keys_are_direct(self):
        expected = {0: "&kp W", 4: "&kp X", 5: "&kp Q", 14: "&kp J", 15: "&kp K",
                    20: "&kp V", 24: "&mc_sqo", 25: "&kp Z", 29: "&kp Y"}
        for name in ("default_layer", "alpha1_cp_layer", "held_base_layer", "vim_replace_layer"):
            with self.subTest(layer=name):
                self.assertEqual({i: CASTER[name][i] for i in expected}, expected)

    def test_alpha2_pinky_duplicates_remain(self):
        for name in ("alpha2_layer", "shifted_alpha2_layer", "case_alpha2_layer"):
            with self.subTest(layer=name):
                self.assertEqual(CASTER[name][20], CASTER[name][10])
                self.assertEqual(CASTER[name][29], CASTER[name][19])

    def test_alpha3_only_swallows_what_it_does_not_name(self):
        for name in ("ccedil_layer", "case_ccedil_layer"):
            with self.subTest(layer=name):
                swallowed = [i for i, b in enumerate(CASTER[name]) if b == "&none"]
                passed = [i for i, b in enumerate(CASTER[name]) if b == "&trans"]
                accents = [i for i, b in enumerate(CASTER[name]) if b.startswith("&ac_")]
                self.assertEqual(accents, [6, 16])  # õ right index top, ã right index home
                self.assertEqual(passed, [7, 8, 18, 27, 28, 32, 33, 34])  # o u a , . and the thumbs
                self.assertEqual(CASTER[name][31].split()[0], "&sl")  # L1 reactivates Alpha 2
                self.assertEqual(len(swallowed), 25)

    def test_alpha2_thumbs_are_apostrophe_underscore_space_repeat(self):
        for name in ("alpha2_layer", "shifted_alpha2_layer", "case_alpha2_layer"):
            with self.subTest(layer=name):
                self.assertEqual(CASTER[name][30:], ["&none", "&mc_sqo", "&kp UNDER", "&kp SPACE", "&key_repeat", "&none"])

    def test_vim_command_layers_are_the_romak_command_layers(self):
        for name in ("vim_normal_layer", "vim_visual_layer", "vim_change_layer"):
            with self.subTest(layer=name):
                self.assertEqual(CASTER[name], ROMAK[name])

    def test_ctrl_c_layer_tap_has_the_base_hold_timing(self):
        symbols = (ROOT / "zmk/features/symbols.dtsi").read_text()
        self.assertRegex(symbols, r"LAYERTAP_TP\(lt_c_ins_vim\s*,\s*&mm_c_ins_vim\)")

    def test_letter_combos_use_the_same_hooks_in_both_layouts(self):
        caster = (ROOT / "zmk/definitions/layouts/caster.dtsi").read_text()
        romak = (ROOT / "zmk/definitions/layouts/romak.dtsi").read_text()
        combos = (ROOT / "zmk/features/combos.dtsi").read_text()
        self.assertIn("#define LAYOUT_HAS_ALPHA_COMBOS", romak)
        self.assertIn("#define LAYOUT_HAS_ALPHA_COMBOS", caster)
        self.assertEqual(combos.count("#ifdef LAYOUT_HAS_ALPHA_COMBOS"), 2)
        hooks = lambda text: set(re.findall(r"^#define (LAYOUT_(?:MEHS_)?COMBO_\w+_OUTPUT)", text, re.M))
        self.assertEqual(hooks(caster), hooks(romak))


# Everything Caster changes against Romak, reviewed once: layer -> positions that differ.
# A new difference fails until it is listed; a listed one that no longer differs fails too.
INTENTIONAL_LAYER_DIFFERENCES = {
    "default_layer": [0, 1, 2, 3, 4, 5, 6, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 22, 23, 24, 25, 26, 29],
    "vim_insert_layer": [10, 22],
    "vim_replace_layer": [0, 1, 2, 3, 4, 5, 6, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 22, 23, 24, 25, 26, 29],
    "vim_cmdline_layer": [10, 22],
    "mehs_layer": [0, 1, 2, 3, 4, 5, 6, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 22, 23, 25, 26, 29],
    "alpha1_cp_layer": [0, 1, 2, 3, 4, 5, 6, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 22, 23, 24, 25, 26, 29],
    "capsword_layer": [0, 1, 2, 3, 4, 5, 6, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 22, 23, 24, 25, 26, 29],
    "capsline_layer": [0, 1, 2, 3, 4, 5, 6, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 22, 23, 24, 25, 26, 29],
    "alpha2_layer": [3, 6, 12, 13, 17, 18, 26, 27, 28, 31, 34],
    "symbols_layer": [8, 10, 19, 20, 29],
    "ccedil_layer": [6, 13, 17, 18, 23, 26],
    "shifted_alpha2_layer": [3, 6, 12, 13, 17, 18, 26, 27, 28, 31, 34],
    "case_alpha2_layer": [3, 6, 12, 13, 17, 18, 26, 27, 28, 31, 34],
    "case_ccedil_layer": [6, 13, 17, 18, 23, 26],
    "symbols_copy_layer": [8, 10, 19, 20, 29],
    "held_base_layer": [0, 1, 2, 3, 4, 5, 6, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 22, 23, 24, 25, 26, 29],
}
# Capabilities that must be reachable and bound identically on both layouts.
SHARED_CAPABILITIES = {
    "OS detection": ["alt_os_layer"],
    "Vim command modes": ["vim_normal_layer", "vim_visual_layer", "vim_change_layer"],
    "shortcuts, clipboard and editing": ["shortcuts_layer"],
    "toggles": ["toggles_layer"],
    "numbers": ["numbers_layer", "numbers_copy_layer"],
    "navigation": ["navigation_layer", "navigation_copy_layer"],
    "media and pointing": ["media_layer"],
    "text, functions and macros": ["text_layer", "functions_layer", "macros_layer"],
    "alternate repeat fallback": ["secondary_alternate_repeat_layer"],
}
# Letter and Meh chord outputs differ; the semicolon combo too. Positions and layers never do.
INTENTIONAL_COMBO_OUTPUT_DIFFERENCES = {
    "cb_j", "cb_jc", "cb_k", "cb_kc", "cb_meh_j", "cb_meh_k", "cb_meh_q", "cb_meh_w",
    "cb_meh_x", "cb_meh_z", "cb_q", "cb_qc", "cb_semi", "cb_w", "cb_wc", "cb_x", "cb_xc",
    "cb_z", "cb_zc",
}


class LayoutParityTests(unittest.TestCase):
    """Romak's functional capabilities stay reachable on Caster; only the reviewed differences differ."""

    def test_both_layouts_have_the_same_layers_and_36_positions(self):
        self.assertEqual(list(CASTER), list(ROMAK))
        for name in ROMAK:
            self.assertEqual((len(ROMAK[name]), len(CASTER[name])), (36, 36), name)

    def test_only_the_reviewed_positions_differ(self):
        differing = {
            name: [i for i in range(36) if ROMAK[name][i] != CASTER[name][i]]
            for name in ROMAK
        }
        self.assertEqual({k: v for k, v in differing.items() if v}, INTENTIONAL_LAYER_DIFFERENCES)

    def test_capability_layers_are_bound_the_same(self):
        for capability, names in SHARED_CAPABILITIES.items():
            for name in names:
                with self.subTest(capability=capability, layer=name):
                    self.assertEqual(CASTER[name], ROMAK[name])
                    self.assertTrue(any(b != "&none" for b in CASTER[name]))

    def test_every_combo_exists_on_both_layouts_with_the_same_keys_and_layers(self):
        romak, caster = combo_table(ROMAK_DTSI), combo_table(CASTER_DTSI)
        self.assertEqual(set(caster), set(romak))
        for name in romak:
            with self.subTest(combo=name):
                self.assertEqual(caster[name][0], romak[name][0])
                self.assertEqual(caster[name][2], romak[name][2])

    def test_only_the_reviewed_combo_outputs_differ(self):
        romak, caster = combo_table(ROMAK_DTSI), combo_table(CASTER_DTSI)
        differing = {name for name in romak if romak[name][1] != caster[name][1]}
        self.assertEqual(differing, INTENTIONAL_COMBO_OUTPUT_DIFFERENCES)

    def test_hold_taps_are_the_same_set(self):
        self.assertEqual(hold_taps("caster"), hold_taps("romak"))

    def test_layout_switches_stay_out_of_the_integration_features(self):
        """HUD, OS detection, leader, the private secret include, Vim and shortcuts do not depend on the layout."""
        features = ROOT / "zmk/features"
        for name in ("hud", "os", "leader", "vim", "shortcuts", "smart", "sentence"):
            with self.subTest(feature=name):
                self.assertNotRegex((features / f"{name}.dtsi").read_text(), r"LAYOUT_(CASTER|HAS)")
        includes = (ROOT / "zmk/definitions/includes.h").read_text()
        self.assertEqual(includes.count("#ifdef LAYOUT_CASTER"), 1)  # only the definitions switch
        self.assertIn('#if __has_include("../secret.dtsi")', includes)
        self.assertIn('#include "../features/hud.dtsi"', includes)
        self.assertIn('#include "../features/leader.dtsi"', includes)

    def test_hud_signals_key_positions_not_layout_names(self):
        """The HUD protocol carries positions of the shared 36-key model: no layout identity is needed."""
        self.assertRegex((ROOT / "zmk/features/hud.dtsi").read_text(), r"compatible = \"zmk,layer-signal\";[^}]*\bpositions;")


if __name__ == "__main__":
    unittest.main()
