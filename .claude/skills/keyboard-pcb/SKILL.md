---
name: keyboard-pcb
description: Generate, route and verify a keyboard PCB in KiCad from code: footprints, KiCad's Python in a container, Freerouting, DRC, JLCPCB gerbers. Use when building or changing a keyboard PCB, routing one, or fixing its DRC.
---

# Keyboard PCB

The board is **generated**, from placement data (`design.json`: key centres and angles, part positions, outline) by scripts that run headless. Nothing is hand-placed in the KiCad GUI. Worked example: `footprints.py`, `build_pcb.py`, `route.sh`, `kicad.sh` in `~/projects/diamond/slim_diamond`.

## Toolchain

- **KiCad 9** runs in `docker.io/kicad/kicad:9.0` via [`scripts/kicad.sh`](scripts/kicad.sh), which runs it as you (`--userns=keep-id -e HOME=/tmp`). Without that, `SaveBoard` fails silently or with `Permission denied`.
- **Freerouting 2.x** (`gh release download -R freerouting/freerouting`) needs **Java 25** (class version 69). Get a Temurin JRE from `api.adoptium.net` if the system Java is older. Run it headless: `java -jar freerouting.jar -de in.dsn -do out.ses -mp 100 --gui.enabled=false`. Its `--help` hangs.
- **Python** with `shapely` for geometry.

## Steps

1. **Footprints.** Write them as text (`(footprint … (version 20241229))`) into a project `.pretty` library, with an `fp-lib-table` using `${KIPRJMOD}`. Base pad positions on a licensed source and credit it: kiswitch (MIT) for Choc hot-swap, Seeed's OPL library for the XIAO. Done when every part has a footprint whose pads match the keep-out used in placement.
2. **Board.** In KiCad's Python: `NewBoard`, `SetCopperLayerCount(2)`, the default netclass, `m_CopperEdgeClearance = 0.3 mm`, the Edge.Cuts outline as segments, then `FootprintLoad` + `SetPosition` + `SetOrientationDegrees(−r)`. Assign a net to **every** pad. Assign MCU pins to keys by angle around the MCU (cyclic shift, shortest total). Write the pin map to `pinout.json` for the firmware. Before exporting the DSN, add:
   - an edge-ring rule area (no tracks or vias), so the router respects the edge clearance;
   - a `.kicad_dru` file containing `min_resolved_spokes 1`.
   Then `ExportSpecctraDSN`.
3. **Route.** Freerouting, DSN → SES.
4. **Finish.** `ImportSpecctraSES`, then add the pours on both faces and any no-pour areas (antenna), fill them, add the stitching vias, and fill again.
5. **Verify.** `kicad-cli pcb drc --format json`. Done when it shows no errors and 0 `unconnected_items`. Fix the cause in the generator and re-run steps 1–5; `route.sh` is the whole loop.
6. **Fab.** `kicad-cli pcb export gerbers` (Cu, Mask, Silkscreen, Edge.Cuts on both faces, `--no-protel-ext --subtract-soldermask`) and `export drill --excellon-separate-th --excellon-units mm`. Zip the flat files. Done when the zip holds 10 files and the board bounds fit the fab tier.

For a reversible board (one design, both halves), read [REVERSIBLE.md](REVERSIBLE.md) before step 1. For renders, see [RENDERS.md](RENDERS.md).

## Router and DRC gotchas

Each of these cost a debugging loop. Build them in from the start.

- **Rule areas export as full keepouts.** A "no pour" area in the DSN blocks tracks too. Add no-pour areas (the MCU antenna) *after* routing.
- **Pours make GND a plane.** With GND zones present at export, Freerouting won't route GND to pads the pour can't reach, such as module bottom pads. Add the pours after routing, so GND gets real tracks.
- **Netless pads lose their clearance.** Freerouting routes through them. Give every pad a net: shield and mounting tabs to GND, a switch's unused throw to its common pin.
- **Freerouting skips the copper-to-edge rule.** Fence the edge with the ring rule area (outline with an inset hole) before export.
- **Overlapping pads with one number** (SMD on F + SMD on B + a plated hole) count as separate pins that each need a track. Use one `thru_hole` pad instead.
- **Drill offset:** `(at)` is the hole, and `(drill d (offset dx dy))` moves the *copper*.
- **Stuck at 1–2 unrouted:** first look at a tracks-only render (delete the zones, `export svg`, `rsvg-convert`) to find the congestion. Widen channels at placement. If it's still stuck, sweep rule pairs (track 0.2 with clearance 0.15/0.16/0.17/0.18, JLC minimum 0.127) and keep the first pair that routes completely. A second Freerouting pass started from the SES didn't work reliably.
- **Stitching vias:** keep a via only if a ring of points at radius via/2 + clearance falls inside *both* filled pours, and it is more than 1 mm from existing vias. `SHAPE_POLY_SET.Contains(p, -1, x)`: `x` is a tolerance, not a minimum distance inside.
- **SWIG:** stripping a loaded board can break `FOOTPRINT(board)`, so build fresh boards with `NewBoard`. Leave `Reference().SetVisible` alone: it fails on some objects.
- **Silkscreen:** text ≥ 0.8 mm, and off the Edge.Cuts and pads (the fab clips it otherwise).
