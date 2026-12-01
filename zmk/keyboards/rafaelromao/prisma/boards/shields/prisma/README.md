# Prisma firmware

Exactly one device is central. The trackball and trackpad are alternative optional peripherals; neither advertises a standalone keyboard in this configuration. Choose the central at flash time, not dynamically.

| Device | Without dongle | With dongle |
| --- | --- | --- |
| Left half (XIAO BLE) | `prisma_central_left` | `prisma_peripheral_left` |
| Right half (XIAO BLE) | `prisma_peripheral_right` | `prisma_peripheral_right` |
| Optional pointing module | `prisma_peripheral_trackball[_xiao]` or `prisma_peripheral_trackpad[_xiao]` | same firmware |
| Dongle (nice!nano) | not used | `prisma_central_dongle` |

Build from the repository root in the existing toolchain:

- `scripts/b.sh prisma -c`: all twelve shields (eight split, four standalone).
- `scripts/b.sh prisma-dongle`: dongle and both peripheral halves.
- `scripts/b.sh prisma-trackball`: both split-peripheral controller versions of the trackball.
- `scripts/b.sh prisma-trackpad`: both split-peripheral controller versions of the trackpad.

- `scripts/b.sh prisma-trackball-standalone`: both standalone trackball controller versions.
- `scripts/b.sh prisma-trackpad-standalone`: both standalone trackpad controller versions.

The left central reserves two peripheral slots; the dongle reserves three. Both retain five host profiles. The module sends sensor events through ZMK split input; its two GPIO keys use the shared keymap's existing R2 (K1, left click on the default layer) and L2 (K2, right click on the default layer). They follow the shared layer bindings, rather than the standalone pointing firmware's hold-to-scroll and middle-click combo. The sensor wiring and pinned PMW3610 driver follow the Prisma hardware repository. The existing dongle OLED configuration is unchanged.

When switching topology or replacing a previously bonded module, flash the appropriate settings-reset image on every participating device, then flash the matching firmware and re-pair. Resetting clears existing Bluetooth bonds. Do not power up two central devices as one split. Test both topologies with and without a pointing module, including movement, tap, buttons, suspend/wake and reconnect; actual firmware builds and hardware validation are required before release.

## Standalone pointing modules

For independent mouse use without a Prisma keyboard, flash `prisma_standalone_trackball[_xiao]` or `prisma_standalone_trackpad[_xiao]`. These builds disable ZMK split and connect directly to the host over BLE/USB. They use the original independent two-key keymap: K1 left click, K2 right click on tap or scroll while held, both keys together middle click, and trackpad tap-to-click. The two variants of each sensor share the same standalone keymap, while each controller's hardware definition is shared with its split-peripheral firmware. Standalone builds advertise as Prisma Trackball or Prisma Trackpad. Reset Bluetooth settings and pair again when switching between standalone and split. These are separate firmware images, not a runtime mode toggle.
