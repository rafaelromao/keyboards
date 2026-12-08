# Renders

KiCad's own ray-tracer, headless: `kicad-cli pcb render`. It renders a board file, so each view is a scratch board in a hidden, gitignored `.render/` folder; only the images go into `renders/`. Worked example: `vrml.py`, `render_boards.py`, `render.sh` in `~/projects/diamond/slim_diamond`.

## Stand-in models (VRML)

Write simple shapes as VRML 2 `IndexedFaceSet`s (meshes from `manifold3d`):

- Units are **0.1 inch**: divide mm by 2.54.
- Model +Y = board −y, so flip y and reverse the triangle winding.
- z = 0 is the copper of the face the footprint sits on.
- Use `solid FALSE` and set a `diffuseColor` per part.

Models: switch + keycap, with the socket at negative z; MCU, connector and power switch, drawn as mounted on F (KiCad mirrors them when flipped). The case and battery are whole meshes in the PCB frame (`z` above the PCB bottom − 1.6), attached to a footprint at the design origin.

## Variants (KiCad Python)

- **bare:** clear every footprint's `Models()`.
- **parts:** as built, e.g. the left half with the MCU, connector and power switch under the board. Don't flip the footprints: `fp.Flip` mirrors a footprint about its own centre, so its pads move off their tracks and an asymmetric model (USB end) points the wrong way. Keep the footprint as it is and turn only its models over: `m_Rotation = VECTOR3D(0, 180, 0)` and `m_Offset = VECTOR3D(0, 0, -board thickness)` on each of `fp.Models()`. Then check a bottom render: castellations on their pads, USB at the edge. Add the battery model.
- **full:** parts + the plate + the case model.
- **Model only** (case alone, or several halves): a fresh `NewBoard` whose Edge.Cuts is a **0.1 mm** speck, carrying one model. The camera centres on the board, so put the speck at the model's centre, inside a floor. A larger speck casts a visible shadow on the render floor. Zoom isn't linear in board size, so calibrate it with `--quality basic` tests (here: 0.0016 for one 96 mm half, 0.001 for the joined pair).
- **Both halves:** build the scene as meshes in the desk frame (case, PCB slab, switches + caps, battery) and write it as one VRML file. Joined as a unibody: add the half mirrored about the seam. Stacked back to back: add it mirrored in z, since the other half turned over is this one mirrored in height.

## Views

`--quality high --background opaque -w 1600 -h 1200`:

- top / bottom: `--side top|bottom`
- isometric: `--rotate '-40,0,25' --zoom 0.85`
- from below: `--rotate '140,0,-25'`
- tent: `--side front`
- for the scenes: joined `--side top` and isometric; stacked at `--rotate '-60,0,25'` and `--side front`

Combine them all into one sheet: `magick montage -label … -tile 4x2 -geometry 800x600+12+12 -title <name> renders/all.png`, with the placement plot as the last tile. Look at every image before handing over: a wrong zoom, a missing model and a mis-flipped part are only visible there.
