# Dilemma

- [Optional headless dongle](#optional-headless-dongle)
- [Left OLED](#left-oled)
- [Trackpad](#trackpad): pointer speed, edge scrolling, driver
- [Settings](#settings)
- [Checks](#checks): what is automated and what still needs the keyboard

## Optional headless dongle

The normal `b dilemma` build keeps the left half as central. To move the central
role to a USB-powered nice!nano dongle without a battery or OLED, build all
three devices with:

```sh
b dilemma-dongle
```

This builds `dilemma_central_dongle`, `dilemma_peripheral_left` (OLED), and
`dilemma_peripheral_right` (Cirque). The right's input is still forwarded to the
central, where the existing pointer transforms and scaling run. `b dilemma -c`
also includes these optional artifacts. Flash all three matching roles; the
normal central-left firmware cannot be used as a dongle peripheral.

All OLED builds now use the `rafaelromao/zmk-dongle-display` fork. The original
widget screen and layout remain the default on both 128x32 and 128x64, including
on a peripheral OLED. The dongle relays host connectivity, all half batteries,
layer/name, modifiers, lock indicators and WPM; Bongo Cat animates on the OLED
half from that WPM. All original widget configuration options remain available.
Dilemma's peripheral-left shows the layer name with Bongo Cat and modifiers
disabled; these widgets can still be enabled individually, even on 128x32.
The compact text screen is opt-in only via
`CONFIG_ZMK_DONGLE_DISPLAY_STATUS_SCREEN=y`.
The Dilemma dongle uses `dongle_display_relay`, not `dongle_display`: no display
or local battery sampling is enabled on it. The Zen's separate optional dongle
setup and board-specific e-paper screens are unchanged.
The [module comparison](../../../../../../../docs/zmk-display-module-research.md) records the reviewed
alternatives and why the fork was extended.

**Pairing:** when changing central roles, reset settings on the dongle and both
halves, then pair the **left/OLED first** (power the right off until the left
has connected). Battery rows follow pairing order, not physical sides. If the OLED
is already source 1 instead, set
`CONFIG_ZMK_DONGLE_DISPLAY_STATUS_RECEIVERS=0x2` in
`dilemma_central_dongle.conf`. Resetting settings clears host bonds too, so
remove old host pairings and re-pair them. To switch back, flash central-left
plus peripheral-right, reset their settings, and pair again.
`b reset` builds the nice!nano settings-reset image; flash that before the
matching role firmware when clearing device settings.

`init.sh` automatically mounts `~/projects/zmk-dongle-display` read-only and
uses that local working tree when present, so unpublished module changes are
included. For another container setup, mount it manually and select it with:

```sh
# Mount ~/projects/zmk-dongle-display as /display-module in the build container.
ZMK_DONGLE_DISPLAY_MODULE=/display-module bash scripts/b.sh dilemma-dongle
```

`scripts/zmk.sh -m` accepts absolute local module paths without fetching or
checking them out. For an initialized toolchain/module cache, run
`ZMK_DONGLE_DISPLAY_MODULE=/display-module bash scripts/validate-displays.sh`
inside the container to build all seven affected OLED/receiver targets and
verify generated Dilemma roles. This does not flash devices or measure battery
life; OLED blanking and both peripheral sleep settings remain enabled.

After flashing, verify that both halves report batteries, powering the right
off changes `P2` to disconnected, the Cirque still moves/scrolls correctly,
and host output/profile changes appear on the left OLED. Also check that the
OLED blanks after a minute idle and wakes on a left key. Battery-life gains
and physical OLED/BLE operation still need testing on the actual hardware.

## Left OLED

The left half shows the same screen whether it is the central (`b dilemma`) or
a peripheral of the dongle (`b dilemma-dongle`): output and profile, the layer
name, and two battery rows, with Bongo Cat and the modifier widget off. One
renderer in the display module draws both; only the source of the status
differs. The central reads its own state, the peripheral receives it from the
dongle.

What is the same by construction, and checked on every validation build: every
generated display, LVGL and widget option of the two roles, except the two that
select the status source.

What differs, on purpose:

- **Battery rows.** As the central, the first row is the left half's own
  battery and the second the right half's. `CONFIG_ZMK_DONGLE_DISPLAY_DONGLE_BATTERY`
  is the module's name for "the central's own battery": there is no dongle row.
  Behind the dongle the rows follow pairing order (see Pairing above), which
  gives left then right when the left is paired first.
- **Waking the screen.** Both blank after 60 s idle. The central wakes on
  activity from either half; the peripheral wakes on its own keys.
- **Sleep.** The central left half never deep sleeps (it holds the layer
  state); as a peripheral it sleeps after an hour like the right half.

## Trackpad

The Cirque trackpad is on the right half. Its events travel over the split
link to the central (the left half, or the dongle), where
`dilemma_glidepoint_listener.dtsi` turns them into pointer movement.

### Pointer speed

Movement is rotated to match how the sensor is mounted and scaled by a
configurable base ratio (default 2/1, or 2x). A separate configurable step
(default 2/1, or 2x) increases it on selected layers:

| Active layer(s) | Speed relative to normal | Total scale vs. raw sensor |
| --- | --- | --- |
| No accelerated layer | 1x | 2x |
| `NAV`, `NAV_CP`, `SHORTS`, `MEDIA`, `NUM`, `NUM_CP`, `SYM`, `SYM_CP` | 1 step (2x) | 4x |
| `TEXT`, `FUN`, `MACROS` | 2 steps (4x) | 8x |

The highest active tier wins, even if other layers are active. Steps compound
only within the selected tier, not for each layer. The two-step override
appears first, so a one-step layer never masks it. Releasing the last
accelerating layer restores normal speed with the next movement. Scrolling
and buttons are never scaled. The integer scalers retain fractional
remainders within each tier; individual small reports may round.

### Edge scrolling

Scrolling is the sensor's own: the right half's driver turns on the Pinnacle's
IntelliMouse mode, and the sensor then reports wheel steps for a slide along
one edge of the pad. Nothing in the keymap or the listener produces scrolling,
and no layer changes it.

The sensor's scroll zone is the right edge of its own coordinates. On the
Dilemma the sensor is mounted a quarter turn away from that (which is why the
listener swaps the axes): a finger moving up the pad is the sensor's "right".
So the zone should be the **top edge of the pad, scrolling with a left/right
slide**. That is derived from the pointer's orientation, not observed: it
could not be checked without the keyboard, and neither could which slide
direction scrolls up. If the top edge does nothing, try the bottom one. If the
direction is backwards, set `DILEMMA_SCROLL_INVERT` to 1. The zone
itself is fixed by the sensor and cannot be moved from firmware.

**Hardware variant.** R4 is a 470 kΩ hardware configuration strap
on some Cirque boards. HCO bit 7 (register 0x1F) is a configuration clue,
not proof that native scrolling is locked out. Cirque's Pinnacle
Specification v3.0 (pp. 39, 43) describes the X9 strap as selecting Cirque
defaults. A [40 mm schematic](https://github.com/ryanayoung/projectSpigot/blob/main/A0-000184-00_TM040040-2024-300_SPI_RevA00.pdf)
shows the strap separate from R1/R2 interface selection.
[A Zephyr contributor](https://github.com/zephyrproject-rtos/zephyr/pull/126698#issuecomment-7243632704)
observed native wheel counts with R4 populated, HCO=0x80, fw=0x3a,
FeedConfig2=0x11, a 40 mm flat overlay and SPI. [Another contributor](https://github.com/zephyrproject-rtos/zephyr/pull/126698#issuecomment-7118230803)
observed no wheel counts with similar register values on a 35 mm curved
overlay converted to I2C. [A separate report](https://github.com/2bndy5/CirquePinnacle/issues/48)
describes failure even on an R4-unpopulated sensor. Removing R4 is therefore
neither a demonstrated prerequisite nor a guaranteed fix. Leave R4 and the
I2C wiring unchanged for the following tests.

### Diagnosing a pad that never scrolls

Hardware feedback (2026-12-20): all four edges fail through the Universal
Dongle and direct central-left USB. The right-half baseline diagnostic
reported FeedConfig2=0x17, HCO=0x80, fw=0x3a, all reads successful, 172
relative packets and zero wheel packets. This locates the failure before
the native wheel events reach split forwarding or HID.

#### Controlled firmware tests

Keep the left half's firmware, the overlay, and hardware unchanged.
Use the existing initialized build container, on this PR's branch.
The logging-only baseline is:

```sh
bash scripts/zmk.sh bastardkb/dilemma pr -p -n zmk-usb-logging \
  -d CONFIG_INPUT_PINNACLE_INTELLIMOUSE_DIAGNOSTICS=y,CONFIG_INPUT_LOG_LEVEL_INF=y
```

**A — Allow sensor tap detection** (0x11, original 2x ADC attenuation):

```sh
bash scripts/zmk.sh bastardkb/dilemma pr -p -n zmk-usb-logging \
  -d CONFIG_INPUT_PINNACLE_INTELLIMOUSE_DIAGNOSTICS=y,CONFIG_INPUT_LOG_LEVEL_INF=y,CONFIG_INPUT_PINNACLE_INTELLIMOUSE_DIAGNOSTIC_ALLOW_TAPS=y
```

**B — Increase sensor sensitivity** (0x17, 1x ADC attenuation):

```sh
bash scripts/zmk.sh bastardkb/dilemma pr -p -n zmk-usb-logging \
  -d CONFIG_INPUT_PINNACLE_INTELLIMOUSE_DIAGNOSTICS=y,CONFIG_INPUT_LOG_LEVEL_INF=y,CONFIG_INPUT_PINNACLE_INTELLIMOUSE_DIAGNOSTIC_1X=y
```

**C — Both changes**, if neither individual test produces wheel counts:

```sh
bash scripts/zmk.sh bastardkb/dilemma pr -p -n zmk-usb-logging \
  -d CONFIG_INPUT_PINNACLE_INTELLIMOUSE_DIAGNOSTICS=y,CONFIG_INPUT_LOG_LEVEL_INF=y,CONFIG_INPUT_PINNACLE_INTELLIMOUSE_DIAGNOSTIC_ALLOW_TAPS=y,CONFIG_INPUT_PINNACLE_INTELLIMOUSE_DIAGNOSTIC_1X=y
```

Build and flash the new `dilemma_peripheral_right-zmk.uf2` before each test;
the build uses the same output filename. No new left-side image is needed.
The [USB logging snippet](https://zmk.dev/docs/development/usb-logging)
replaces the normal HUD snippet for these temporary builds. Only A and C
clear the two tap-disable bits; the devicetree still disables HID tap
reporting on the stock Dilemma. B and C change the ADC attenuation, not the
configured ZMK XY multipliers. Raw movement may feel different because the
sensor sensitivity changes.

Connect both halves to USB, leave the Universal Dongle offline, and identify
the right-half serial port via `ls -l /dev/serial/by-id/`. For example, if
it is still `/dev/ttyACM1`, for test A run:

```sh
sudo picocom -b 115200 --raise-dtr --escape b \
  --logfile "$HOME/dilemma-scroll-a.log" /dev/ttyACM1
```

Use a different logfile for each test. Exit using Ctrl+B followed by Ctrl+X
(the alternate escape avoids Herdr's Ctrl+A leader). Move in the center,
then lift and start at each physical edge, sliding in both directions for a
few seconds. Repeat the same gestures in each test, including ordinary
movement and tapping to verify no unwanted HID clicks.

Collect the `Native scroll:` lines (for example, using
`grep -a 'Native scroll:' "$HOME/dilemma-scroll-a.log"`). They contain
the FeedConfig2, raw HCO and firmware read at init, read return codes,
cumulative relative and nonzero wheel packet counts, last nonzero signed
wheel byte, and `adc_config_written` (the successful ERA configuration
write, not an additional readback). The upper two ADC bits should be 0x40
for 2x or 0x00 for 1x; the other six bits are preserved.

| Test | FeedConfig2 readback | ADC bits 7:6 |
| --- | --- | --- |
| Baseline | 0x17 | 01 |
| A | 0x11 | 01 |
| B | 0x17 | 00 |
| C | 0x11 | 00 |

- If the actual FeedConfig2 or write value does not match the table, share
  that log before interpreting the wheel counters.
- Rising wheel counts demonstrate the sensor emitted native wheel bytes.
  If the host still does not scroll, check for `REL_WHEEL` using
  `sudo evtest` on the central-left Dilemma mouse input device.
- If the packet count rises but the wheel count stays at zero in all tests,
  native scroll is still unverified; compare the precise overlay/part
  variant and interface with the documented hardware results. This is not
  evidence that removing R4 will fix it.

Restore the normal right half after testing:
`bash scripts/zmk.sh bastardkb/dilemma pr -p`, then flash its output.
Do not leave diagnostic logging enabled for daily use. No software scroll
synthesis or hardware change is needed for these experiments.

### Driver

The trackpad node uses the stock `cirque,pinnacle` binding. The driver ZMK
builds for it is Zephyr's `drivers/input/input_pinnacle.c`, which keeps
scrolling disabled and has no setting for it, so the right half builds a copy
with scrolling enabled: `drivers/input/input_pinnacle_intellimouse.c` in this
keyboard's own Zephyr module (`zmk/keyboards/bastardkb/dilemma`).
`dilemma_peripheral_right.conf` selects it and turns the stock driver off.
The file header lists every change against the original.

`scripts/zmk.sh` (so every `b` build) and `scripts/validate-displays.sh` load
that module automatically. A build of the right half that does not load it
fails (the trackpad device is missing when the firmware is linked) instead of
silently losing the trackpad.

The copy is tied to the Zephyr that ZMK pins. When that changes,
`scripts/test-zmk.sh` fails with a message saying the original moved: re-derive
the copy from the new file and update the hash in its header.

### Which firmware carries what

| Change | Lives in | Flash |
| --- | --- | --- |
| Edge scrolling | right half (driver) | `dilemma_peripheral_right` |
| Fast pointer layers | central (listener) | `dilemma_central_left`, or `dilemma_central_dongle` |
| Matching OLED | central left half | `dilemma_central_left` |

`b dilemma` builds the central left half, `b dilemma -c` all four roles, and
`b dilemma-dongle` the dongle with both peripherals.

The [Universal Dongle](https://github.com/rafaelromao/universal-dongle) is a
Bluetooth host to the keyboard, not its central: the left half stays the
central, owns the layers and the listener, and sends finished HID reports. The
dongle's firmware is untouched by this, and so are the other keyboards using
it. The owner has observed no scrolling through it or direct USB; the diagnosis above isolates the native sensor output from both paths.

## Settings

In `dilemma_config.h`:

| Setting | Default | Meaning |
| --- | --- | --- |
| `DILEMMA_POINTER_BASE_NUMERATOR` | `2` | Base numerator (integer 1–4). |
| `DILEMMA_POINTER_BASE_DENOMINATOR` | `1` | Base denominator (integer 1–4). Ratio must be between 1 and 4. |
| `DILEMMA_POINTER_STEP_NUMERATOR` | `2` | Step numerator (integer 1–16). |
| `DILEMMA_POINTER_STEP_DENOMINATOR` | `1` | Step denominator (integer 1–16). Ratio must be between 1 and 4; 1/1 disables acceleration. |
| `DILEMMA_POINTER_ONE_STEP_LAYERS` | `NAV NAV_CP SHORTS MEDIA NUM NUM_CP SYM SYM_CP` | Layers with one extra step. |
| `DILEMMA_POINTER_TWO_STEP_LAYERS` | `TEXT FUN MACROS` | Layers with two extra steps. |
| `DILEMMA_SCROLL_INVERT` | `0` | 1 reverses the scroll direction. |

All settings act on the central (left half or dongle). Edit the file and
rebuild. The checks cover both tier groups and base/step ratios. For example, tune
the step to 1.25x (two steps = 1.5625x):

```sh
b dilemma -d 'DTS_EXTRA_CPPFLAGS="-DDILEMMA_POINTER_STEP_NUMERATOR=5;-DDILEMMA_POINTER_STEP_DENOMINATOR=4"'
```

The build directory remembers those flags. Rebuild pristine with `-p` if
switching back to defaults. The former `DILEMMA_NAV_POINTER_MULTIPLIER` is
no longer used.

## Checks

Automated, without the keyboard:

- `python3 -m unittest discover -s zmk/tests -v`: the pointer devicetree after
  preprocessing (layers by name, one multiplication, the limits of the
  settings), the driver selection, and the OLED settings of both left roles.
- `scripts/test-zmk.sh` (toolchain container): runs real firmware natively. A
  simulated Pinnacle replays movement, wheel and tap packets on an emulated I2C
  bus; the scrolling driver reads them and the real listener, under the
  production keymap, produces the HID reports that are checked. See
  [zmk/tests](../../../../../../tests/README.md).
- `scripts/validate-displays.sh` (toolchain container): builds every role for
  the nice!nano and checks the generated devicetree and configuration.

Not simulated, so not verified: the Bluetooth link between the halves, the
real sensor, and what the OLED actually draws. In the tests the listener reads
the sensor directly. On the keyboard ZMK's split input forwarding sits in
between; reading its code, it relays each event with its type, code and sync
flag unchanged, so wheel steps should arrive once, like movement does today.

Still to be done on the keyboard, after flashing every half of the setup.
Physical feedback: the matching display and speed-up worked with the initial
firmware. Native scrolling failed both via the Universal Dongle and over
direct USB, even after trying all edges with both halves flashed. Follow the
right-half diagnostic procedure above. The new speed tiers still need
physical validation:

- OLED, both left roles side by side: the same information, fonts and
  positions; the layer name follows layer changes; output and profile follow
  host changes (USB, each Bluetooth profile); battery rows show left then
  right, and survive the right half disconnecting and reconnecting; both blank
  after a minute and wake.
- The pad moves the pointer at the new 2x base speed, in all directions.
- Scrolling: find the edge (top expected), check both directions, that the
  direction feels right, that nothing scrolls twice, and that the pointer does
  not drift while scrolling. If it never scrolls, run the controlled firmware
  tests above; do not remove R4 based on the HCO value alone.
- Every one-step layer accelerates by 2x (including the NAV/NUM/SYM copies);
  every two-step layer accelerates by 4x, relative to the new base speed. Mixed active tiers select the
  higher speed, and releasing layers restores the lower tier immediately.
  Scrolling is the same at every speed.
- After the right half reconnects (power cycle it): no stuck speed, button or
  scroll.
- All of the above over USB and over Bluetooth, with the dongle as central,
  and through the Universal Dongle.
