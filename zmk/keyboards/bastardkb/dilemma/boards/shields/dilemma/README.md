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
On the Dilemma, hardware testing confirmed scrolling at the **top edge of the
pad, with a left/right slide**, after reducing ADC attenuation to 1x.
If the direction is backwards, set `DILEMMA_SCROLL_INVERT` to 1. Native
relative-mode scrolling is a side gesture, not a full-circumference gesture.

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
I2C wiring unchanged.

### Diagnosing a pad that never scrolls

Hardware feedback (2026-12-20): the 2x attenuation baseline read back
FeedConfig2=0x17, HCO=0x80, fw=0x3a, and reported 172 relative packets
with zero wheel packets. Test B retained FeedConfig2=0x17 and reduced
ADC attenuation to 1x; the owner confirmed native scrolling at the top
edge. The right-half devicetree therefore uses `sensitivity = "1x"`.
No hardware modification or tap-to-click is required. The ZMK pointer
multipliers remain unchanged, although raw sensor response can differ.

Build and flash the normal right half:

```sh
bash scripts/zmk.sh bastardkb/dilemma pr -p
```

For troubleshooting, enable the read-only diagnostic in a temporary build:

```sh
bash scripts/zmk.sh bastardkb/dilemma pr -p -n zmk-usb-logging \
  -d CONFIG_INPUT_PINNACLE_INTELLIMOUSE_DIAGNOSTICS=y,CONFIG_INPUT_LOG_LEVEL_INF=y
```

Connect both halves to USB, leave the Universal Dongle offline, and find the
right-half serial port with `ls -l /dev/serial/by-id/`. For example:

```sh
sudo picocom -b 115200 --raise-dtr --escape b \
  --logfile "$HOME/dilemma-scroll.log" /dev/ttyACM1
```

Exit with Ctrl+B then Ctrl+X. Move the pointer and slide in both directions
along the top edge. The `Native scroll:` lines should report FeedConfig2=0x17,
`adc_config_written` with bits 7:6 cleared, and increasing `wheel_packets`.
The ADC value records the successful write, not an additional readback.
If wheel counts increase but host scrolling fails, inspect `REL_WHEEL` on
the central-left Dilemma mouse input device using `sudo evtest`. Restore the
normal right-half firmware after testing; logging is off for daily use.

### Optional circular scrolling

Native top-edge scrolling (relative mode) is the default. For a narrow
full-circumference ring, switch the right-half firmware to circular mode:

```sh
bash scripts/zmk.sh bastardkb/dilemma pr -p \
  -d CONFIG_INPUT_PINNACLE_CIRCULAR_SCROLL=y
```

Flash only the resulting `dilemma_peripheral_right-zmk.uf2`. Circular mode
uses the sensor's absolute packets, computes gestures on the right half, and
forwards the same relative X/Y/wheel events as the native mode. It keeps
1x ADC attenuation, uses idle packets to detect release, and does not enable
tap-to-click. It does not synthesize scrolling in relative mode or combine
the sensor's native wheel output with circular wheel output.

A contact beginning in the outer ring scrolls clockwise down and
counterclockwise up. A contact beginning in the interior moves the pointer
even if it crosses into the ring. The selected mode persists until release;
a new contact starts without a jump. The existing central-side pointer
layer multipliers apply only to X/Y, and the existing scroll inversion
setting still applies.

| Kconfig setting | Default | Range |
| --- | --- | --- |
| `CONFIG_INPUT_PINNACLE_CIRCULAR_SCROLL` | n | y/n |
| `CONFIG_INPUT_PINNACLE_CIRCULAR_RIM_PERCENT` | 10 | 1–40% of radius |
| `CONFIG_INPUT_PINNACLE_CIRCULAR_STEPS_PER_TURN` | 24 | 4–120 |
| `CONFIG_INPUT_PINNACLE_CIRCULAR_POINTER_DIVISOR` | 4 | 1–32 |

For a narrower ring and slower scrolling, for example:

```sh
bash scripts/zmk.sh bastardkb/dilemma pr -p \
  -d CONFIG_INPUT_PINNACLE_CIRCULAR_SCROLL=y,CONFIG_INPUT_PINNACLE_CIRCULAR_RIM_PERCENT=5,CONFIG_INPUT_PINNACLE_CIRCULAR_STEPS_PER_TURN=16
```

The ring is calculated in normalized active sensor coordinates, not the
physical overlay's measured millimeters. Real hardware must confirm the
usable perimeter, axis directions, pointer feel, release detection, and
scroll speed. Increasing the pointer divisor slows absolute-mode pointer
movement; the existing layer speed settings are unchanged. If circular
mode is not satisfactory, rebuild and flash the normal right half without
the circular options. No left/dongle firmware change or hardware change
is necessary when switching between the two modes.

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
firmware. Native scrolling failed at 2x attenuation; the owner confirmed top-edge
scrolling at 1x (Test B). Retest the normal firmware and both connection
paths. The new speed tiers still need physical validation:

- OLED, both left roles side by side: the same information, fonts and
  positions; the layer name follows layer changes; output and profile follow
  host changes (USB, each Bluetooth profile); battery rows show left then
  right, and survive the right half disconnecting and reconnecting; both blank
  after a minute and wake.
- The pad moves the pointer at the new 2x base speed, in all directions.
- Scrolling: use the confirmed top edge, check both directions, that the
  direction feels right, that nothing scrolls twice, and that the pointer does
  not drift while scrolling. If it never scrolls, use the diagnostic procedure
  above; do not remove R4 based on the HCO value alone.
- Every one-step layer accelerates by 2x (including the NAV/NUM/SYM copies);
  every two-step layer accelerates by 4x, relative to the new base speed. Mixed active tiers select the
  higher speed, and releasing layers restores the lower tier immediately.
  Scrolling is the same at every speed.
- After the right half reconnects (power cycle it): no stuck speed, button or
  scroll.
- All of the above over USB and over Bluetooth, with the dongle as central,
  and through the Universal Dongle.
