# ImpulseRC Apex HD 7": Caddx Ratel Pro camera holder + antenna tail

- **CamHolder**: a sleeve around the 19 x 19 mm Ratel Pro that fills the gap
  to the Apex HD carbon camera side plates (made for a 20 mm DJI camera plus
  2 x 1 mm shims = 22 mm). The camera's two M2 side screws go through the
  carbon plates and the sleeve walls.
- **AntennaTail**: slides over the two rearmost 20 mm standoffs. Carries an
  SMA bulkhead (5.8 GHz VTX pigtail, Rush Max Solo: MMCX -> SMA) at 45 deg
  up/back and a horizontal 2.4 GHz ELRS T-dipole below it.

The model is `ApexHD7_RatelPro_Tail.FCStd`, edited directly in FreeCAD; no
script builds it.

## Document layout

| Object | What it is |
|---|---|
| `Params` | spreadsheet with every dimension; change a value in column B and recompute. The "Derived" block below the inputs is formulas, do not type over it |
| `AntennaTail` | PartDesign body: CrossWall, Collars, Boom, TBar, TTubeBore, TSnapSlit, TJunctionGap, CableTunnel, SmaPlane + SmaHole, CableWindow, StandoffBores |
| `CamHolder` | PartDesign body: Sleeve, ScrewHole |
| `Reference` | camera, standoffs, carbon camera plates, VTX antenna, T antenna; simple boxes / cylinders bound to `Params`, not printed |

Every sketch is fully constrained and its dimensions are bound to `Params`
by expressions. Small overshoots of a cut (0.1 - 1 mm) are numbers inside the
sketch dimension's expression: open the sketch, double-click the dimension.

Frame: X right, Y forward, Z up. Tail origin: midpoint between the rear
standoffs, on the lower plate. The rear face of the cross wall is at
y = `-collar_r`; the boom runs back from there.

`CamHolder` is modelled around its own origin (camera axis along Y, the M2
hole at the origin) and the body is moved to a schematic place at the nose by
`cam_at_y` / `cam_at_z`. These two only move the picture.

## Editing notes

- `BoomSketch` is the side profile of the boom. The slope is 45 deg because
  the triangle is `tail_h` long and `tail_h` high; the plate thickness is the
  `sma_plate` dimension between the two sloped lines.
- `SmaPlane` is a datum plane lying on the slope (XY plane turned 45 deg
  about X, moved to `sma_y`, `sma_z`). `SmaHoleSketch` sits on it. Move the
  hole along the slope with `sma_pos`. If you change the slope angle in
  `BoomSketch`, change the rotation in `SmaPlane` > Attachment offset and the
  `sma_y` / `sma_z` formulas to match; the `VTX_Antenna` reference too.
- The sleeve corner radius is `sleeve_r` = the smaller of `sleeve_r_max` and
  what the side wall allows.
- Sketch dimensions that are a signed position (for example
  `-so_half`) are stored as a positive distance with a negated expression.
  If a change makes such a position cross zero, the sketch flips: redo that
  dimension.

## Not checked automatically

The old build script printed, for both parts, that the shape is valid, is one
solid, and its volume and bounding box. After a change look at this yourself:
Part > Check geometry on the body, and that the body is still one piece (the
T bar, boom and cross wall must overlap). Nothing checked fits against the
frame: show `Reference` and look, or use a boolean Common.

Values marked MEASURE in the `Params` notes are estimates: check them with
calipers before printing.

## Printing / export

- `stl/AntennaTail.stl`: as modelled, floor on the bed.
- `stl/CamHolder.stl`: sleeve standing on its end (turned 90 deg about X).
- `step/*.step`: bodies as placed in the document.

To re-export after a change: select the body, File > Export, STL or STEP.
Stand the sleeve on its end in the slicer.
