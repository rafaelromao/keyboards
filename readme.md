# rafaelromao's keyboard layout
 
## Overview

A split keyboard layout optimized for Portuguese, English, working with numbers and software programming with VIM plugins.

## Layouts

Two alpha layouts share the same 36 key positions, layers, combos, behaviors, Vim mode, MEHS shortcuts and host integrations. The layout is chosen when the firmware is built:

- **Magic Romak** is the default. It is what you get when no layout is named, and what most of this page and the [site](https://rafaelromao.github.io/keyboards) describe.
- **Magic Caster** is built on request with `--layout caster` (see [Layouts and builds](#layouts-and-builds)). It moves the letters, keeps every capability and is documented in the [alternate repeat benchmark](docs/magic-caster-alt-repeat-benchmark.md), the [letter chord report](docs/magic-caster-chords.md) and the [validation report](docs/magic-caster-validation.md).

### Magic Romak

![img](docs/img/diagrams/overview.png)

The image above shows just the most relevant layers. You can see the full diagram [here](docs/img/diagrams/all.png).

### Magic Caster

![img](docs/img/diagrams/caster/overview.png)

The full diagram is [here](docs/img/diagrams/caster/all.png). Only what differs from Romak is drawn again, in [docs/img/diagrams/caster](docs/img/diagrams/caster): Alpha 1, Alpha 2, the shifted and Ç layers, Symbols, MEHS and the editor diagrams. Every other diagram is shared.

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

### Layouts and builds

`zmk`, `b`, `qmk.sh`, `qmk-build.sh` and `test-zmk.sh` accept `--layout <layout>` (or `-l <layout>`). The default is `romak`: a build without the option, or with `--layout romak`, is exactly the Romak firmware, at the paths and names it always had. `caster` is Magic Caster, for ZMK and QMK:

```bash
b diamond                    # Romak, the default
b diamond --layout caster    # Magic Caster
b bm40 --layout caster       # QMK BM40, Magic Caster
zmk rafaelromao/wired_diamond l -b xiao_rp2040//zmk --layout caster
```

How the selection works:

- **ZMK**: a Caster build adds `-DDTS_EXTRA_CPPFLAGS=-DLAYOUT_CASTER`, which selects `zmk/definitions/layouts/caster.dtsi` instead of `romak.dtsi`. It builds into its own directory, so one layout never reuses the other's caches.
- **QMK**: `-e RR_LAYOUT=caster` reaches `qmk compile`, and `qmk/users/rafaelromao/rules.mk` turns it into `-DLAYOUT_CASTER`. The build starts from clean objects when the previous one used another layout.
- **What the layout owns**: the alpha, case, Ç, Symbols and MEHS tables and the eight alpha letter chords. Layer ids and order, the Vim, shortcut, leader, sentence case, OS detection and HUD features, and the physical positions do not depend on it.

#### Artifacts

Everything lands in `build/artifacts`, and a Caster file never overwrites a Romak one:

| | Romak | Magic Caster |
| --- | --- | --- |
| ZMK | `<name>-zmk.uf2` | `<name>-caster-zmk.uf2` |
| QMK | `<board>_rafaelromao.hex` | `<board>_rafaelromao-caster.hex` |

#### Flashing

Flashing is the same procedure for both layouts, with the same bootloader and the same boards: copy the `.uf2` to the board in bootloader mode, or use `qmk flash` or QMK Toolbox for the `.hex`. A layout is a different firmware file, not a setting, so switching layouts means flashing the other file, and switching back means flashing the Romak file again. Flash every part of a keyboard (both halves, and the dongle if there is one) with the same layout. Host-side tools, namely Vim mode, the editor keymaps, OS detection and the [layer HUD](https://github.com/rafaelromao/zmk-layer-hud), see the same layers and positions. Both layouts were built and simulated, not flashed. Built for both: Diamond and Wired Diamond, Prisma (with its dongle, OLED, trackball and trackpad variants), Dilemma, and the QMK BM40 and XD75; Rommana, Wired Rommana, Choc Diamond and Zen were not built for either. See the [validation report](docs/magic-caster-validation.md) for the exact targets built, the checks that were not run and the checklist for a real keyboard.

#### Tests

```bash
python3 -m unittest discover -s zmk/tests -v        # fast contracts, both layouts, diagrams and docs
scripts/test-zmk.sh --layout caster                  # native ZMK keymap test, in the toolchain container
for t in base vim layout behavior; do scripts/test-qmk-$t.sh; done   # QMK host tests, once per layout
```

[zmk/tests/README.md](zmk/tests/README.md) explains what each test covers and what it cannot show.

## Diagram

The diagrams for my keymap were created using [Keymap Drawer](https://github.com/caksoylar/keymap-drawer).

[draw](scripts/draw.sh) renders every diagram from the container (`draw` alias); underneath it runs commands like these to draw the `svg` files and convert them to `png`:

```bash
keymap -c keymap-drawer-config.yaml draw keymap-drawer.yaml > overview.svg
inkscape --export-type png --export-filename overview.png --export-dpi 300 --export-background=white overview.svg
```

`draw` renders Magic Romak from [keymap-drawer.yaml](docs/img/diagrams/keymap-drawer/keymap-drawer.yaml) into `docs/img/diagrams`. `draw --layout caster` renders Magic Caster into `docs/img/diagrams/caster`: [keymap-drawer-caster.yaml](docs/img/diagrams/keymap-drawer/keymap-drawer-caster.yaml) holds only the layers and combos Caster draws differently, and `draw` lays it over the Romak drawing with `yq`. The complete Caster drawing is left in `tmp/keymap-drawer-caster.yaml`. The tests compare both drawings with the key bindings of the layout definitions (letters, holds and the thumbs of Alpha 1, Alpha 2 and MEHS), so a diagram that disagrees with the firmware fails them.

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
