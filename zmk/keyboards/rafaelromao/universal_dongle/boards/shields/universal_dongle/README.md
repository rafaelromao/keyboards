# Universal BLE HID dongle (nRF52840 SuperMini)

One USB-C receiver for multiple BLE keyboards and pointing devices. It runs
[HID Remapper](https://github.com/jfedor2/hid-remapper) with a local reset-button
pairing patch, **not ZMK**. Each keyboard keeps its own ZMK central, keymap,
layers, macros, and Bluetooth host profiles. The receiver bridges HID-over-GATT
reports into USB HID reports with passthrough enabled. No host Bluetooth stack,
driver specific to the receiver, browser, or companion daemon is needed to type.

This is the same nice!nano v2-compatible nRF52840 SuperMini MCU/UF2 layout used
by Dilemma's headless dongle. No external button, screen, battery, or activity
LED is required. The built-in reset button and optional onboard status LED
are sufficient. Although this guide is kept in a shield folder for consistency,
the universal receiver is not a ZMK shield: use the dedicated build command.

## Reset button

| Action | Result |
| --- | --- |
| Connect USB power normally | Reconnect known bonded devices only, even with an empty bond database. |
| Press reset once | Reboot, reconnect existing bonds, and open a 60-second window to pair one new device. |
| Pair one new device | Close enrollment automatically; keep every existing bond. |
| No new pairing within 60 seconds | Stop discovering/authorizing new peers; keep reconnecting existing bonds. |
| Press reset twice quickly (within the bootloader's ~500 ms interval) | Enter UF2 bootloader for flashing, independently of the application. |

An SMP exchange explicitly authorized before expiry can finish afterward;
other new pairing requests are denied until another window is opened. A failed
attempt releases its candidate once disconnected, allowing another attempt
while the window is still open. Reconnecting an existing bond does not consume
the enrollment window. If the bond table is full, no older bond is silently
evicted. No reset gesture erases bonds. Reset reboots the MCU, so any currently
connected devices temporarily disconnect.

The nRF52840 reset-reason register is read and cleared on boot using Zephyr's
hardware-info API. Only a physical pin reset opens the window. The normal
nice!nano-compatible UF2 bootloader is not changed; its double-reset gesture
continues to take precedence. If a SuperMini's particular bootloader clears the
reset reason before launching the application, automatic reset pairing will not
work; use the optional WebHID pairing control and check the board/bootloader.

Upstream's status LED is steady during enrollment, and otherwise blinks
according to connections. A SuperMini without a visible status LED still works.

## Build or download

Use the verified **reset-pairing** UF2 from the
[Universal BLE HID dongle Actions workflow](https://github.com/rafaelromao/keyboards/actions/workflows/universal-dongle.yml),
or build from source using the repository's regular interactive build container:

```sh
./init.sh
# Inside the existing build container:
b u
# Equivalent:
b universal-dongle
```

No nested container or new container image is needed. The first build fetches
the pinned NCS workspace, an isolated Python 3.12 environment, and Zephyr SDK
1.0.1 (ARM toolchain only); subsequent builds reuse them. Normal ZMK and QMK
builds retain their existing toolchains. The output is:

```text
build/artifacts/universal-dongle.uf2
```

The [firmware directory](../../../../../../../firmware/universal-dongle/)
contains the pinned upstream revision and MIT license, a small patch and tested
pairing policy. The build checks out that pinned source, applies the patch,
builds upstream's nice_nano target using NCS v3.4.2, validates UF2 blocks and
application flash addresses, and restores the upstream checkout. The independent
source/build cache is under `build/universal-dongle/source`, and the isolated
toolchain is under `build/universal-dongle/toolchain`. Delete the relevant cache
if it becomes corrupted or the repository is moved to a different path. The
application is always rebuilt pristine; `b u -p -v` is also accepted.
Source builds are revision-pinned, not promised to be bit-identical.

Unmodified upstream or previously downloaded stock firmware does **not** support
reset-button pairing. Use the patched `universal-dongle.uf2`
image for this implementation. Existing ZMK firmware
builds and `b all` remain unchanged.

## Flash and pair without the browser

1. Use a fresh SuperMini or, before repurposing a native ZMK dongle, flash the
   matching nice!nano ZMK settings-reset image (`b reset`) and let it run.
   This intentionally clears previous ZMK bonds; keep the original matching
   dongle firmware for rollback.
2. Double-press reset quickly to enter the existing UF2 bootloader. Copy
   `universal-dongle.uf2` to the mounted volume, not
   a SoftDevice, bootloader, or full-chip image.
3. Power the receiver via USB. On the standalone ZMK keyboard choose an unused
   Bluetooth profile (`&bt BT_SEL n`; use `&bt BT_CLR` to clear that profile
   only if it has an outdated bond). Select BLE output if the keyboard was
   using USB.
4. Press the receiver's reset button once. Wait for the app to reboot and
   connect to the keyboard during the ensuing 60-second enrollment window.
   Only the intended new BLE HID device should be advertising nearby.
5. Type to confirm the connection. Repeat steps 3–4 for each additional
   keyboard. There is no need to select a keyboard on the dongle afterward:
   all connected devices may send input simultaneously. To go directly to a
   different computer, switch the keyboard to its other existing BLE profile.

The stock upstream [WebHID configurator](https://www.remapper.org/config/)
remains available only as an optional advanced tool: explicit **Pair new device**
opens the same bounded window; **Forget all devices** removes every receiver
bond and closes enrollment. Press reset again to enroll from scratch.
Linux may need hidraw permissions for the configurator, not for normal typing.

## Dilemma and other native dongles

A pure ZMK split peripheral cannot pair as a host-facing BLE keyboard.
Dilemma's existing `b dilemma` / `b dilemma -c` targets provide standalone
central-left and peripheral-right firmware. Flash those matching roles (not
central-dongle/peripheral-left) and follow the
[Dilemma role-change instructions](../../../../../bastardkb/dilemma/boards/shields/dilemma/README.md)
to reset and re-pair the two halves. Other keyboards must likewise run
standalone central and matching peripheral roles; no reflash is needed for
a keyboard already running those roles.

To return to a native ZMK dongle, reflash its original central-dongle and
matching keyboard peripheral images, reset affected settings, and pair as
documented for that keyboard. Do not reset unrelated keyboards or bonds.

## Scope and validation

- The upstream BLE receiver supports up to eight concurrent connections and
  32 saved bonds; actual capacity and latency on the SuperMini need hardware
  verification. Bonding is explicit but does not authenticate physical
  proximity: keep unrelated new BLE devices out of range during enrollment.
- Battery use is that of a normal standalone BLE keyboard. Standard keyboard,
  mouse, buttons, media keys and scrolling are in scope.
- USB CDC-ACM (ZMK Layer HUD), proprietary BLE services, host-to-keyboard
  feature/output reports, battery telemetry, ZMK Studio, lock indicators and
  host OS detection are not guaranteed to be forwarded. Bluetooth Classic
  and boot-protocol keyboard mode are unsupported.
- Validate the packaging and actual C++ policy on a host:
  `python3 -m unittest discover -s firmware/universal-dongle -v`.
  The GitHub workflow also compiles the patched target and checks its UF2.
- On physical hardware: verify normal power-on never opens pairing, first
  single reset does, quick double reset still enters UF2 mode, the indicator
  closes after one new bond or 60 seconds, existing bonds survive each
  enrollment and power cycling, and known reconnects do not close enrollment.
  Verify simultaneous keyboards, trackball/scroll, overlapping modifiers,
  disconnect-while-held, USB unplug/replug and host suspend/resume. Verify
  third-party unbonded devices cannot enroll while the window is closed.

## Upstream

[HID Remapper](https://github.com/jfedor2/hid-remapper) by Jacek Fedorynski,
[upstream BLE documentation](https://github.com/jfedor2/hid-remapper/blob/r2026-11-26/BLUETOOTH.md).
The local [upstream MIT license](../../../../../../../firmware/universal-dongle/LICENSE.hid-remapper)
applies to its code; SDK dependencies retain their respective licenses.
