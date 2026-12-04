#!/usr/bin/env python3
"""Exercise every safe binding of the real keymap through native ZMK.

Run in the ZMK toolchain with --zmk-app, --modules-dir, --build-dir and
--layout (romak is the default; caster is the Magic Caster ZMK port, see zmk/tests/README.md).
--update intentionally regenerates the checked-in HID snapshots. Production
keymap files are copied without secret.dtsi; private macros never enter tests.
"""

import argparse
import difflib
import json
import re
import shutil
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT = Path(__file__).with_name("keymap.snapshot.jsonl")
LAYOUTS = {
    "romak": {
        "definitions": ROOT / "zmk/definitions",
        "features": ROOT / "zmk/features",
        "keymap": ROOT / "zmk/definitions/keymap.dtsi",
        "layout_data": ROOT / "zmk/definitions/layouts/romak.dtsi",
        "keymap_rel": Path("definitions/keymap.dtsi"),
        "snapshot": SNAPSHOT,
        "cpp_flags": [],
    },
    "caster": {
        "definitions": ROOT / "zmk/definitions",
        "features": ROOT / "zmk/features",
        "keymap": ROOT / "zmk/definitions/keymap.dtsi",
        "layout_data": ROOT / "zmk/definitions/layouts/caster.dtsi",
        "keymap_rel": Path("definitions/keymap.dtsi"),
        "snapshot": Path(__file__).with_name("keymap.caster.snapshot.jsonl"),
        # The same devicetree preprocessor flag scripts/zmk.sh gives west.
        "cpp_flags": ["-DDTS_EXTRA_CPPFLAGS=-DLAYOUT_CASTER"],
    },
}
UNSAFE = {"bootloader", "sys_reset"}


def validate_layout(layout):
    if not layout:
        raise SystemExit("Missing layout value; supported layouts: romak (default), caster.")
    try:
        return LAYOUTS[layout]
    except KeyError:
        raise SystemExit(f"Unknown layout: '{layout}'. Supported layouts: romak (default), caster.") from None


def snapshot_path(layout="romak"):
    return validate_layout(layout)["snapshot"]


def layers(layout="romak"):
    paths = validate_layout(layout)
    keymap = paths["keymap"].read_text()
    layout_macros = re.findall(
        r"^#define\s+(LAYOUT_[A-Z0-9_]+)\s+(.+)$",
        paths["layout_data"].read_text(),
        re.M,
    )
    for name, bindings in layout_macros:
        keymap = re.sub(rf"\b{name}\b", bindings, keymap)
    return [
        (name, display, re.findall(r"&[^&]+", body))
        for name, display, body in re.findall(
            r'(\w+_layer)\s*\{\s*display-name\s*=\s*"([^"]+)";\s*bindings\s*=\s*<(.*?)>;',
            keymap, re.S,
        )
    ]


def hold_taps(layout="romak"):
    features = "\n".join(path.read_text() for path in validate_layout(layout)["features"].glob("*.dtsi"))
    names = {"mt", "lt", "hlt", "hsk", "sentence_alpha2"}
    names.update(re.findall(r"(?:LAYERTAP_TP|MODTAP_TP|TAPHOLD_TP|COMBO_MUST_TAP)\(\s*(\w+)", features))
    names.update(re.findall(r'(\w+):\s*\w+\s*\{\s*compatible\s*=\s*"zmk,behavior-hold-tap"', features))
    return names


