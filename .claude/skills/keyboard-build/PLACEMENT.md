# Placement

Python with `shapely` (and `matplotlib` for the top-view plot), in KiCad's frame: mm, y grows down. Design one half (the left), then mirror it. Write everything downstream needs to `design.json`. Reference implementation: `layout.py` and `design.py` in `~/projects/diamond/slim_diamond`.

## Angle convention

Treat a rotation as clockwise on screen, in y-down data: `shapely.affinity.rotate(shape, r)` produces exactly that. A KiCad footprint's orientation is **−r**. QMK's `r` is the same clockwise-on-screen angle. One convention everywhere: mixing signs gives wrongly rotated parts and phantom collisions.

## Key layout

- **QMK info.json:** when `rx`/`ry` are given, `(rx, ry)` is the key's centre in units (multiply by 19.05), rotated by `r` about itself.
- **STL source:** take the key positions from the switch cutouts, and the angles from each row's axis.
- Express the keys in the middle column's frame. Keep the column splay angles and the stagger in **absolute mm**, then repack at the target pitch. Choc caps are 17.5 × 16.5 at an 18 × 17 pitch, with a 0.5 mm gap.
- **Pack** by bisection: push each splayed column, the pinky and the thumbs in along their axis until the caps are 0.5 mm apart.

## The keep-out

What hangs under the PCB, per switch, at real pad extents. For a Choc hot-swap socket: body box (−2.45..7.75, −8.45..−1.25), pad 1 box (−4.8..−2.2, −7.25..−4.75), pad 2 box (7.225..9.775, −5.05..−2.55), plus the pin holes. For a reversible board, union this with its x-mirror. An undersized keep-out shows up later as DRC edge and clearance errors.

## The tent

The floor is flat on the desk and the PCB rises towards the inner edge.

- `z_out = socket depth + air`: the PCB's height above the floor at the outermost key.
- For each part under the PCB with height `h` and outermost x `x_p`: `slope ≥ (h + air − z_out) / (x_p − x_out)`. The tent is the largest of these.
- A battery under sockets needs `h = battery + socket depth`.
- Past the outermost key the PCB is at its lowest, so a part there is infeasible (an infinite slope), never "free". Otherwise a filled-in corner silently attracts the battery or connector.
- The tilt swings a tall part's bottom towards the inner wall by about `h · sin(tent)`. Keep tall parts 1 mm off walls.

## Searches

All of these are coarse-to-fine grids with hard constraints and an explicit score. Pin a result once you've accepted it (for example `XIAO_SPOT = ((x, y), angle)`), so later tweaks don't move it.

- **MCU.** Search the MCU and power switch together: the switch sits beside the USB end, with a routing channel to the MCU's pads.
  - Constraints:
    - Its rectangle includes the castellation pads that reach past the module.
    - It keeps a ≥ 1.6 mm **routing channel** from every socket.
    - It touches the key area, and the strip in front of the USB end is outside the keyboard.
    - The fab-tier size limit holds.
    - It needs no more tent than the battery does.
  - Score: growth in outline area.
- **Battery.** Anywhere inside the case, off the MCU. Score: required tent, ties broken towards the inner wall.
- **Battery connector.** Pick the socket-free spot that needs the least tent, ties broken by distance to the battery. Leave room in front of the opening for the plug and its leads (about 9 mm, kept off the battery and the MCU), and try all four orientations. Taking the first free spot found can put it on the outer side and double the tent.
- **Connector / power switch.** Socket-free spots at an outside edge, with the lever or USB facing out. Re-check that every edge it uses stays reachable when the halves are joined. To fill a notch, take the convex hull of its neighbours, then put the part on the hull edge with its lever along the outward normal; take the middle of the stretch that fits, for routing room.
- **Screws.** Into standoffs: the head clears the switch housings, and the standoff clears everything under the PCB plus the battery + 1.5 mm. Through a plate into a solid base: the countersink clears the switch flanges and the solder-blob zone, the pilot keeps a wall from every pocket, and the base must be deep enough there for the screw (near the outer edge it often isn't).
- **Every part needs routing room**, not just clearance. Keep ≥ 1.6 mm from its pads to any socket or module, or the router can't reach it.
- **When the board won't route**, have the search save its runners-up (distinct spots, in score order), and route each until one completes. A spot 1 mm and 5° away can route where the best one doesn't.
- **Floor magnets.** Greedy farthest-point picks, away from the antenna (8 mm) and screws. **Seam magnets** sit near the ends of the straight seam, with their bosses clear of every part against the inner wall.

## Outline

**Shaped outline** (e.g. "looks like a diamond when joined"). Take the fewest-facet convex polygon around *both halves mirrored at the seam*: start from the convex hull, and repeatedly drop the edge whose removal (extending its neighbours to meet) adds the least area, down to about 10 sides. Then cut it at the seam. Joined, the halves form one symmetric faceted shape. Any part with an outside face (USB, lever) shapes the polygon too. The search should score candidate positions by the joined hull's area, with the USB and lever strips required outside it. A shape has to work in both modes: stacked halves coincide in plan, so only side by side shows the full shape from above.

**Default outline:**

- Union: keycaps + clearance, the socket keep-out + 0.65 mm (outer keys' pads reach past the caps), the MCU and parts + 0.65 mm, and the straight seam strip.
- Close slots under 8 mm with a miter `buffer(+4).buffer(−4)`.
- Leave out `simplify()`: it shaves clearance unpredictably.
- PCB = cavity − 0.3 mm. Case = cavity + wall, cut flat at the seam.

## Mirror and magnets

The right half is the mirror image about the seam, so both outlines and both magnet sets coincide when the halves are stacked or joined. Polarity: every left magnet faces out with one pole, every right magnet with the other.
