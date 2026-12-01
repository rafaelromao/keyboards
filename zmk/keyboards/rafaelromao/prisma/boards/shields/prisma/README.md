# Prisma firmware

Exactly one device is central. The trackball and trackpad are alternative optional peripherals; neither advertises a standalone keyboard in this configuration. Choose the central at flash time, not dynamically.

| Device | Without dongle | With dongle |
| --- | --- | --- |
| Left half (XIAO BLE) | `prisma_central_left` | `prisma_peripheral_left` |
| Right half (XIAO BLE) | `prisma_peripheral_right` | `prisma_peripheral_right` |
| Optional pointing module (nice!nano) | `prisma_peripheral_trackball` or `prisma_peripheral_trackpad` | same firmware |
| Dongle (nice!nano, existing 128x64 OLED) | not used | `prisma_central_dongle` |
| Dongle (optional XIAO BLE carrier) | not used | `prisma_central_dongle_headless` or `prisma_central_dongle_oled` |

Build from the repository root in the existing toolchain:

- `scripts/b.sh prisma -c`: all ten shields (eight split, two standalone).
- `scripts/b.sh prisma-dongle`: existing nice!nano dongle and both peripheral halves.
- `scripts/b.sh prisma-dongle-headless`: XIAO BLE dongle without a display.
- `scripts/b.sh prisma-dongle-oled`: XIAO BLE dongle with the 128x32 SSD1306 built-in status screen.
- `scripts/b.sh prisma-trackball`: nice!nano split-peripheral trackball.
- `scripts/b.sh prisma-trackpad`: nice!nano split-peripheral trackpad.
- `scripts/b.sh prisma-trackball-standalone`: nice!nano standalone trackball.
- `scripts/b.sh prisma-trackpad-standalone`: nice!nano standalone trackpad.

The left central reserves two peripheral slots; the dongle reserves three. Both retain five host profiles. The module sends sensor events through ZMK split input; its two GPIO keys use the shared keymap's existing R2 (K1, left click on the default layer) and L2 (K2, right click on the default layer). They follow the shared layer bindings, rather than the standalone pointing firmware's hold-to-scroll and middle-click combo. The sensor wiring and pinned PMW3610 driver follow the Prisma hardware repository. The existing nice!nano dongle OLED configuration is unchanged. The optional XIAO BLE dongle variants retain the carrier wiring from PR #43 (OLED SDA P0.05, SCL P0.04), use the same split input and 36-position transform, and reserve the same three peripheral slots and five host profiles. The XIAO variants require fresh compilation and hardware verification; the pointing modules remain nice!nano-only.

When switching topology or replacing a previously bonded module, flash the appropriate settings-reset image on every participating device, then flash the matching firmware and re-pair. Resetting clears existing Bluetooth bonds. Do not power up two central devices as one split. Test both topologies with and without a pointing module, including movement, tap, buttons, suspend/wake and reconnect; actual firmware builds and hardware validation are required before release.

## Standalone pointing modules

For independent mouse use without a Prisma keyboard, flash `prisma_standalone_trackball` or `prisma_standalone_trackpad`. These builds disable ZMK split and connect directly to the host over BLE/USB. They use the original independent two-key keymap: K1 left click, K2 right click on tap or scroll while held, both keys together middle click, and trackpad tap-to-click. Both modules use nice!nano only and share a standalone keymap; each module's hardware definition is shared with its split-peripheral firmware. Standalone builds advertise as Prisma Trackball or Prisma Trackpad. Reset Bluetooth settings and pair again when switching between standalone and split. These are separate firmware images, not a runtime mode toggle.
