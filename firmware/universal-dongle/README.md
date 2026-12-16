# Universal BLE HID dongle (nRF52840 SuperMini)

One USB-C receiver for multiple Bluetooth LE HID keyboards and pointing
devices. It runs [HID Remapper](https://github.com/jfedor2/hid-remapper),
**not ZMK**. Each keyboard keeps its own ZMK central, keymap, layers, macros,
and Bluetooth host profiles. The receiver translates standard HID-over-GATT
input reports into USB HID reports, so the computer does not need Bluetooth,
a driver specific to this dongle, or a companion daemon.

This uses the same nice!nano v2-compatible nRF52840 UF2 target as the existing
headless Dilemma dongle, assuming the SuperMini retains its compatible UF2
bootloader. No screen, battery, external LED, or selector button is required.
Do not install it on a different nRF52840 board with a different bootloader
or flash layout.

## Obtain the firmware

From the root of the keyboards repository:

```sh
# Inside the usual build container, or from the host:
b universal-dongle                  # when the b alias is available
# Or directly, without the ZMK toolchain:
./scripts/universal-dongle.sh
```

This packages the exact upstream nice!nano release asset pinned in
[`upstream.env`](upstream.env). It validates its published SHA-256 and UF2
structure/application partition before installing it at:

```text
build/artifacts/universal-dongle-supermini.uf2
```

No generated firmware is committed. The Universal BLE HID dongle workflow
also runs the packaging tests and publishes the verified UF2 as an Actions
artifact. None of the existing ZMK build targets change, and `b all` does not
build or download the optional universal dongle.

### Build from source

The firmware implementation is deliberately not forked: the pinned HID
Remapper source already supports multi-device BLE, dynamic HID parsing,
persistent bonds, and WebHID pairing without external hardware. This target
reuses that implementation without maintaining a second BLE stack.

From the **host** (not inside the ZMK container):

```sh
./scripts/universal-dongle.sh --source
```

Requires Git, Python 3.10+, and Podman or Docker on an architecture supported
by the upstream Zephyr CI image. The script fetches the pinned commit,
runs upstream's `build.sh nice_nano` with its matching CI image (NCS v3.4.2),
and validates the resulting UF2. The independent SDK/build cache is under
`build/universal-dongle/source`; delete it if the initial SDK checkout was
interrupted. Source builds are revision-pinned, not guaranteed bit-identical
to the published artifact. The default download path requires curl and
Python, not a container or SDK.

## Flash and pair

1. **Changing an existing ZMK dongle?** Before replacing its ZMK application,
   flash the correct nice!nano settings-reset image (`b reset`) and let it run
   to clear the previous settings/bonds. This removes the existing native
   dongle pairing; skip on a fresh board. Keep the original firmware handy
   for rollback. Use the matching board's reset image only.
2. Double-tap the SuperMini reset (or briefly short its reset pin to GND
   twice) to enter its UF2 bootloader. Copy
   `universal-dongle-supermini.uf2` to the mounted bootloader volume. Do not
   flash a SoftDevice, bootloader, or full-chip image.
3. Plug the receiver into the computer. It should enumerate as **HID Remapper
   Bluetooth**. Open [HID Remapper's configuration page](https://www.remapper.org/config/)
   in a Chromium-based browser and select the device via WebHID. On Linux,
   grant the necessary hidraw permissions if requested by the upstream
   configurator; no privileged software is needed for normal typing.
4. On the first keyboard, select an unused Bluetooth host profile
   (`&bt BT_SEL n`, clear that profile with `&bt BT_CLR` first only if
   needed), and select BLE output if currently using USB. Keep any other
   unpaired nearby BLE HID devices off, since upstream initially scans for
   new devices automatically when there are no bonds.
5. If needed, click **Pair new device** in the configurator. Wait until the
   dongle has bonded with the keyboard. With the default Keyboard/Mouse
   emulation and unmapped passthrough enabled there should be no additional
   mappings to configure.
6. Repeat with the next keyboard, using **Pair new device** for each new
   bond. Afterwards the browser can be closed. Existing bonded keyboards
   reconnect when their dongle-specific host profile is active and in range.

Upstream allocates up to eight concurrent BLE connections and 32 saved
bonds. Actual usable capacity and latency on this SuperMini are hardware
acceptance criteria, not established here. All connected keyboards can
send input without manually switching a button. The computer sees one
receiver with standard keyboard, mouse and consumer-control reports.
Select another existing profile on a keyboard to use it directly with a
different BLE host; the dongle is not needed.

The onboard status LED is optional: upstream uses steady light while
pairing and blinks according to the number of connected devices otherwise.
If the board has no accessible LED, use the configurator. The upstream
nice!nano build expects an unconnected pairing input (pulled up) and an
optional external activity LED pin. Leave those pins unconnected in this
headless setup. Do not confuse the reset button with the pairing button.
The configurator also provides **Forget all devices**; it clears every
receiver bond, not just the currently active one.

## Dilemma and existing native dongles

A keyboard running a pure ZMK split-peripheral role cannot pair with this
receiver. It needs a normal host-facing central. For Dilemma, the existing
`b dilemma`/`b dilemma -c` targets already provide standalone central-left
and peripheral-right firmware; flash those two matching role artifacts,
**not** the native central-dongle/peripheral-left artifacts. Follow the
[Dilemma role-change instructions](../../zmk/keyboards/bastardkb/dilemma/boards/shields/dilemma/README.md)
to reset and re-pair the two halves. For other keyboards, likewise use their
standalone central and matching split peripheral roles. Do not reset or
reflash a keyboard already running the correct standalone firmware.

The existing native Dilemma dongle remains supported and unchanged. To
return to it, reflash its original ZMK central-dongle firmware and the
matching Dilemma peripheral roles; reset the affected devices and pair
again as documented. To reuse this universal receiver later, clear
incompatible settings before switching firmware families.

## Scope and limitations

- Battery use is that of a normal standalone Bluetooth keyboard, not a ZMK
  central-free split. Keymaps, tap-holds, combos, macros and other
  behaviors execute on the keyboard and are unaffected by the receiver
  except for host-dependent interactions.
- Standard keyboard, media, mouse buttons, movement, vertical/horizontal
  scroll are in scope. Proprietary BLE services and ZMK Layer HUD's
  USB CDC-ACM channel are not proxied. OS detection, host lock indicators,
  ZMK Studio, battery telemetry and other host-to-keyboard functions are
  not guaranteed; the upstream BLE output/feature-report transport is not
  implemented. Use direct keyboard connections for these functions.
- BLE-only: no Bluetooth Classic HID. No boot-protocol keyboard support
  in this upstream BLE variant; do not rely on it for BIOS/bootloader entry.
- Pair in a controlled environment. Initial/open pairing uses upstream
  BLE security and discovery; it is not a device allowlist until bonded.
  Avoid pairing an unintended nearby device.
- The upstream web configurator is only needed for setup/reconfiguration.
  No additional button, OLED, physical switching circuitry, or keyboard
  firmware feature is necessary.

## Validation

```sh
python3 -m unittest discover -s firmware/universal-dongle -v
bash -n scripts/universal-dongle.sh
```

After programming a real SuperMini:

- Pair two standalone ZMK keyboards and one pointing device (or a ZMK
  keyboard with a trackball); verify simultaneous typing, modifier
  combinations, media keys, motion, buttons and scrolling.
- Hold a key/modifier on one keyboard and disconnect that keyboard while
  the other remains connected; verify no stuck key or mouse button.
  Test overlapping keys held by both sources and rapid taps.
- Power-cycle the receiver and both keyboards; verify that bonds persist,
  devices reconnect without a browser, and no re-pair is necessary.
- On each keyboard, select a different already-paired profile, type directly
  to that host, then select the dongle profile again.
- Test USB unplug/replug and host suspend/resume on Linux and macOS/Windows,
  as applicable. Check that no unwanted BLE devices can reconnect.
- Verify real latency and range with all intended keyboards connected.

Hardware interaction is not covered by the packaging tests.

## Upstream

[HID Remapper](https://github.com/jfedor2/hid-remapper) by Jacek Fedorynski,
[upstream Bluetooth documentation](https://github.com/jfedor2/hid-remapper/blob/r2026-11-26/BLUETOOTH.md).
See [LICENSE.hid-remapper](LICENSE.hid-remapper) for the upstream MIT license.
Upstream dependencies retain their respective licenses.
