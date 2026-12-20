# Keymap regression tests

## Fast checks (no firmware toolchain)

```sh
python3 -m unittest discover -s zmk/tests -v
```

These validate every layer's 36 positions, layer numbering, combo key positions
and layer references, sentence-case wiring, snapshot coverage, inert bindings,
and the expected HID letter/case for every direct letter binding.

Initialize the public sentence-case module before running tests on a fresh clone:
`git submodule update --init -- modules/rafaelromao/zmk-sentence-case`.

## Native ZMK integration

Inside the existing `init.sh` toolchain container, after its module cache has
been initialized by a firmware build:

```sh
scripts/test-zmk.sh
```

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

### Dilemma trackpad

`native_dilemma_pointer.py`, also run by `scripts/test-zmk.sh`, follows trackpad
input from the sensor to HID. `native_pinnacle/` is a test-only stand-in for the
Cirque Pinnacle on native_sim's emulated I2C bus, with an emulated data-ready
line: it answers the driver's register protocol and replays the relative
packets a scenario asks for. The right half's own trackpad node and driver
selection are read from the shield, the Dilemma's scrolling Pinnacle driver
reads the packets, and the shield's real listener files turn them into HID
reports under the production keymap. Test controls only toggle layers and
trigger packets; the navigation, shortcuts and media layers are also reached
with the real thumb and pinky holds.

Each packet is checked against the registers the driver wrote, the layers that
were active, and the exact HID movement, scroll and button output: base speed,
the one- and two-step layers alone and combined, highest-tier precedence,
restoration on release, large packets, wheel steps of both signs, and one
report per packet. The default base and step are 2/1 with taps off; this
build also enables the opt-in native scroll diagnostics and checks the
register readback, ADC configuration written, and nonzero wheel counters.
All builds use the Dilemma's hardware-validated 1x ADC attenuation.
Additional builds (diagnostics off) cover a neutral 1/1 step with inverted scrolling and taps enabled,
default steps with taps enabled, a fractional 3/2 step, and the maximum 4/1
step. Each build receives its base ratio, step ratio and scroll direction,
so the scenarios keep their numbers when `dilemma_config.h` is tuned. The run also fails if Zephyr's
Pinnacle driver no longer matches the file the Dilemma's copy was derived from.

The opt-in circular-scroll build instead replays absolute packets, verifies
the absolute feed and release-packet configuration, and checks signed wheel
output and layer-scaled pointer movement. The host C state-machine test
(`test_dilemma_circular.py`) exercises every starting quadrant, both
directions, angle wraparound, ring width, movement/gesture latching,
fractional motion, lift-off, and discontinuities. Physical gesture
responsiveness and coordinate orientation still need hardware validation.

The Bluetooth link between the halves is not part of it: the listener reads the
sensor directly, where the keyboard has ZMK's split input forwarding in between.
