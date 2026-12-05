# Romak and Magic Caster: validation of both layouts

What was checked for **both** layouts (Romak, the default, and Magic Caster) and what was not. Everything here is simulation, host test or firmware build. Nothing was flashed or typed on a physical keyboard.

Run on a branch of `feature/magic-caster` that already has MC-01 to MC-07 (#44 to #50); the diagrams and documentation are MC-08 (#51). Romak's expectations are unchanged: `zmk/tests/keymap.snapshot.jsonl` and every Romak assertion are as they were; Caster has its own `keymap.caster.snapshot.jsonl`.

## Automated checks

| Check | Command | Romak | Caster |
| --- | --- | --- | --- |
| Fast contracts (layers, positions, combos, build scripts, docs) | `python3 -m unittest discover -s zmk/tests -v` | pass | pass |
| Native ZMK production keymap (taps and holds of every binding, focused scenarios, sentence-case module) | `scripts/test-zmk.sh --layout <layout>` in the toolchain container | pass, 1363 bindings, snapshot matches | pass, 1565 bindings, snapshot matches |
| QMK host tests (base, Vim, layout tables, behavior) | `scripts/test-qmk-{base,vim,layout,behavior}.sh` (each runs both layouts) | pass | pass |
| Diagrams and docs (drawings equal to the layout bindings, `draw.sh` calls, links and images) | `python3 -m unittest discover -s zmk/tests -v` (`test_diagrams.py`, `test_draw.py`, `test_docs.py`; needs PyYAML) | pass | pass |
| Diagram rendering | `scripts/draw.sh [--layout caster]` in the toolchain container | not re-run (the PNGs are unchanged; the script's Romak calls are pinned with stub tools) | rendered, 13 PNGs in `docs/img/diagrams/caster`, looked at by eye |
| QMK firmware | `scripts/qmk.sh all [--layout caster]` | BM40 27264/28672 B, XD75 28326/28672 B | BM40 27380/28672 B, XD75 28442/28672 B (230 B free) |

The Caster differences are pinned once, in `LayoutParityTests` (`zmk/tests/test_caster.py`): every other layer, position and combo (keys and layers) is equal on both layouts, so a dropped capability or an unlisted difference fails the suite. Intentional differences, for the owner's review:

- the base, Vim Replace, MEHS, ALPHA1_CP, Caps Word and Caps Line alpha positions (15 each) and the Vim Insert and Cmdline pinky positions (Ctrl+C layer tap moved to the new pinky keys);
- Alpha 2 and its shifted and case copies (12 positions), the Ç extension layers (7);
- Symbols and its copy (5 positions: `@`, the `;` pinky holding Functions, the `:` pinky holding Macros);
- the combo outputs of 19 combos (the J, K, Q, W, X and Z chords, each with its shifted and Meh variant, and `cb_semi`); their keys and layers are identical.

## Firmware builds

`scripts/b.sh <keyboard> -c --layout <layout>`, or the QMK script, built every target of a row; "built" means every firmware file of that row was produced. Rows marked "not run" were not built for either layout and are not covered by this validation.

| Keyboard | Targets | Romak | Caster |
| --- | --- | --- | --- |
| `all` | every row below | not run | not run |
| `reset` | settings reset | not run | not run |
| `rommana` | central left, peripherals, dongle display | not run | not run |
| `wired_rommana` | wired left and right | not run | not run |
| `diamond` | central left, dongle with display, both peripherals | built | built |
| `wired_diamond` | wired left and right | built | built |
| `choc_diamond` | central left, dongle with display, both peripherals | not run | not run |
| `prisma` | central left, central dongle, both peripherals | built | built |
| `prisma-dongle` | central dongle and both peripherals | built | built |
| `prisma-dongle-oled` | central dongle with OLED | built | built |
| `prisma-trackball` | peripheral trackball | built | built |
| `prisma-trackpad` | peripheral trackpad | built | built |
| `prisma-trackball-standalone` | standalone trackball | built | built |
| `prisma-trackpad-standalone` | standalone trackpad | built | built |
| `zen` | Corneish Zen, with and without dongle | not run | not run |
| `dilemma` | central left, both peripherals, relay dongle | built | built |
| `dilemma-dongle` | relay dongle, left and right peripherals | built | built |
| `bm40` | QMK BM40 | built | built |
| `xd75` | QMK XD75 | built | built |

Builds compile the real keymap for the board; they do not prove the board works. Display builds (`dongle_display`) were built, not shown on a screen.

CI (`.github/workflows/zmk-tests.yml`) runs the fast contracts and QMK host tests (both layouts each) and builds the QMK firmware for each layout and board. The native ZMK test and the ZMK board builds need the `zmk-toolchain` image and are run locally only.

## Private leader sequences

The private `zmk/secret.dtsi` is included through `__has_include` outside any layout switch. Checked locally with a throwaway, synthetic `secret.dtsi` (not committed and not the real one) holding one leader sequence: `wired_diamond` built for both layouts and the sequence is in the generated devicetree of each. The real private sequences were not read or run.

## HUD

**Verified (by tests, not on hardware).** The HUD signals layer changes and key positions of the shared 36-position model (`layer_signal` with `positions`, outside any layout switch, no protocol change). It sends no layer or key labels, so the firmware needs no layout identity. Layer ids, order and display names are identical for both layouts (`ParityTests` in `zmk/tests/test_diagrams.py`), so the layer the HUD names and the position it lights are the same on Romak and Caster. The dongle and OLED displays read the same display names, from the shared keymap.

**Downstream, not done here.** The HUD host draws labels from a keymap-drawer file named in its own config (`keymap:`), and the author's config points at `docs/img/diagrams/keymap-drawer/keymap-drawer.yaml`, which is Romak's and was not changed. For Caster legends it needs a complete Caster drawing, and the repository keeps only the overlay `keymap-drawer-caster.yaml`. `scripts/draw.sh --layout caster` writes the complete drawing to `tmp/keymap-drawer-caster.yaml`; pointing a HUD config at it (or at a committed copy) and running the HUD's `sync` is a change in the HUD configuration and in `rafaelromao/zmk-layer-hud`, tracked there, and its output was not run. Until then a Caster keyboard shows Romak's labels in the HUD while the layer names and lit positions stay right.

## Not verified

- Anything on a physical keyboard: matrix and physical position mapping, home-row mods, typing feel, chord timing against real typing.
- USB and BLE transport, pairing, dongle and split behavior, pointing devices and their reports, the displays, and the layer HUD on real hardware.
- Real hosts: Linux and macOS, OS detection, editors (VS Code, IntelliJ, Obsidian) and Vim mode host signals.
- CI of the new QMK build matrix, until its checks have run on the pull request.
- The HUD itself: its import of a Caster drawing and the legends it draws (see HUD above).
- The ZMK keyboards marked "not run" above.

## Manual checklist

On each layout, after flashing:

- [ ] Type a few sentences in English and Portuguese; check the alpha positions, Alpha 2 (`qu`, accents, Ç), repeat and magic keys.
- [ ] Hold each home-row mod (Ctrl, Alt, Shift, Gui) with another key; roll quickly through common words.
- [ ] Press the eight letter chords on Alpha 1, then on the typing variants; check no chord fires from a normal roll.
- [ ] Open Shortcuts, Navigation, Media, Numbers, Symbols, Functions and Macros; use clipboard and editing, programming symbols and arrows.
- [ ] MEHS in the editors you use; Vim normal, visual, change, replace and insert, and the Vim host signal.
- [ ] Smart locking and cancel, Caps Word and Caps Line, sticky shift, sentence case.
- [ ] On Linux and macOS: OS detection, Cmd and Ctrl shortcuts.
- [ ] Layer HUD follows every layer change, and a pressed key lights the right position.
- [ ] Wired builds type normally; wireless: pair, then with a dongle check the relay of layers and the display state.
- [ ] Display shows layers and status; the trackball or trackpad moves, clicks and scrolls.
- [ ] A private leader sequence works.
- [ ] USB and BLE: connect, switch, sleep and wake.
