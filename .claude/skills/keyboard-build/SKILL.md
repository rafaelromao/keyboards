---
name: keyboard-build
description: Design a custom keyboard end to end: key layout, PCB, 3D-printed case, renders, BOM and firmware. Use when the user wants to build, design or redesign a keyboard (split, wireless, low-profile, tented, magnetic) rather than only edit an existing PCB or case.
---

# Keyboard build

Everything is **generated**: one placement script is the single source of truth (`design.json`), and the PCB, case, renders and firmware are derived from it. A change is an edit to the generator plus a re-run, never a hand edit to an output. That's what lets late requests ("move the switch", "make it reversible") land in minutes.

Worked example of every step: `~/projects/diamond/slim_diamond` (also `rafaelromao/diamond`, `slim_diamond/`): read its `README.md` and scripts before writing your own.

## Steps

1. **Decide.** Run the [`grilling`](../grilling/SKILL.md) skill over the decision tree in [DECISIONS.md](DECISIONS.md). Done when every branch there is answered or explicitly defaulted, and the fab, assembly and size constraints are written down. Requirements keep arriving mid-build: fold each one back into this tree and re-check the decisions downstream of it.
2. **Layout.** Turn the source layout into key centres and angles, in millimetres, at the target spacing ([PLACEMENT.md](PLACEMENT.md), *Key layout*). Done when a plot of the keycaps shows no overlaps and the angles match the source.
3. **Placement.** Place the MCU, battery, connectors, switch, jumpers, screws and magnets, and derive the tent and outlines ([PLACEMENT.md](PLACEMENT.md)). Done when `design.json` and a top-view `design.png` exist, and the PCB fits the fab's size tier.
4. **PCB.** Run the [`keyboard-pcb`](../keyboard-pcb/SKILL.md) skill. Done when KiCad's DRC reports `errors {}` and 0 unconnected, and the gerber zip exists.
5. **Case.** Run the [`keyboard-case`](../keyboard-case/SKILL.md) skill. Done when the STLs exist and every interference check reads 0 mm³.
6. **Renders.** Follow [RENDERS.md](../keyboard-pcb/RENDERS.md). Done when bare board, board with parts, case, full build and a side view exist, plus one sheet with all of them.
7. **BOM.** Follow [BOM.md](BOM.md). Done when every part has a quantity for the whole keyboard, a search term, and the polarity and assembly notes.
8. **Firmware.** Follow [FIRMWARE.md](FIRMWARE.md). Done when every role (central, peripherals, dongle) compiles to a `.uf2`, from a pin map read out of the final board.
9. **Hand over.** Write a README with the specs table, the renders and the regeneration commands. Put the hardware and firmware in the repos the user chose, on branches. Commit only when asked.

After any change at step 3 or later, re-run everything downstream of it: PCB, DRC, gerbers, case, fit check, renders. Check the pin map against the firmware too, so no output is left stale.
