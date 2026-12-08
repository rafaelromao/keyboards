# Reversible boards

One PCB for both halves. The left half puts its parts on the B face; the right half is the same board turned over, with its parts on the F face. Every footprint therefore carries its part on **both** faces, and only one face gets populated. Put the instruction on the silkscreen (`LEFT: parts on this face` on B, `RIGHT: …` on F).

## Choc hot-swap

- Sockets: the B face as kiswitch has it (pad 1 at (−3.5, −6), pad 2 at (8.5, −3.8)), and on the F face its x-mirror.
- Switch-pin holes: (0, −5.9) shared, (+5, −3.8) for the B socket, (−5, −3.8) for the F socket.
- Each face's pad 1 overlaps the other face's pin hole. Make it a custom polygon pad: the rectangle minus a circle of radius hole + 0.3 mm.
- Nets: pad 1 → GND and pad 2 → key on both faces. The F and B pad 2 of each key must be joined by a track: one more connection per key, so leave routing room.

## XIAO (castellated, flat)

- **Name pads by location**, as the B-mounted (left) half sees them: `Li` = pin `i` of the left half. On the right half the module is mirrored, so `Li` carries pin `15 − i`.
- One `thru_hole` pad per location: 3.2 × 1.7 mm, pulled 0.57 mm outwards so the iron reaches it, with a 0.5 mm hole under the castellation.
- **Pins whose roles swap** (XIAO: L1–L3 are D0–D2 on one half and VBUS/GND/3V3 on the other) need jumpers. Wire one solder jumper per face: the L1–L3 jumpers on F, the L12–L14 jumpers on B, all landing on the same key nets. You bridge the jumpers **on the face opposite the module**. Place them inside the module's outline, clear of the switch housings above and of the module's bottom pads and SWD pads. Silkscreen: `XIAO on B: bridge D0-D2`.
- **Bottom pads** (VBAT, GND, NFC1): a plated hole at the position for each face (Seeed's F positions, and their x-mirror), fed with solder from the other face. The unused face's holes sit under bare module areas.
- **Antenna end:** a no-pour area on both faces, added after routing.
- Silkscreen labels sit inside the outline, never past the board edge.

## Power switch / JST

The same part on F and, mirrored, on B, in one footprint sharing the NPTH locating holes. Number the pads alike on both faces, so each face's copy is wired the same way.

## Keep-out

The placement keep-out is the union of both faces' sockets, so the MCU, battery and screws clear the sockets on whichever face they hang from.
