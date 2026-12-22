# Rommana pilot: Layer HUD through Universal Dongle

This tests the wireless Rommana's **left central** paired by BLE to the Universal Dongle. The
right half remains its usual split peripheral. The receiver plugs into the host by USB; it is
not the Rommana's native ZMK split dongle. Track the receiver experiment in
[universal-dongle#8](https://github.com/rafaelromao/universal-dongle/issues/8).

## Build and verify

In the normal ZMK toolchain (see [build setup](../readme.md#local-build)):

```sh
./scripts/b.sh rommana
pin=$(git rev-parse HEAD:modules/rafaelromao/zmk-layer-hud)
test "$(git -C modules/rafaelromao/zmk-layer-hud rev-parse HEAD)" = "$pin"
git -C modules/rafaelromao/zmk-layer-hud diff --exit-code HEAD
config=modules/zmkfirmware/zmk/build/rommana_central_left/zephyr/.config
for option in ZMK_LAYER_SIGNAL ZMK_LAYER_SIGNAL_GATT ZMK_LAYER_SIGNAL_UART; do
  grep -Fx "CONFIG_${option}=y" "$config" || exit 1
done
test -s build/artifacts/rommana_central_left-zmk.uf2
```

Require all three options to report `=y`. Do not flash a pilot build if the module checkout is dirty,
the pin is not enforced, or any required option is missing. Record both firmware revisions and keep
the previous UF2s. Flash only the left central and the experimental receiver; don't flash the right
half or clear existing bonds for this test. Use the Rommana's existing receiver BLE profile.

## Verify on Omarchy and macOS

1. Establish a baseline with direct USB or direct BLE and the Rommana definitions: both halves
   highlight the expected positions; check a momentary layer and a combo.
2. Connect the experimental receiver by USB, select its BLE profile on the Rommana, and set
   `serial.port` in the HUD test config to the receiver's CDC interface. Verify which port appeared
   upon plugging in the receiver (`/dev/ttyACM*` on Omarchy or `/dev/cu.usbmodem*` on macOS).
   Verify the signal first using the stand-alone feed (replace the path):

   ```sh
   zmk-layer-hud feed --stdout --no-ws --no-ble --no-hid-keys --no-sessions \
     --serial /path/to/receiver-cdc
   ```

   Stop the probe before opening the HUD itself. Don't use `--no-keys` for this check; it
   also suppresses positions. Typed text is tracked in
   [zmk-layer-hud#39](https://github.com/rafaelromao/zmk-layer-hud/issues/39).
3. Repeat the layers, positions and combo checks, then switch off the receiver's BLE profile and
   back. Hold a key while disconnecting; after reconnect and after restarting the HUD mid-session,
   verify the display catches up on the next heartbeat and leaves no key stuck. Check normal
   typing, the Rommana's battery reports and host OS selection still work.
4. Record the firmware revisions, OS, serial interface and pass/fail. If needed, stop the HUD,
   restore the previous UF2s using the usual bootloader path, and restore the HUD test config.