def fixture(directory, layout="romak"):
    """Keep the production definitions verbatim; append only test controls."""
    paths = validate_layout(layout)
    source = directory / "source"
    shutil.copytree(paths["definitions"], source / "definitions", dirs_exist_ok=True)
    shutil.copytree(paths["features"], source / "features", dirs_exist_ok=True)
    all_layers = layers(layout)
    hold_behaviors = hold_taps(layout)
    count = len(all_layers)
    marker, reset, wait = 36 + count, 37 + count, 38 + count
    controls = " ".join(f"&to {index}" for index in range(count))
    controls += " &test_marker 1 &test_reset &none"
    reset_bindings = "&test_marker 0 &vim_off " + " ".join(f"&lock_off {index}" for index in range(1, count)) + " &kp F23"
    text = (
        '#include <behaviors.dtsi>\n#include <dt-bindings/zmk/keys.h>\n'
        '#include <dt-bindings/zmk/bt.h>\n#include <dt-bindings/zmk/kscan_mock.h>\n'
        f'#include "{source / paths["keymap_rel"]}"\n'
        '/ { behaviors { test_marker: test_marker { compatible = "test,keymap-marker"; #binding-cells = <1>; }; '
        'test_reset: test_reset { compatible = "zmk,behavior-macro"; '
        '#binding-cells = <0>; wait-ms = <0>; tap-ms = <0>; '
        f'bindings = <{reset_bindings}>; }}; }}; }};\n'
    )
    for name, _, bindings in all_layers:
        text += f'&{{/keymap/{name}}} {{ bindings = <{" ".join(bindings)} {controls}>; }};\n'
    events, cases, focused = [], [], {}

    def tap(position, delay=10, release_delay=10):
        events.extend((f"ZMK_MOCK_PRESS(0,{position},{delay})", f"ZMK_MOCK_RELEASE(0,{position},{release_delay})"))

    def start(name, expected):
        cases.append("behavior/" + name)
        focused[cases[-1]] = expected
        tap(reset)
        tap(36)  # base layer
        tap(marker)

    def finish():
        # Give all queued tap-holds/macros/sticky state time to finish.
        tap(wait, release_delay=1600)

    dot, space, a, b, shifted_a = (7, 0x37, 0), (7, 0x2C, 0), (7, 4, 0), (7, 5, 0), (7, 4, 2)
    # The positions of a, b and the magic key differ per layout; everything the
    # scenarios press on the thumbs and the shared layers is the same.
    caster = layout == "caster"
    A, B, MAGIC = (18, 26, 23) if caster else (17, 1, 26)
    for name, extra in (("sentence", []), ("sentence ignores shift", [34]), ("sentence ignores repeated shift", [34, 34])):
        start(name, [dot, space, shifted_a, b])
        for position in [28, 32, *extra, A, B]:
            tap(position)
        finish()
    start("sentence repeat", [dot, space, shifted_a, (7, 0x0B, 0)])
    for position in [28, 32, A, 31]:
        tap(position)
    finish()
    start("sentence number hold", [dot, space, (7, 0x24, 0), a])
    tap(28)
    tap(32)
    events.append("ZMK_MOCK_PRESS(0,32,200)")
    tap(6)
    events.append("ZMK_MOCK_RELEASE(0,32,10)")
    tap(A)
    finish()
    start("sentence accent", [dot, space, (7, 0x34, 0), (7, 0xE1, 0), a, b])
    for position in [28, 32, 33, A, B]:
        tap(position)
    finish()
    start("sentence num word", [dot, space, (7, 0x24, 0), space, a])
    tap(28)
    tap(32)
    events.extend(["ZMK_MOCK_PRESS(0,21,10)", "ZMK_MOCK_PRESS(0,22,10)", "ZMK_MOCK_RELEASE(0,21,10)", "ZMK_MOCK_RELEASE(0,22,10)"])
    for position in [6, 32, A]:
        tap(position)
    finish()
    # A sticky shift is not spent by the Alpha 2 thumb, so it used to be
    # released while the shifted layer's RS(V) was still down.
    start("sticky shift alpha2 magic", [(7, 0xE1, 0), (7, 0x19, 0x20)] * 2)
    for position in [34, 33, 23] * 2:
        tap(position)
    finish()
    start("magic vowel", [a, (7, 0x19, 0)])
    tap(A)
    tap(MAGIC)
    finish()
    start("alternate repeat", [a, (7, 0x0B, 0)])
    tap(A)
    tap(31)
    finish()
    # The alternate repeat key (L1, 31) after the letters Magic Caster gives rules to: A→H, Y→C,
    # shifted I→', V/X/J→Alpha 2, and the literal repeat after every other letter (MC-04, #47).
    # Romak's rules are pinned by test_alt_repeat.py and by its unchanged snapshot. Alpha 2 is R0
    # (33), where Y is at 10 and X at 3.
    if caster:
        shift_key, alpha2_key, alt_repeat = 34, 33, 31
        y, c = (7, 0x1C, 0), (7, 0x06, 0)
        start("alt repeat after a shifted a", [(7, 0xE1, 0), (7, 4, 0), (7, 0x0B, 0)])
        for position in [shift_key, A, alt_repeat]:
            tap(position)
        finish()
        start("alt repeat after a caps word a", [(7, 0xE1, 0), (7, 4, 0x20), (7, 0x0B, 0x20)])
        for position in [shift_key, shift_key, A, alt_repeat]:
            tap(position)
        finish()
        start("alt repeat after y types c", [y, c])
        for position in [alpha2_key, 10, alt_repeat]:
            tap(position)
        finish()
        # Caps word reaches the caps-case Alpha 2 (R0 on the caps layer): RS(Y), then RS(C).
        start("alt repeat after a caps word y types c", [(7, 0xE1, 0), (7, 0x1C, 0x20), (7, 0x06, 0x20)])
        for position in [shift_key, shift_key, alpha2_key, 10, alt_repeat]:
            tap(position)
        finish()
        start("alt repeat after a shifted i types an apostrophe", [(7, 0xE1, 0), (7, 0x0C, 0), (7, 0x34, 0), (7, 0x2C, 0)])
        for position in [shift_key, 19, alt_repeat]:
            tap(position)
        finish()
        start("alt repeat after a caps word i types an apostrophe", [(7, 0xE1, 0), (7, 0x0C, 0x20), (7, 0x34, 0), (7, 0x2C, 0)])
        for position in [shift_key, shift_key, 19, alt_repeat]:
            tap(position)
        finish()
        start("alt repeat after an accent types x", [(7, 0x35, 2), (7, 4, 0), (7, 0x1B, 0)])  # ã, then x
        for position in [alpha2_key, 6, alt_repeat]:
            tap(position)
        finish()
        start("alt repeat after a caps word x arms the caps Alpha 2", [(7, 0xE1, 0), (7, 0x1B, 0x20), (7, 0x34, 0), (7, 0xE5, 0), (7, 4, 0)])  # X, then Á
        for position in [shift_key, shift_key, alpha2_key, 3, alt_repeat, 18]:
            tap(position)
        finish()
        start("alt repeat after a plain i is the literal repeat", [(7, 0x0C, 0), (7, 0x0C, 0)])
        for position in [19, alt_repeat]:
            tap(position)
        finish()
        start("alt repeat after x arms Alpha 2 for the next accent", [(7, 0x1B, 0), (7, 0x34, 0), (7, 4, 0)])  # x, then á
        for position in [alpha2_key, 3, alt_repeat, 18]:
            tap(position)
        finish()
        for letter, position, usage in (("h", 23, 0x0B), ("r", 13, 0x15), ("l", 3, 0x0F), ("g", 1, 0x0A), ("s", 11, 0x16)):
            start(f"alt repeat after {letter} is the literal repeat", [(7, usage, 0), (7, usage, 0)])
            for key in [position, alt_repeat]:
                tap(key)
            finish()
    start("caps word", [(7, 0xE1, 0), (7, 4, 0x20), (7, 5, 0x20)])
    for position in [34, 34, A, B]:
        tap(position)
    finish()
    start("media hold", [(7, 0x2B, 0)])
    events.append("ZMK_MOCK_PRESS(0,34,200)")
    tap(6)  # Tab on MEDIA (its hold is Shift+Tab)
    events.append("ZMK_MOCK_RELEASE(0,34,10)")
    finish()
    start("navigation hold", [(7, 0x50, 0)])
    events.append("ZMK_MOCK_PRESS(0,31,200)")
    tap(16)  # Left on NAV
    events.append("ZMK_MOCK_RELEASE(0,31,10)")
    finish()

    # The typing copy of the base layout above MEHS (ALPHA1_CP). MEHS is layer
    # 8, so &to MEHS is position 36 + 8. On MEHS a is Meh+A; on the copy it is
    # a plain a, which tells the two layers apart.
    mehs, nav_left, meh_a, enter, esc = 44, (7, 0x50, 0), (7, 4, 7), (7, 40, 0), (7, 41, 0)

    def chord(*positions):
        events.extend(f"ZMK_MOCK_PRESS(0,{position},10)" for position in positions)
        events.extend(f"ZMK_MOCK_RELEASE(0,{position},10)" for position in positions)

    for name, thumb in (("left", 31), ("right", 34)):
        start(f"mehs {name} outer thumb tap opens the typing copy", [a, b])
        for position in [mehs, thumb, A, B]:
            tap(position)
        finish()
    start("mehs typing copy keeps NUM", [(7, 0x24, 0), a])
    for position in [mehs, 31]:
        tap(position)
    events.append("ZMK_MOCK_PRESS(0,32,200)")
    tap(6)  # N7 on NUM
    events.append("ZMK_MOCK_RELEASE(0,32,10)")
    tap(A)
    finish()
    start("mehs typing copy keeps NAV", [nav_left, a])
    for position in [mehs, 31]:
        tap(position)
    events.append("ZMK_MOCK_PRESS(0,31,200)")
    tap(16)  # Left on NAV
    events.append("ZMK_MOCK_RELEASE(0,31,10)")
    tap(A)
    finish()
    start("mehs typing copy keeps base combos", [(7, 0x1B if caster else 0x0E, 0), a])
    for position in [mehs, 31]:
        tap(position)
    chord(2, 3)  # D+L is x on Caster, M+G is k on Romak: the chord of the layout
    tap(A)
    finish()
    meh_letter = [meh_a]
    start("mehs outer thumb hold opens NAV, not the copy", [nav_left, *meh_letter])
    tap(mehs)
    events.append("ZMK_MOCK_PRESS(0,31,200)")
    tap(16)
    events.append("ZMK_MOCK_RELEASE(0,31,10)")
    tap(A)
    finish()
    start("mehs typing copy survives Enter", [a, enter, a])
    for position in [mehs, 31, A]:
        tap(position)
    chord(17, 18, 33)
    tap(A)
    finish()
    start("mehs typing copy ends on Esc", [a, esc, *meh_letter])
    for position in [mehs, 31, A]:
        tap(position)
    chord(1, 2)
    tap(A)
    finish()
    start("mehs o+u is Backspace", [(7, 0x2A, 0)])
    tap(mehs)
    chord(7, 8)
    finish()

    # Arm BASE from SHORTS, release both pinkies, then hold a modifier through
    # the letter. The modifier press must not spend the sticky layer. BASE's
    # mod positions must stay the same regardless of ALT_OS.
    base_letters = {11: "S", 21: "F", 18: "A", 22: "M"} if caster else {11: "N", 21: "F", 18: "E", 22: "C"}
    base_cases = [
        (f"base one-shot {'macOS' if macos else 'Linux'} {mod_name} hold on {base_letters[position]}", macos, position, modifier)
        for position, modifier, mod_name in ((11, 0x01, "Ctrl"), (21, 0x0A, "Shift+GUI"), (18, 0x01, "Ctrl"), (22, 0x0A, "Shift+GUI"))
        for macos in (False, True)
    ]
    for name, macos, modifier_position, modifier in base_cases:
        start(name, {
            "letter": (7, 0x14),
            "held_mod": modifier,
        })  # Ctrl/Command+Q
        tap(38)  # VIM_NORMAL: Q exists only while BASE is active
        if macos:
            tap(37)  # ALT_OS
        events.append("ZMK_MOCK_PRESS(0,10,350)")  # hold left pinky for SHORTS
        events.extend(("ZMK_MOCK_PRESS(0,19,10)", "ZMK_MOCK_RELEASE(0,19,10)"))  # arm BASE
        events.append("ZMK_MOCK_RELEASE(0,10,10)")  # release SHORTS pinky
        events.append(f"ZMK_MOCK_PRESS(0,{modifier_position},350)")
        events.extend(("ZMK_MOCK_PRESS(0,0,10)", "ZMK_MOCK_RELEASE(0,0,10)"))  # Q on BASE
        events.append(f"ZMK_MOCK_RELEASE(0,{modifier_position},10)")
        finish()

    if caster:
        names = [layer for layer, _, _ in all_layers]

        def go(layer):  # &to: that layer on top of the default one, nothing else
            tap(36 + names.index(layer))

        q, u, o, e, h, v, r, s, t = (7, 0x14, 0), (7, 0x18, 0), (7, 0x12, 0), (7, 8, 0), (7, 0x0B, 0), (7, 0x19, 0), (7, 0x15, 0), (7, 0x16, 0), (7, 0x17, 0)
        tilde, grave, apostrophe = (7, 0x35, 2), (7, 0x35, 0), (7, 0x34, 0)
        cedilla = (7, 0x36, 0x40)  # AltGr+comma on Linux

        # Alpha 2 is one tap away on R0 and reached from the base layer.
        for name, keys, expected in (
            ("caster alpha2 qu", [33, 2], [q, u]),
            ("caster alpha2 a tilde", [33, 6], [tilde, a]),
            ("caster alpha2 o acute", [33, 7], [apostrophe, o]),
            ("caster alpha2 o tilde", [33, 16], [tilde, o]),
            ("caster alpha2 literal repeat", [A, 33, 34], [a, a]),
            ("caster alpha2 V* after a is h", [A, 33, 23], [a, h]),
            ("caster H* defaults to h", [MAGIC], [h]),
            # Alpha 3, the one-shot layer after ç.
            ("caster cedilla a tilde", [33, 22, 6], [cedilla, tilde, a]),
            ("caster cedilla o tilde", [33, 22, 16], [cedilla, tilde, o]),
            ("caster cedilla falls through to a", [33, 22, A], [cedilla, a]),
            ("caster cedilla falls through to o", [33, 22, 7], [cedilla, o]),
            ("caster cedilla falls through to u", [33, 22, 8], [cedilla, u]),
            ("caster cedilla falls through to comma", [33, 22, 27], [cedilla, (7, 0x36, 0)]),
            ("caster cedilla falls through to dot", [33, 22, 28], [cedilla, dot]),
            # L1 re-arms Alpha 2 under the one-shot: the o that fell through is now ó.
            ("caster cedilla L1 reactivates Alpha 2", [33, 22, 31, 7], [cedilla, apostrophe, o]),
            ("caster typing continues after cedilla", [33, 22, A, A], [cedilla, a, a]),
        ):
            start(name, expected)
            for position in keys:
                tap(position)
            finish()

        # The same transitions on the shifted and caps-case layers.
        for layer, suffix in (("shifted_alpha2_layer", "shifted"), ("case_alpha2_layer", "case")):
            shift_key = (7, 0xE1, 0) if suffix == "shifted" else (7, 0xE5, 0)
            start(f"caster {suffix} alpha2 cedilla a tilde", [(7, 54, 96), tilde, shift_key, a])
            go(layer)
            for position in (22, 6):
                tap(position)
            finish()

        # À is the right middle+ring home chord on every Alpha 2 layer.
        start("caster alpha2 a grave chord", [grave, a])
        tap(33)
        chord(17, 18)
        finish()
        for layer, suffix in (("shifted_alpha2_layer", "shifted"), ("case_alpha2_layer", "case")):
            shift_key = (7, 0xE1, 0) if suffix == "shifted" else (7, 0xE5, 0)
            start(f"caster {suffix} alpha2 a grave chord", [grave, shift_key, a])
            go(layer)
            chord(17, 18)
            finish()

        # A chord is two keys pressed within COMBO_TERM (30 ms); a slower roll types both letters.
        def slow_roll(*positions):
            events.extend(f"ZMK_MOCK_PRESS(0,{position},50)" for position in positions)
            events.extend(f"ZMK_MOCK_RELEASE(0,{position},10)" for position in positions)

        start("caster slow roll e a types both letters", [e, a])
        slow_roll(17, 18)
        finish()
        start("caster slow roll s t types both letters", [s, t])
        slow_roll(11, 12)
        finish()

        # The eight approved alpha chords, by the keys they press, in every typing state. Each
        # entry is (positions, letter usage, hold modifiers or None).
        chords = {
            "x": ((2, 3), 0x1B, None),      # D+L
            "j": ((12, 13), 0x0D, 0x06),    # T+R: Shift+Alt
            "v": ((22, 23), 0x19, None),    # M+H*
            "q": ((6, 7), 0x14, None),      # P+O
            "k": ((16, 17), 0x0E, 0x06),    # N+E: Shift+Alt
            "z": ((26, 27), 0x1D, None),    # B+comma
            "w": ((11, 12), 0x1A, 0x05),    # S+T: Ctrl+Alt
            "y": ((17, 18), 0x1C, 0x05),    # E+A: Ctrl+Alt
        }
        for letter, (positions, usage, _) in chords.items():
            for layer in ("default_layer", "alt_os_layer", "alpha1_cp_layer", "secondary_alternate_repeat_layer",
                          "vim_insert_layer", "vim_replace_layer", "vim_cmdline_layer"):
                start(f"caster chord {letter} on {layer.removesuffix('_layer')}", [(7, usage, 0)])
                go(layer)
                chord(*positions)
                finish()
            for layer in ("capsword_layer", "capsline_layer"):
                start(f"caster chord {letter} on {layer.removesuffix('_layer')}", [(7, usage, 0x20)])
                go(layer)
                chord(*positions)
                finish()
            start(f"caster chord {letter} on mehs", [(7, usage, 0x07)])  # Meh+letter
            go("mehs_layer")
            chord(*positions)
            finish()

        # Held past the tapping term, the chords with a physical hold give those modifiers and no letter,
        # whichever key is released first, and let go of every modifier. The caps and MEHS layers type
        # their letter without a hold, so the holds belong to the base typing states.
        for letter, (positions, usage, mods) in chords.items():
            if mods is None:
                continue
            for layer in ("default_layer", "alt_os_layer", "alpha1_cp_layer", "secondary_alternate_repeat_layer",
                          "vim_insert_layer", "vim_replace_layer", "vim_cmdline_layer"):
                for order, release in (("first key first", positions), ("second key first", positions[::-1])):
                    start(f"caster chord {letter} hold on {layer.removesuffix('_layer')} releases {order}", {"held": mods})
                    go(layer)
                    events.append(f"ZMK_MOCK_PRESS(0,{positions[0]},10)")
                    events.append(f"ZMK_MOCK_PRESS(0,{positions[1]},350)")
                    events.extend(f"ZMK_MOCK_RELEASE(0,{position},10)" for position in release)
                    finish()

        # Letter chords on the vim command layers keep their vim outputs (no letter combo applies there).
        for name, positions, expected in (
            ("grave", (2, 3), [grave]),
            ("m", (12, 13), [(7, 0x10, 0)]),
            ("z", (11, 12), [(7, 0x1D, 0)]),
        ):
            start(f"caster vim normal chord {name}", expected)
            tap(38)
            chord(*positions)
            finish()

        # Symbols: the pinkies tap ; and the Vim colon and hold Functions and Macros. Layer
        # indexes follow keymap.dtsi (FUNCTIONS is 28, MACROS 29).
        semicolon, colon, end = (7, 0x33, 0), (7, 0x33, 2), (7, 0x4D, 0)
        at, f7, o_key, esc_key = (7, 0x1F, 2), (7, 0x40, 0), (7, 0x12, 0), (7, 0x29, 0)

        def hold_pinky(position, key):  # hold a pinky of the current layer, tap `key` on the layer it opens
            events.append(f"ZMK_MOCK_PRESS(0,{position},350)")
            tap(key)
            events.append(f"ZMK_MOCK_RELEASE(0,{position},10)")

        for name, layer, keys, expected in (
            ("left pinky taps a semicolon", "symbols_layer", [10], [semicolon]),
            ("bottom left pinky taps a semicolon", "symbols_layer", [20], [semicolon]),
            ("right pinky taps a colon", "symbols_layer", [19], [colon]),
            ("bottom right pinky taps a colon", "symbols_layer", [29], [colon]),
            ("copy left pinky taps a semicolon", "symbols_copy_layer", [10], [semicolon]),
            ("copy right pinky taps a colon", "symbols_copy_layer", [19], [colon]),
            ("at sign on the right ring", "symbols_layer", [8], [at]),
            ("underscore stays on alpha 2 L0", "alpha2_layer", [32], [(7, 0x2D, 2)]),
        ):
            start(f"caster symbols {name}", expected)
            go(layer)
            for position in keys:
                tap(position)
            finish()
        start("caster symbols left pinky hold opens functions", [f7])
        go("symbols_layer")
        hold_pinky(10, 6)  # F7
        finish()
        start("caster symbols right pinky hold opens macros", [o_key, esc_key])
        go("symbols_layer")
        hold_pinky(19, 7)  # O, Esc
        finish()
        start("caster symbols pinky holds type nothing themselves", [])
        go("symbols_layer")
        for position in (10, 20, 19, 29):
            events.append(f"ZMK_MOCK_PRESS(0,{position},350)")
            events.append(f"ZMK_MOCK_RELEASE(0,{position},10)")
        finish()

        # Comma+dot: tap ; (Shift+tap :), hold appends ;. The Shift+hold append-colon is a proposal:
        # End must not carry the Shift, and no modifier may stay down.
        start("caster semicolon combo taps a semicolon", [semicolon])
        chord(27, 28)
        finish()
        for order, release in (("first key first", (27, 28)), ("second key first", (28, 27))):
            start(f"caster semicolon combo holds append semicolon releasing {order}", [end, semicolon])
            events.extend(["ZMK_MOCK_PRESS(0,27,10)", "ZMK_MOCK_PRESS(0,28,350)"])
            events.extend(f"ZMK_MOCK_RELEASE(0,{position},10)" for position in release)
            finish()
        start("caster semicolon combo with shift taps a colon", {"keys": [(7, 0xE1, 0, 0), (7, 0x33, 2, 0)]})
        events.append("ZMK_MOCK_PRESS(0,13,350)")  # hold R: Shift
        chord(27, 28)
        events.append("ZMK_MOCK_RELEASE(0,13,10)")
        finish()
        start("caster semicolon combo with shift held appends a colon", {"keys": [(7, 0xE1, 0, 0), (7, 0x4D, 0, 0), (7, 0x33, 2, 0)]})
        events.append("ZMK_MOCK_PRESS(0,13,350)")  # hold R: Shift
        events.extend(["ZMK_MOCK_PRESS(0,27,10)", "ZMK_MOCK_PRESS(0,28,350)", "ZMK_MOCK_RELEASE(0,27,10)", "ZMK_MOCK_RELEASE(0,28,10)"])
        events.append("ZMK_MOCK_RELEASE(0,13,10)")
        finish()

        # Vim: the right pinky colon opens the command line from the command layers (NUM is held
        # on L0, then SYM on R0), and the comma+dot combo keeps its tap and append-; there.
        start("caster vim normal right pinky colon opens the command line", {"presses": [colon], "layer_on": 7})
        tap(38)
        events.append("ZMK_MOCK_PRESS(0,32,300)")
        events.append("ZMK_MOCK_PRESS(0,33,300)")
        tap(19)
        events.extend(["ZMK_MOCK_RELEASE(0,33,10)", "ZMK_MOCK_RELEASE(0,32,10)"])
        finish()
        start("caster vim normal right pinky colon on the symbols copy opens the command line", {"presses": [colon], "layer_on": 7})
        tap(38)
        events.append("ZMK_MOCK_PRESS(0,31,300)")  # NAV on L1
        events.append("ZMK_MOCK_PRESS(0,33,300)")  # SYM_CP on R0
        tap(19)
        events.extend(["ZMK_MOCK_RELEASE(0,33,10)", "ZMK_MOCK_RELEASE(0,31,10)"])
        finish()
        start("caster vim normal comma dot combo taps a semicolon", [semicolon])
        tap(38)
        chord(27, 28)
        finish()
        start("caster vim normal comma dot combo holds append semicolon", [end, semicolon])
        tap(38)
        events.extend(["ZMK_MOCK_PRESS(0,27,10)", "ZMK_MOCK_PRESS(0,28,350)", "ZMK_MOCK_RELEASE(0,27,10)", "ZMK_MOCK_RELEASE(0,28,10)"])
        finish()

        # Vim: REPLACE types the Caster base, INSERT and CMDLINE keep Ctrl+C.
        start("caster vim replace types the base letters", [r, a])
        tap(38)  # VIM_NORMAL
        tap(13, release_delay=300)  # r; let its macro arm REPLACE
        tap(A)
        finish()
        for layer in ("vim_insert_layer", "vim_cmdline_layer"):
            start(f"caster {layer.split('_')[1]} ctrl+c on the c pinky returns to NORMAL", {"presses": [(7, 0xE0, 0), (7, 6, 0)], "layer_on": 2})
            go(layer)
            events.append("ZMK_MOCK_PRESS(0,11,350)")  # Ctrl on the s home key
            tap(10)
            events.append("ZMK_MOCK_RELEASE(0,11,10)")
            finish()

    for index, (name, _, bindings) in enumerate(all_layers):
        for position, binding in enumerate(bindings):
            behavior = binding.split()[0].removeprefix("&")
            if behavior in UNSAFE:
                continue
            cases.append(f"{name}/{position:02d} {binding.strip()}")
            tap(reset)
            tap(36 + index)
            tap(marker)
            # Let macros, leader timeouts, and sticky state settle before the
            # next marker. This is simulated time, not wall-clock sleeping.
            tap(position, release_delay=1600)
            if behavior in hold_behaviors:
                cases.append(f"{name}/{position:02d} hold {binding.strip()}")
                tap(reset)
                tap(36 + index)
                tap(wait, release_delay=300)  # satisfy require-prior-idle
                tap(marker)
                tap(position, delay=350, release_delay=1600)
    tap(reset)
    text += f'&kscan {{ rows = <1>; columns = <{39 + count}>; events = <{" ".join(events)}>; }};\n'
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "native_sim.keymap").write_text(text)
    (directory / "native_sim.conf").write_text("CONFIG_ZMK_POINTING=y\n")
    return cases, focused


