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
While the navigation layer (`NAV`, or its copy `NAV_CP` on the mouse layer),
the shortcuts layer (`SHORTS`) or the media/mouse layer (`MEDIA`) is active, it
is multiplied by 10 on top of that. Holding several of them is still 10, and
releasing the last one returns to normal speed with the next movement.
Scrolling and buttons are never scaled. `dilemma_fast_pointer.dtsi` explains
why this is a full override of the listener and not a `process-next` one.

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
| `DILEMMA_NAV_POINTER_MULTIPLIER` | `10` | Pointer speed-up on the fast pointer layers, 1 to 16. 1 turns it off. |
| `DILEMMA_FAST_POINTER_LAYERS` | `NAV NAV_CP SHORTS MEDIA` | Layers with the faster pointer, by name. |
| `DILEMMA_SCROLL_INVERT` | `0` | 1 reverses the scroll direction. |

All three act on the central (left half or dongle). Edit the file and rebuild.
The checks follow the multiplier and the scroll direction set there. They name
the four layers, so a change to the layer list goes with a change to
`zmk/tests/test_dilemma_pointer.py` and `zmk/tests/native_dilemma_pointer.py`.

The multiplier and the scroll direction can also be given to a build without
editing the file, as a devicetree preprocessor flag:

```sh
b dilemma -d DTS_EXTRA_CPPFLAGS=-DDILEMMA_NAV_POINTER_MULTIPLIER=4
```

The build directory remembers that flag: later builds of the same role keep
the value until it is given again with another one, or the build is made
pristine with `-p`.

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
None of it has been done:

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
- `NAV`, `SHORTS` and `MEDIA` held, `MEDIA` toggled, and `NAV_CP` alone (hold
  the mouse layer, hold navigation on it, release the mouse layer): each speeds
  the pointer up; several together are not faster still; speed is back to
  normal on release; scrolling is the same on all of them.
- After the right half reconnects (power cycle it): no stuck speed, button or
  scroll.
- All of the above over USB and over Bluetooth, with the dongle as central,
  and through the Universal Dongle.
