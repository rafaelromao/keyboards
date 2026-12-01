# Prisma split firmware

Exactly one device is central. The trackball and trackpad are alternative optional peripherals; neither advertises a standalone keyboard in this configuration. Choose the central at flash time, not dynamically.

| Device | Without dongle | With dongle |
| --- | --- | --- |
| Left half (XIAO BLE) | `prisma_central_left` | `prisma_peripheral_left` |
| Right half (XIAO BLE) | `prisma_peripheral_right` | `prisma_peripheral_right` |
| Optional pointing module | `prisma_peripheral_trackball[_xiao]` or `prisma_peripheral_trackpad[_xiao]` | same firmware |
| Dongle (nice!nano) | not used | `prisma_central_dongle` |

Build from the repository root in the existing toolchain:

- `scripts/b.sh prisma -c`: all eight shields.
- `scripts/b.sh prisma-dongle`: dongle and both peripheral halves.
- `scripts/b.sh prisma-trackball`: both supported controller versions of the trackball.
- `scripts/b.sh prisma-trackpad`: both supported controller versions of the trackpad.

The left central reserves two peripheral slots; the dongle reserves three. Both retain five host profiles. The module sends sensor events through ZMK split input; its two GPIO keys use the shared keymap's existing R2 (K1, left click on the default layer) and L2 (K2, right click on the default layer). They follow the shared layer bindings, rather than the standalone pointing firmware's hold-to-scroll and middle-click combo. The sensor wiring and pinned PMW3610 driver follow the Prisma hardware repository. The existing dongle OLED configuration is unchanged.

When switching topology or replacing a previously bonded module, flash the appropriate settings-reset image on every participating device, then flash the matching firmware and re-pair. Resetting clears existing Bluetooth bonds. Do not power up two central devices as one split. Test both topologies with and without a pointing module, including movement, tap, buttons, suspend/wake and reconnect; actual firmware builds and hardware validation are required before release.