def shift_kept(group):
    """Hosts may type a shifted key lowercase if its shift drops mid-press."""
    held = set()
    for event in group:
        if event[0] == "pressed" and event[3] & 0x22 and event[2] < 0xE0:
            held.add(event[2])
        elif event[0] == "released":
            held.discard(event[2])
        elif event[0] == "mods" and held and not event[1] & 0x22:
            return False
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zmk-app", type=Path, required=True)
    parser.add_argument("--modules-dir", type=Path, required=True)
    parser.add_argument("--build-dir", type=Path, required=True)
    parser.add_argument("--layout", default="romak")
    parser.add_argument("--update", action="store_true")
    args = parser.parse_args()
    validate_layout(args.layout)
    if args.layout == "caster":
        print("NOTE: layout 'caster' is the ZMK port of Magic Caster; the QMK port is pending (#49).")
    app, build = args.zmk_app.resolve(), args.build_dir.resolve()
    config = build / "config"
    cases, focused = fixture(config, args.layout)
    defaults = re.search(r"^DEF_MODULES=\((.*?)\)$", (ROOT / "scripts/zmk.sh").read_text(), re.M)[1].split()
    modules = [args.modules_dir.resolve() / name for name in defaults] + [ROOT / "zmk/tests/native"]
    command = ["west", "build", "-s", str(app), "-d", str(build / "firmware"), "-b", "native_sim//zmk_test_mock", "--", f"-DZMK_CONFIG={config}", f"-DZMK_EXTRA_MODULES={';'.join(map(str, modules))}", "-DCONFIG_ASSERT=y", *validate_layout(args.layout)["cpp_flags"]]
    with (build / "build.log").open("w") as log:
        result = subprocess.run(command, cwd=app, stdout=log, stderr=subprocess.STDOUT)
    if result.returncode:
        raise SystemExit(f"Native keymap build failed; see {build / 'build.log'}")
    result = subprocess.run([str(build / "firmware/zephyr/zmk.exe"), "-no-rt"], text=True, capture_output=True, check=True, timeout=120)
    (build / "events.log").write_text(result.stdout + result.stderr)
    groups, active = [], False
    for line in result.stdout.splitlines():
        if "KEYMAP_RESET" in line:
            active = False
        elif "KEYMAP_CASE" in line:
            groups.append([])
            active = True
        elif active:
            match = re.search(r"hid_listener_keycode_(pressed|released): usage_page 0x([0-9A-Fa-f]+) keycode 0x([0-9A-Fa-f]+) implicit_mods 0x([0-9A-Fa-f]+) explicit_mods 0x([0-9A-Fa-f]+)", line)
            if match:
                state, *values = match.groups()
                groups[-1].append([state, *(int(value, 16) for value in values)])
            else:
                match = re.search(r"set_layer_state: layer_changed: layer (\d+) state (\d+) locked (\d+)", line)
                if match:
                    groups[-1].append(["layer", *(int(value) for value in match.groups())])
                match = re.search(r"Modifiers set to 0x([0-9A-Fa-f]+)", line)
                if match:
                    groups[-1].append(["mods", int(match[1], 16)])
                match = re.search(r"Mouse (buttons|movement|scroll) set to (.*)$", line)
                if match:
                    groups[-1].append(["mouse", *match.groups()])
    if len(groups) != len(cases):
        raise SystemExit(f"Expected {len(cases)} binding markers, got {len(groups)}; see {build / 'events.log'}")
    failures = []
    for name, group in zip(cases, groups):
        if name in focused:
            expected = focused[name]
            pressed = [tuple(event[1:4]) for event in group if event[0] == "pressed"]
            if isinstance(expected, dict) and "presses" in expected:
                layer_on = [event for event in group if event[0] == "layer" and event[1] == expected["layer_on"] and event[2] == 1]
                if pressed != expected["presses"] or not layer_on:
                    failures.append(name)
                    print(f"FAIL {name}\n  expected {expected}\n  actual   {pressed} layers {[e for e in group if e[0] == 'layer']}")
            elif isinstance(expected, dict) and "held" in expected:
                # A chord's physical hold: its modifiers go down together, no letter is typed and
                # every modifier is up again at the end.
                mods = [event[1] for event in group if event[0] == "mods"]
                letters = [event for event in pressed if event[0] == 7 and event[1] < 0xE0]
                if letters or not any(m & expected["held"] == expected["held"] for m in mods) or not mods or mods[-1] != 0:
                    failures.append(name)
                    print(f"FAIL {name}\n  expected modifiers 0x{expected['held']:02x} held and released with no letter; presses {pressed} mods {mods}")
            elif isinstance(expected, dict) and "keys" in expected:
                # Exact presses with the modifiers held when each went out (the host applies both the
                # key's own and these), and no modifier left down at the end.
                keys, active = [], 0
                for event in group:
                    if event[0] == "mods":
                        active = event[1]
                    elif event[0] == "pressed":
                        keys.append((event[1], event[2], event[3], active))
                mods = [event[1] for event in group if event[0] == "mods"]
                if keys != expected["keys"] or (mods and mods[-1] != 0):
                    failures.append(name)
                    print(f"FAIL {name}\n  expected {expected['keys']} with no modifier left down\n  actual   {keys} mods {mods}")
            elif isinstance(expected, dict):
                active_mods = 0
                modifier_held_for_letter = False
                for event in group:
                    if event[0] == "mods":
                        active_mods = event[1]
                    elif event[0] == "pressed" and tuple(event[1:3]) == expected["letter"]:
                        modifier_held_for_letter = (
                            active_mods & expected["held_mod"] == expected["held_mod"]
                        )
                if not modifier_held_for_letter:
                    failures.append(name)
                    print(
                        f"FAIL {name}\n  expected Q with modifier "
                        f"0x{expected['held_mod']:02x}; presses were {pressed}"
                    )
            elif pressed != expected:
                failures.append(name)
                print(f"FAIL {name}\n  expected {expected}\n  actual   {pressed}")
            elif not shift_kept(group):
                failures.append(name)
                print(f"FAIL {name}\n  a shifted key lost its shift while still held")
    if failures:
        raise SystemExit(f"{len(failures)} focused keymap scenarios failed; see {build / 'events.log'}")
    actual = "".join(json.dumps({"case": name, "events": events}, ensure_ascii=False) + "\n" for name, events in zip(cases, groups))
    (build / "keymap.actual.jsonl").write_text(actual)
    snapshot = snapshot_path(args.layout)
    if args.update:
        snapshot.write_text(actual)
        print(f"Updated {snapshot}: {len(cases)} bindings across {len(layers(args.layout))} layers.")
    elif snapshot.read_text() != actual:
        print("".join(difflib.unified_diff(snapshot.read_text().splitlines(True), actual.splitlines(True), fromfile=str(snapshot), tofile="actual")))
        raise SystemExit(f"Keymap HID snapshot differs; see {build / 'keymap.actual.jsonl'}")
    else:
        print(f"PASS: {len(cases)} bindings across all {len(layers(args.layout))} layers; HID snapshots match.")


if __name__ == "__main__":
    main()
