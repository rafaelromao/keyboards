---
name: keyboard-case
description: Generate a 3D-printable keyboard case (STL) from the PCB outline and placement: tent, faceted walls, standoffs, magnets, port openings, interference check. Use when designing, changing or checking a printed keyboard case or its tenting.
---

# Keyboard case

A tray under the tented PCB, built as a solid in Python with `manifold3d` from `design.json` (outlines, tent, parts, screws, magnets). Worked example: `case.py` and `check_fit.py` in `~/projects/diamond/slim_diamond`.

## Frames

- **PCB frame:** KiCad plan x, y (mm, y down), and z above the PCB's bottom face.
- **Desk frame:** the floor on the desk at z = 0, and the PCB tilted up towards the inner wall by the tent θ, pivoting at the inner wall. A point (x, zp) in the PCB frame, with `u = x − wall`, maps to `X = wall + u·cosθ − zp·sinθ` and `Z = Z₀ + u·sinθ + zp·cosθ`. Plan outlines shrink across the tent: `X = wall + (x − wall)·cosθ`.
- Build in desk-frame plan coordinates (still y down). **Mirror y once at the end** so the STL has real handedness. The other half is the result mirrored in x about the seam.

## Steps

1. **Body.** Use `CrossSection(points, FillRule.NonZero)`. KiCad outlines run clockwise, and the default fill rule silently gives an empty solid. Inset the case outline by the facet size, extrude it, and trim it under the plane parallel to the PCB at PCB top + rim. Then `Manifold.minkowski_sum` with an **octagonal bicone**: 45° facets on the top and bottom edges and the corners, with walls no thicker than the outline. Trim the seam back to a flat plane and the bottom to z = 0.
   **Leaning walls** (a gem side profile when the halves are stacked, convex outlines only): take the convex hull of the rim (the outline on the tilted top plane) and a floor GIRDLE mm wider (offset with a miter join, kept at the seam). Every wall becomes one flat facet; stacked, the floors meet at the widest line. Keep the rim where it is, because the PCB drops in from the top, so the bulk goes into the floor flare.
2. **Cavity or solid base.** Either subtract the cavity prism from the floor up and add standoffs (a cylinder per screw, trimmed under the PCB plane, with a pilot hole), or, for a sturdy, quiet build, subtract the cavity only above the PCB's bottom plane. That leaves a solid base, with a pocket per part (its footprint plus TOL around, its height plus TOL deep, as PCB-frame slabs mapped to the desk frame), a battery bay from the floor up that includes the plug room, and pilot holes.
3. **Plate** (when asked): a separate part, flat in the PCB frame. For Choc v1 (datasheet CPG135001D01): 13.8 mm body through the plate, 15 mm flange 2.2 mm above the PCB, clips take ≤ 1.3 mm plates. So use a 1.2 mm plate 1.0 mm over the PCB, with cutouts 13.8 + 2·tol. Pocket its underside over every solder blob on the switch face (jumpers, filled holes, castellations), as a zone symmetric enough to cover both halves' positions. Add support pillars where the PCB top is free, and spacer bosses at the screws. Flat-head screws countersink into plate + boss (2.2 mm solid). Export it top face down for printing. The case rim rises flush with the plate top.
4. **Magnets.** Floor pockets from below, leaving a 0.5 mm skin. Seam pockets from outside, each backed by a boss inside where the wall is thinner than the magnet, kept low and clear of the parts under the PCB.
5. **Openings.** A box through the wall in front of each USB port and switch lever, oriented by that part's own angle, centred at the part's desk height under the tilted PCB.
6. **Retention.** A low fence on the floor around the battery, with gaps for leads and fingers.
7. **Check.** Extrude each part under the PCB (sockets with pins, MCU, connector, switch), and the PCB itself, as slabs in the PCB frame. Map them to the desk frame and intersect each with the case. Intersect the battery with the case and with the sockets. With a plate, also check: the plate against the case, the switch bodies against the plate, a blob-height slab over the solder zone against the plate. Check every screw and every magnet against the pockets. Done when **every volume is 0 mm³**, with each line printed.
8. **Export** binary STLs for both halves. Report the size, the height at the seam and at the outer edge, and the genus: a jump in genus means a pocket broke through a wall.

When the check fails, fix the cause upstream in placement, then regenerate and check again. A standoff through the battery means the screw search didn't avoid it. A connector into a wall means the tilt swing: keep tall parts 1 mm off walls.
