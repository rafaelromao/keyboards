# Keymap regression tests

## Fast checks (no firmware toolchain)

```sh
python3 -m unittest discover -s zmk/tests -v
```

These validate every layer's 36 positions, layer numbering, combo key positions
and layer references, sentence-case wiring, snapshot coverage, inert bindings,
and the expected HID letter/case for every direct letter binding. They also
check the build-script layout selector contracts (`scripts/layout.sh`, `b.sh`,
`qmk*.sh`, `test-zmk.sh`) by running those scripts with stubbed tools. They run
for both layouts: `test_keymap.py` holds the contracts both snapshots share,
`test_caster.py` spells out each adapted Magic Caster layer (alpha, MEHS, Symbols) position by position and the eight letter chords per layer set,
`test_alt_repeat.py` pins the alternate repeat key's rules per layout (Romak's are
unchanged) and `test_alt_repeat_benchmark.py` keeps `scripts/alt-repeat-benchmark`
and `docs/magic-caster-alt-repeat-benchmark.md` consistent with the firmware;
`test_chord_frequency.py` does the same for `scripts/chord-frequency` and `docs/magic-caster-chords.md`.

`LayoutParityTests` (in `test_caster.py`) lists every reviewed difference between Romak and Caster: any other layer position or combo that differs, and any listed one that stops differing, fails. `test_validation_doc.py` keeps `docs/magic-caster-validation.md`, which separates what was built and simulated from what was never run on hardware, in line with the `b.sh` keyboard list.

`test_diagrams.py` keeps the keymap-drawer drawings of both layouts equal to the key bindings of `zmk/definitions/layouts/*.dtsi`: the legends and holds of every drawn key of Alpha 1, Alpha 2 (thumbs included), the shifted, Ç, Symbols (letters and symbols only; its thumbs are Romak's drawing) and MEHS layers, the thumbs of Alpha 1 and MEHS, the eight letter chords, the editor and Excalidraw diagrams (each action stays on its Meh letter, so the hosts need no change), and the layer ids, order and names the HUD sees. It needs PyYAML. `test_draw.py` runs `scripts/draw.sh` against stub tools: Romak keeps its paths, `--layout caster` merges `keymap-drawer-caster.yaml` and writes `docs/img/diagrams/caster`. `test_docs.py` checks that every relative link and image of the documentation resolves, that every Caster diagram is shown, and that both layouts, their build selection and their reports are documented. They do not render a diagram: that needs the toolchain container (`draw`, `draw --layout caster`), and the PNGs are checked by eye.

Initialize the public sentence-case module before running tests on a fresh clone:
`git submodule update --init -- modules/rafaelromao/zmk-sentence-case`.

## Native ZMK integration

Inside the existing `init.sh` toolchain container, after its module cache has
been initialized by a firmware build:

```sh
scripts/test-zmk.sh
# Or select a layout explicitly; romak is the default:
scripts/test-zmk.sh --layout romak
```

The native runner accepts `--layout`. `caster` builds the same production keymap
with `-DDTS_EXTRA_CPPFLAGS=-DLAYOUT_CASTER`, compares against its own
`keymap.caster.snapshot.jsonl`, and prints no pending-port note: the QMK port lives in `qmk/` and has its own host tests
(`scripts/test-qmk-*.sh`). Its focused
scenarios cover Alpha 2 (`qu`, accents, literal repeat, the magic keys), the Ç
transitions and fall-through, À, slow rolls that must not be eaten by a chord,
the eight alpha chords on every typing state, with their Shift+Alt and Ctrl+Alt
holds and both release orders, the MEHS chords, the Symbols pinkies (`;` and
Functions, the Vim colon and Macros), the comma+dot semicolon combo and its
Shift+hold append-colon proposal, Vim Replace/Insert/Cmdline, and the alternate
repeat key's approved rules (A→H, Y→C, shifted I→', V/X/J→Alpha 2, literal
repeat elsewhere). Regenerate a snapshot only for an intentional
change: `native_keymap.py --layout caster --update`.

The test runner builds and executes the **production keymap**, with all its
external modules. It taps every binding on every layer and also holds every
directly bound hold-tap, after satisfying its prior-idle requirement. The only
excluded positions are the two bootloader bindings. Test-only controls select
layers and delimit scenarios without emitting marker keycodes. Private
`secret.dtsi` is never copied into the fixture.

`keymap.snapshot.jsonl` records HID presses/releases, effective modifier updates,
layer transitions (including locks), and mouse button/movement/scroll output.
Focused scenarios independently assert sentence starts, redundant sticky shift,
numbers/Num Word, accented capitals, adaptive/repeat, caps word and Media/Nav
holds. The standalone sentence module additionally runs 54 edge-case scenarios,
including shared-behavior concurrency, release ordering and capacity overflow.
Native time runs uncoupled from wall time, so long timeouts remain fast.

For an intentional keymap change, regenerate snapshots with the same command
used in `scripts/test-zmk.sh` for `native_keymap.py`, adding `--update`. Inspect
the snapshot diff; do not accept it just to silence a regression. The normal
test command never updates expected output. Logs and actual output are saved
under `build/zmk-tests` (override with `ZMK_TEST_BUILD_DIR`).

These are firmware simulation tests, not host-application, USB/BLE transport,
physical matrix, or real hardware tests. They cover individual taps/holds and
the named interaction scenarios, not every possible simultaneous key sequence.
