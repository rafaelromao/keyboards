# rafaelromao's keyboard layout
 
## Overview

A split keyboard layout optimized for Portuguese, English, working with numbers and software programming with VIM plugins.

![img](docs/img/diagrams/overview.png)

The image above shows just the most relevant layers. You can see the full diagram [here](docs/img/diagrams/all.png).

![img](docs/img/vim-mode.gif)

## How this layout works?

The rationale behind the decisions that led to this keymap can be found in [this page](https://rafaelromao.github.io/keyboards), but here is a summary:

### Directives

What are the directives that drive most of my decisions?

- **Ergonomics**: Split and Columnar Stagger.
- **Finger Effort**: No lateral movements or uncomfortable stretches.
- **Ease of Use**: If it is frequent, it should be easy.
- **Handness**: Trackball in the left hand, heavy load in the right hand.
- **Workflows**: English, but also Portuguese, plus VIM and Spreadsheets.

### Workflows

What are the workflows that I need to execute with my keyboards?

- **Typing**: The most basic and essential workflow.
- **Numbers**: How this keymap makes it easy to work with numbers.
- **Shortcut**: How to work with so many shortcuts in such minimal keyboards.
- **Navigation**: Navigating in text, presentations, window management and mouse emulation.
- **Programming**: Optimizations to make programming easier.

## My Keyboards

<table>
  <tr>
    <td><a href="https://github.com/rafaelromao/diamond">Diamond</a></td>
    <td><a href="https://github.com/rafaelromao/diamond">Wired Diamond</a></td>
    <td><a href="https://github.com/rafaelromao/diamond">Choc Diamond</a></td>
  </tr>
  <tr>
    <td><a href="docs/img/builds/Diamond.jpeg"><img src="docs/img/builds/Diamond.jpeg" width="150" /></a></td>
    <td><a href="docs/img/builds/Wired%20Diamond.jpeg"><img src="docs/img/builds/Wired%20Diamond.jpeg" width="150" /></a></td>
    <td><a href="docs/img/builds/Choc%20Diamond.jpeg"><img src="docs/img/builds/Choc%20Diamond.jpeg" width="150" /></a></td>
  </tr>
  <tr>
    <td><a href="https://github.com/rafaelromao/rommana-remix">Rommana Remix</a></td>
    <td><a href="https://github.com/AlaaSaadAbdo/Rommana">Wired Rommana</a></td>
    <td><a href="https://lowprokb.ca/collections/keyboards/products/corne-ish-zen">Corne-ish Zen</a></td>
  </tr>
  <tr>
    <td><a href="docs/img/builds/Rommana.jpeg"><img src="docs/img/builds/Rommana.jpeg" width="150" /></a></td>
    <td><a href="docs/img/builds/Wired%20Rommana.jpeg"><img src="docs/img/builds/Wired%20Rommana.jpeg" width="150" /></a></td>
    <td><a href="docs/img/builds/Corne-ish%20Zen.jpeg"><img src="docs/img/builds/Corne-ish%20Zen.jpeg" width="150" /></a></td>
  </tr>
  <tr>
    <td><a href="https://github.com/dixls/Dilemma-3mod">Dilemma</a></td>
    <td><a href="https://github.com/qmk/qmk_firmware/tree/master/keyboards/kprepublic/bm40hsrgb">BM40 (QMK)</a></td>
    <td><a href="https://github.com/qmk/qmk_firmware/tree/master/keyboards/xiudi/xd75">XD75 (QMK)</a></td>
  </tr>
  <tr>
    <td><a href="docs/img/builds/Dilemma%2026.jpeg"><img src="docs/img/builds/Dilemma%2026.jpeg" width="150" /></a></td>
    <td><a href="docs/img/builds/BM40.jpg"><img src="docs/img/builds/BM40.jpg" width="150" /></a></td>
    <td><a href="docs/img/builds/XD75.jpeg"><img src="docs/img/builds/XD75.jpeg" width="150" /></a></td>
  </tr>
</table>

## ZMK

This keymap is implemented using ZMK, with the following external modules:
- [Auto Layer](https://github.com/urob/zmk-auto-layer)
- [Adaptive Key](https://github.com/urob/zmk-adaptive-key)
- [Leader Key](https://github.com/urob/zmk-leader-key)
- [Layer Morph](https://github.com/rafaelromao/zmk-layer-morph)
- [Layer HUD](https://github.com/rafaelromao/zmk-layer-hud)
- [OS Detection](https://github.com/rafaelromao/zmk-os-detection)
- [Sentence Case](https://github.com/rafaelromao/zmk-sentence-case)
- [Vim Mode](https://github.com/rafaelromao/zmk-vim-mode)
- [Dongle Display](https://github.com/rafaelromao/zmk-dongle-display)

## QMK

A limited port of this keymap is available in the [qmk](qmk) folder, for the BM40 and XD75 keyboards.

## Universal Dongle

### Battery reporting over Bluetooth

Standalone BLE centrals for Rommana, Diamond, Prisma, Dilemma and Corne-ish
Zen report their own battery from the left half and proxy the right half.
Choc Diamond defaults to the **right** central and proxies the left half; the
optional left-central build reverses that mapping. Prisma can also proxy its
optional pointing module. For new reporting on a standalone Corne-ish Zen,
update the left half first; the right half already inherits ZMK battery
reporting. Existing native-dongle and standalone USB setups keep their roles.

ZMK uses a second standard Battery Service with `Peripheral N` labels. These
numbers identify split slots, not physical sides; with multiple peripherals,
verify the mapping before assigning labels. ZMK can publish 0% for a slot
whose peripheral has not reported or has disconnected. BLE clients differ in
whether they show all Battery Level characteristics. Reporting works without
a Universal Dongle.

The [Universal Dongle](https://github.com/rafaelromao/universal-dongle) is an independent BLE HID-to-USB receiver for multiple wireless keyboards, allowing them to retain their standalone functionality. This repository consumes it as a Git submodule; build it with `b u` inside the existing build container. See the [project documentation](https://rafaelromao.github.io/universal-dongle/) for hardware, flashing and pairing instructions.

## Local Build

Unlike most ZMK users, I don't use GitHub Actions to build the firmware for my keyboards, and since I come from a legacy repo structure, from the time I used QMK and when they didn't even support external userspaces, I use git submodules to import ZMK and everything else I need into my repo, then I build the firmware using a custom script. 

To make the local build setup easier, I have a [Containerfile](Containerfile) that installs all the toolchain into a Ubuntu container, the ZMK one and the QMK one. The [init](init.sh) script is then used to run this container. It builds the image only when there is none, so after a change to the Containerfile rebuild it with `podman build -t localhost/zmk-toolchain:0.17.0 .`.

Into the container, I can use my custom [zmk](scripts/zmk.sh) script to build the ZMK firmware for all my keyboards.

Here are some usage examples:

```bash
# Builds the central left side shield of the Rommana, assuming nice_nano//zmk as board
zmk mabroum/rommana cl

# Builds the left side shield of the Wired Diamond, specifying the board to be used instead of the default
zmk rafaelromao/wired_diamond l -b xiao_rp2040//zmk

# Builds the central dongle shield of the Choc Diamond, specifying an extra shield and an external module to handle the display
zmk rafaelromao/choc_diamond cd -e dongle_display -m rafaelromao/zmk-dongle-display
```

To make it even simpler, I have a [b](scripts/b.sh) script that can be used to build the central sides using default configurations, and the two QMK boards.

Example:

```sh
b wd # builds the left side of the wired diamond keyboard, equivalent to the command below

zmk rafaelromao/wired_diamond l -b xiao_rp2040//zmk
```

Choc Diamond defaults to the **right half as central** (`b c`, also
`b choc_diamond`). The left half retains its internal RC oscillator
workaround. `b c -c` builds the right central, both peripherals and the
native OLED dongle. The previous left-central firmware remains available
with `zmk rafaelromao/choc_diamond cl`.

When changing from left-central to right-central, clear the split bonds and
host profiles on **both** halves first. Inside the build container:

```sh
# Use the internal RC clock for the settings-reset image, so it also runs on the left MCU.
b reset -p -d CONFIG_CLOCK_CONTROL_NRF_K32SRC_RC=y
b c -c -p
```

Flash `nice_nano-settings_reset-zmk.uf2` to both halves and let it run
before flashing normal firmware. Flash `choc_diamond_central_right-zmk.uf2`
to the right half and `choc_diamond_peripheral_left-zmk.uf2` to the left.
Remove the previous Choc Diamond pairing on the host and pair again.
The reset erases settings on both keyboard halves, including saved Bluetooth
profiles. For the native OLED dongle topology, continue to use the two
peripheral images and the central dongle image instead.

## Diagram

The diagrams for my keymap were created using [Keymap Drawer](https://github.com/caksoylar/keymap-drawer).

[draw](scripts/draw.sh) renders every diagram from the container (`draw` alias); underneath it runs commands like these to draw the `svg` files and convert them to `png`:

```bash
keymap -c keymap-drawer-config.yaml draw keymap-drawer.yaml > overview.svg
inkscape --export-type png --export-filename overview.png --export-dpi 300 --export-background=white overview.svg
```

## References

Most features implemented here were based on the work referenced below.

### Layouts

- [Romak](https://rafaelromao.github.io/romak)
- [Colemak](https://colemak.org)
- [BEAKL](https://web.archive.org/web/20210801204805/https://ieants.cc/beakl/)
- [Hands Down](https://sites.google.com/alanreiser.com/handsdown/home)
- [Engram](https://engram.dev)
- [Miryoku](https://github.com/manna-harbour/miryoku)
- [Seniply](https://stevep99.github.io/seniply)
- [Thinqu](https://web.archive.org/web/20230604081244/https://microexploitation.com/2018/06/04/thinqu/)
- [Suraj Kurapati](https://sunaku.github.io/moergo-glove80-keyboard.html)
- [bmijanovich](https://github.com/bmijanovich/zmk-config)
- [DreymaR](https://dreymar.colemak.org)
- [Ben Vallack](https://youtube.com/c/BenVallack)
- [Magic Sturdy](https://github.com/Ikcelaks/keyboard_layouts/blob/main/magic_sturdy/magic_sturdy.md)
- [Unity](https://lykt.xyz/uno)
- [Nordrassil](https://github.com/empressabyss/nordrassil)
- [Sartak](https://github.com/sartak/keyboard)

### QMK

- [Pascal Getreuer](https://github.com/getreuer/qmk-keymap)
- [Precondition](https://github.com/precondition/dactyl-manuform-keymap)
- [Drashna](https://github.com/drashna/qmk_userspace)
- [Callum Oakley](https://github.com/callum-oakley/qmk_firmware/tree/master/users/callum)
- [Andrew Rae](https://github.com/andrewjrae/kyria-keymap)
- [Weilbith](https://github.com/weilbith/keyboard_firmware)
- [Treeman](https://github.com/treeman/qmk_firmware/tree/master/keyboards/ferris/keymaps/treeman)
- [Thomas Baart](https://thomasbaart.nl/category/mechanical-keyboards/firmware/qmk)

### ZMK

- [Pete Johanson](https://github.com/petejohanson/)
- [Cem Aksoylar](https://github.com/caksoylar)
- [Nick Conway](https://github.com/nickconway)
- [Robert U](https://github.com/urob)
- [Sviatoslav Bulbakha](https://github.com/ssbb)
- [Alexander Krikun](https://github.com/krikun98)
- [ShiniNet](https://github.com/ShiniNet)

### 3D Printing and Handwiring

- [Jan Lunge](https://m.youtube.com/@JanLunge)
- [Sadek Baroudi](https://github.com/sadekbaroudi)
- [Joe Scotto](https://github.com/joe-scotto)
- [Alaa Saad Mansour](https://github.com/AlaaSaadAbdo)
- [Peter Elliot](https://github.com/PJE66)

## Resources

- [Keymap Drawer](https://github.com/caksoylar/keymap-drawer)
- [Keymap DB](https://keymapdb.com/keymaps/rafaelromao/)
- [QMK Docs](https://docs.qmk.fm)
- [ZMK Docs](https://zmk.dev/docs)
- [Keyboard Tester](https://config.qmk.fm/#/test)
- [Word Finder - English](https://www.merriam-webster.com/wordfinder/classic/contains/all/-1/th/1)
- [Word Finder - Portuguese](https://www.palavras.net/search.php?m=th&d=17)
- [r/olkb](https://www.reddit.com/r/olkb)
- [r/ErgoMechKeyboards](https://www.reddit.com/r/ErgoMechKeyboards)
