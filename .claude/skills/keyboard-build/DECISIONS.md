# Keyboard decision tree

Ask the frontier in rounds, each with a recommended answer. Settle the facts yourself first: read the user's existing layouts, photos, STLs and firmware, and check which tools are installed. Parents come before children.

## Root constraints (ask first)

- **Fabrication tier.** The JLCPCB cheapest tier is 2 layers, 1.6 mm and **at most 100 × 100 mm**, ordered in 5s. That limit drives every size decision below.
- **Assembly.** "Hand-solderable with an iron" rules out pads under modules unless they get plated holes you can feed solder through, and favours larger SMD pads.
- **Look.** The case style to resemble ("like the Diamond", faceted, rounded), and how much bulk is acceptable.

## Keys

- **Spacing.** Choc 18 × 17 vs MX 19.05. Keep the source's angles and its absolute stagger in mm, and repack at the new pitch.
- **Keycap sizes.** All 1u is smallest and gives one cap type.
- **Hot-swap or soldered.** Hot-swap adds about 1.85 mm under the PCB everywhere: it sets the outer edge height.

## Electronics

- **MCU.** XIAO nRF52840 by default (11 edge GPIO). With BLE plus a battery, also decide power switch, reset and battery connector.
- **Wiring.** A matrix with diodes, or diodeless (one pin per key). Count the pins: diodeless with more keys than edge GPIO needs extra pins, such as the XIAO's NFC1/NFC2 pads, freed for GPIO in firmware.
- **Reversible or mirrored boards.** Reversible means one fab order instead of two, but the MCU pins mirror. That costs jumpers, footprints on both faces, and reserving room for both faces' sockets ([REVERSIBLE.md](../keyboard-pcb/REVERSIBLE.md)).
- **Battery.** Size, a connector (JST PH 2.0 is "easy to connect") or soldered leads, and the polarity convention.

## Mechanics

- **Where the electronics sit.** This decides the **tent**: the PCB tilts so the tallest part under it gets its height, and the outer edge stays as low as the sockets allow.
- **Joining.** Magnetic unibody (a straight seam wall, seam magnets), back-to-back stacking (flat floors, floor magnets, opposite polarity on each half), both, or neither.
- **Unibody spacing.** As tight as possible (the seam at the innermost keycap) or the source's natural gap. Tight can push the MCU out of the inner band, so re-check its placement afterwards.
- **Case generation.** Generate a first parametric case, or deliver outlines only.

## Delivery

- Where the hardware lives (repo and folder), and where the firmware shield lives.
- The name.
- Extras: BOM source (AliExpress, LCSC), renders, assembly guide.
