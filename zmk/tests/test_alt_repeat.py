"""The alternate repeat key's rules, per layout, read from features/adaptive.dtsi.

The rules of `alternate_repeat_key` are shared by both layouts except where
adaptive.dtsi branches on LAYOUT_CASTER. Romak keeps the rules it always had;
the Magic Caster rules are the ones MC-04 (#47) proposes, pending the owner's
approval (docs/magic-caster-alt-repeat-benchmark.md).
"""

import re
import unittest

from native_keymap import ROOT

ADAPTIVE = (ROOT / "zmk/features/adaptive.dtsi").read_text()

# name -> (output binding, trigger keys), in file order.
ROMAK_RULES = {
    "a_h": ("&kp H", "A"),
    "a_h_s": ("&kp H", "LS(A)"),
    "a_h_c": ("&kp RS(H)", "RS(A)"),
    "i_sqo_s": ("&mc_sqo", "LS(I)"),
    "i_sqo_c": ("&mc_sqo", "RS(I)"),
    "y_d": ("&kp D", "Y"),
    "y_d_s": ("&kp D", "LS(Y)"),
    "y_d_c": ("&kp RS(D)", "RS(Y)"),
    "h_os2": ("&mc_otiles", "H"),
    "h_os2_s": ("&mc_otiles", "LS(H)"),
    "h_os2_c": ("&mc_otiles_c", "RS(H)"),
    "v_os2": ("&sl ALPHA2", "V X J"),
    "v_os2_s": ("&sl ALPHA2", "LS(V) LS(X) LS(J)"),
    "v_os2_c": ("&sl CASE_A2", "RS(V) RS(X) RS(J)"),
}

# Proposed: A→H, Y→C, shifted I→apostrophe, V/X/J→Alpha 2. Y→D and H→ões stay in Romak.
CASTER_RULES = {
    "a_h": ("&kp H", "A"),
    "a_h_s": ("&kp H", "LS(A)"),
    "a_h_c": ("&kp RS(H)", "RS(A)"),
    "i_sqo_s": ("&mc_sqo", "LS(I)"),
    "i_sqo_c": ("&mc_sqo", "RS(I)"),
    "y_c": ("&kp C", "Y"),
    "y_c_s": ("&kp C", "LS(Y)"),
    "y_c_c": ("&kp RS(C)", "RS(Y)"),
    "v_os2": ("&sl ALPHA2", "V X J"),
    "v_os2_s": ("&sl ALPHA2", "LS(V) LS(X) LS(J)"),
    "v_os2_c": ("&sl CASE_A2", "RS(V) RS(X) RS(J)"),
}


def alternate_repeat_rules(layout):
    """The ADAPTIVE(...) rules of alternate_repeat_key, with LAYOUT_CASTER branches resolved."""
    start = ADAPTIVE.index("alternate_repeat_key: alternate_repeat_key {")
    body = ADAPTIVE[start : ADAPTIVE.index("};", start)]
    active, stack, rules = True, [], {}
    for line in body.splitlines():
        text = line.strip()
        if text.startswith("#ifdef LAYOUT_CASTER") or text.startswith("#ifndef LAYOUT_CASTER"):
            stack.append(active)
            wanted = (layout == "caster") == text.startswith("#ifdef")
            active = active and wanted
        elif text.startswith("#else"):
            outer = stack[-1]
            active = outer and not (active and outer)
        elif text.startswith("#endif"):
            active = stack.pop()
        elif active:
            match = re.match(r"ADAPTIVE\(\s*(\w+)\s*,\s*(&[^,]*?)\s*,\s*(.*?)\s*\)\s*$", text)
            if match:
                rules[match.group(1)] = (match.group(2).strip(), match.group(3).strip())
    return rules


class AlternateRepeatRuleTests(unittest.TestCase):
    def test_romak_keeps_the_rules_it_always_had(self):
        self.assertEqual(alternate_repeat_rules("romak"), ROMAK_RULES)
        self.assertEqual(list(alternate_repeat_rules("romak")), list(ROMAK_RULES))

    def test_caster_has_the_proposed_rules(self):
        self.assertEqual(alternate_repeat_rules("caster"), CASTER_RULES)

    def test_caster_does_not_carry_the_romak_only_rules(self):
        names = alternate_repeat_rules("caster")
        for name in ("y_d", "y_d_s", "y_d_c", "h_os2", "h_os2_s", "h_os2_c"):
            self.assertNotIn(name, names)

    def test_every_caster_rule_has_lower_shifted_and_caps_variants(self):
        triggers = " ".join(trigger for _, trigger in alternate_repeat_rules("caster").values())
        for letter in "AYIVXJ":
            for form in (letter, f"LS({letter})", f"RS({letter})"):
                if letter == "I" and form == "I":
                    continue  # lowercase i keeps the literal repeat
                self.assertRegex(triggers, rf"(?<![\w(]){re.escape(form)}(?![\w)])", form)


if __name__ == "__main__":
    unittest.main()
