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

Movement is rotated to match how the sensor is mounted and scaled by 3/2.
The normal pointer speed stays unchanged. A configurable step (default 3/2,
or 1.5x) increases it on selected layers:

| Active layer(s) | Extra speed relative to normal |
| --- | --- |
| No accelerated layer | 1x |
| `NAV`, `NAV_CP`, `SHORTS`, `MEDIA`, `NUM`, `NUM_CP`, `SYM`, `SYM_CP` | 1 step (1.5x) |
| `TEXT`, `FUN`, `MACROS` | 2 steps (2.25x) |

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

**Hardware variant.** Cirque sells these trackpads in a variant with resistor
R4 (470 kΩ) fitted, identified by the configuration digits at the end of the
part number. According to Cirque's documentation, R4 locks IntelliMouse
scrolling (with secondary tap and 180° orientation) off in the hardware, and
firmware cannot turn it back on. If the pad never scrolls with this firmware,
check that first. The pointer keeps working either way.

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
it. That the Dilemma's wheel reports pass through it has not been tested.

## Settings

In `dilemma_config.h`:

| Setting | Default | Meaning |
| --- | --- | --- |
| `DILEMMA_POINTER_STEP_NUMERATOR` | `3` | Step numerator (integer 1–16). |
| `DILEMMA_POINTER_STEP_DENOMINATOR` | `2` | Step denominator (integer 1–16). Ratio must be between 1 and 4; 1/1 disables acceleration. |
| `DILEMMA_POINTER_ONE_STEP_LAYERS` | `NAV NAV_CP SHORTS MEDIA NUM NUM_CP SYM SYM_CP` | Layers with one extra step. |
| `DILEMMA_POINTER_TWO_STEP_LAYERS` | `TEXT FUN MACROS` | Layers with two extra steps. |
| `DILEMMA_SCROLL_INVERT` | `0` | 1 reverses the scroll direction. |

All settings act on the central (left half or dongle). Edit the file and
rebuild. The checks cover both tier groups and step ratios. For example, tune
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
firmware, but native scrolling did not through the Universal Dongle. Retest
with direct USB on the left (after flashing both halves) to distinguish
sensor/split issues from the receiver path. The new speed tiers still need
physical validation:

- OLED, both left roles side by side: the same information, fonts and
  positions; the layer name follows layer changes; output and profile follow
  host changes (USB, each Bluetooth profile); battery rows show left then
  right, and survive the right half disconnecting and reconnecting; both blank
  after a minute and wake.
- The pad moves the pointer as before on the base layer, in all directions.
- Scrolling: find the edge (top expected), check both directions, that the
  direction feels right, that nothing scrolls twice, and that the pointer does
  not drift while scrolling. If it never scrolls, check the part number for
  the R4 variant (see Edge scrolling).
- Every one-step layer accelerates by 1.5x (including the NAV/NUM/SYM copies);
  every two-step layer accelerates by 2.25x. Mixed active tiers select the
  higher speed, and releasing layers restores the lower tier immediately.
  Scrolling is the same at every speed.
- After the right half reconnects (power cycle it): no stuck speed, button or
  scroll.
- All of the above over USB and over Bluetooth, with the dongle as central,
  and through the Universal Dongle.
