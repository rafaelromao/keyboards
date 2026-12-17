# Universal Dongle

The standalone BLE HID receiver is now maintained in the
[Universal Dongle repository](https://github.com/rafaelromao/universal-dongle).
See its [documentation website](https://rafaelromao.github.io/universal-dongle/)
for hardware compatibility, build, flashing, pairing, and troubleshooting.
It is not a native ZMK shield.

In this repository, run `./init.sh` and then `b u` (or
`b universal-dongle`) inside the existing container. The pinned submodule
builds to `build/artifacts/universal-dongle.uf2`.
