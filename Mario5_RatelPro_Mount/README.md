# Caddx Ratel Pro mount for the SpeedyBee Mario 5

A rigid pair of side plates that put a Caddx Ratel Pro (19 × 19 × 27 mm, one
M2 hole per side) into the Mario 5's CNC camera heads at a fixed tilt. They
replace the stock silicone bushings and use the same keyed D hole, so nothing
on the frame changes.

**Printed parts: MountR, MountL (mirror pair). Hardware: 2 × M2 × 8.**

## How the frame holds a camera

The Mario 5 clamps the camera between two CNC aluminium heads. Each head has a
D-shaped through hole, and the stock camera sits on two silicone bushings
(SpeedyBee's `MARIO5-TPU-CAM.stl`):

| | mm |
|---|---|
| Bushing: key / flange / key | 1.5 / 1.5 / 2.0 (5.0 total) |
| Key outline | 11.2 × 11.6, mirror-symmetric D |
| Flange outline | key grown by 1.1 |
| Stock pivot holes | 3 × Ø2.1: two at the front (axis height and 3 mm lower), one at the back |

Flipping a bushing puts the 1.5 or the 2.0 mm key into the head, which is how
the frame takes 20 or 19 mm cameras. From that: **the heads' inner faces are
26 mm apart, and a 19 mm camera sits 3.5 mm off each head.** The key outline,
the flange and the hole positions in `ratel_mount.py` are lifted straight from
SpeedyBee's STL; orientation (flat side of the D forward, big lobe up and
back, holes at the front) was checked against a side photo of the frame.

## The mount

Each side is one piece, built outward from the head's inner face:

| layer | mm | what |
|---|---|---|
| D key | 2.0 into the head | same outline as the stock bushing, −0.1 per side, 0.3 lead-in chamfer |
| plate | 3.5 | sets the 19 mm spacing; a rounded rectangle following the camera, plus the stock flange footprint so the key is always backed |
| rails | 1.0 proud, 1.5 wide | trap the camera's top and bottom edges (19.3 mm apart) at the chosen tilt |

The M2 screw goes from outside the head, through the key and plate, into the
camera's threaded side hole. Because the rails hold the angle, the screw only
clamps; the camera cannot rotate in a crash the way it can on the silicone
bushings. The plate stays clear of the camera and of the head's D hole in the
model (zero overlap, key touching the hole), with a Ø2.3 clearance hole.

Default tilt is 25°, pivot on the stock "high" hole (camera axis at the D
centroid). `pivot="low"` uses the other stock hole, 3 mm down.

## Check before printing

- **Camera hole:** the model assumes the Ratel Pro's M2 hole is vertically
  centred on the 19 mm body (it is, from the photos) and 8 mm behind the front
  face (`cam_hole_from_front`, not confirmed — only the reference camera uses
  it; the mount itself does not depend on it).
- **Key orientation:** hold the print against a stock bushing. The outlines
  match in exactly one way with the camera forward; the symmetric alternative
  points the camera down and back, so it is obvious.
- **Head outline:** the grey heads in the document are a sketch from photos,
  only there to show how the key seats. At 25° the plate's rear-bottom corner
  hangs ~3 mm below the head's edge, in the open space the camera body already
  occupies.

## Change it

All numbers are in `P` at the top of `ratel_mount.py`. Change `tilt`, `pivot`,
`slot_clear`, `boss_clear`, run the script in FreeCAD (Macro → Macros… →
Execute, or `exec` from the Python console, not `freecadcmd`, so the view
state is saved) and it rebuilds the document and rewrites `stl/` and `step/`.

## Print

STL files are laid on the rails, camera face down, zero at the bed corner.
The 19 mm slot floor prints as a bridge between the two rails at 1 mm; no
supports. 0.2 mm layers, 4 walls, 100 % infill (the part is 1.4 cm³).

- **PETG / ASA / nylon**: rigid, best for holding the angle; use `boss_clear`
  0.10 (default).
- **TPU 95A**: crash compliance like the stock silicone; set `boss_clear` to
  0.0 and consider `slot_clear` 0.2.

The one bed-side dimension that matters is the slot width between the rails:
if elephant's foot narrows it, raise `slot_clear` or enable elephant's foot
compensation.

## Files

- `ratel_mount.py` — parametric build script
- `Mario5_RatelPro_Mount.FCStd` — MountR, MountL (blue), RatelPro, HeadR, HeadL (grey, reference)
- `stl/MountR.stl`, `stl/MountL.stl` — print orientation
- `step/MountR.step`, `step/MountL.step` — assembled position (X right, Y forward, Z up, origin at the D centroid)

Sources: SpeedyBee Mario 5 3D print files (`MARIO5-TPU-CAM.stl`,
`MARIO5-TPU-O3O4-new-CNC-L/R.stl`), the Mario 5 installation PDF, Caddx Ratel
Pro product page (19 × 19 × 27 mm), Oscar Liang's Mario 5 frame photos.
