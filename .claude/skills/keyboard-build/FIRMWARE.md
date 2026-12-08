# Firmware (ZMK)

Generate the shield from the board's pin map (`pinout.json`, written by the PCB builder). Pins typed by hand drift from the board.

## Shield

- Copy an existing shield of the same family for `Kconfig.shield`, `Kconfig.defconfig` and the `.conf` files, so roles and settings match the user's other boards.
- **Diodeless:** `compatible = "zmk,kscan-gpio-direct"`, with `input-gpios` as `<&xiao_d N (GPIO_ACTIVE_LOW | GPIO_PULL_UP)>` in the PCB's key order, and `wakeup-source`.
- **Reversible board:** one `input-gpios` list per half. On the XIAO, location `Li` is pin `i` on one face and pin `15 − i` on the other (Dn = pin n + 1).
- **NFC pins as GPIO (Zephyr ≥ 3.7, the ZMK main of 2025 and later):** `&uicr { nfct-pins-as-gpios; };` and `&gpio0 9` / `&gpio0 10`. The old `CONFIG_NFCT_PINS_AS_GPIOS` no longer exists.

## Matching a shared keymap

When the user's keymap has more positions than the board has keys (a 36-key keymap on 24 keys):

- A direct kscan reports key `i` as `RC(0, i)`. On the right half, `col-offset = <keys per half>`.
- Put the transform in its own `.dtsi` with `rows = <2>`. Map the real keys to `RC(0, …)` and every missing position to its own `RC(1, n)`: a row nothing reports. Check each keymap row position by position.
- The dongle `#include`s the same transform file. It maps the peripherals' positions through its own transform, so a drifting copy breaks the dongle only.

## Build check

Build every role in the user's toolchain container (here: `zmk-toolchain:0.17.0` with the `zmk-*` volumes, running `scripts/b.sh <board> -c`). Done when each role prints `Wrote … bytes to zmk.uf2`. Add the build target to the user's build script next to its siblings.
