# ImpulseRC Apex HD 7": Caddx Ratel Pro camera holder + antenna tail

- **CamHolder**: a sleeve around the 19 x 19 mm Ratel Pro that fills the gap
  to the Apex HD carbon camera side plates (made for a 20 mm DJI camera plus
  2 x 1 mm shims = 22 mm). The camera's two M2 side screws go through the
  carbon plates and the sleeve walls.
- **ElrsMount** (lower tail part): an open frame over the two rearmost 20 mm
  standoffs, with two eyelets holding a horizontal 2.4 GHz ELRS T antenna.
- **SmaMount** (upper tail part): sits on top of it on the same standoffs. An
  open channel rising at 45 deg to a plate for the two-hole SMA flange of the
  5.8 GHz VTX pigtail (Rush Max Solo, MMCX -> SMA).

The model is `ApexHD7_RatelPro_Tail.FCStd`, edited directly in FreeCAD; no
script builds it.

## Document layout

| Object | What it is |
|---|---|
| `Params` | spreadsheet with every dimension; change a value in column B and recompute. The "Derived" block below the inputs is formulas, do not type over it |
| `ElrsMount` | PartDesign body: LowCollars, LowArms, BraceA / BraceB (the two straight bars of the X), EyeletR / EyeletL, TubeBore, SnapSlit, VtxRelief, StandoffBores |
| `SmaMount` | PartDesign body: ArmWalls (plan view), ArmProfile (side view cut), UpCollars, SmaPlate, ArmFloor, CollarTie, VtxRelief, StandoffBores, SmaPlane + SmaHole, FlangeHoles |
| `CamHolder` | PartDesign body: Sleeve, ScrewHole |
| `Reference` | camera, standoffs, carbon camera plates, VTX with its MMCX plug, SMA flange and VTX antenna, T antenna; simple boxes / cylinders bound to `Params`, not printed |

Every sketch is fully constrained and its dimensions are bound to `Params`
by expressions. Small overshoots of a cut (0.1 - 1 mm) are numbers inside the
sketch dimension's expression: open the sketch, double-click the dimension.

Frame: X right, Y forward, Z up. Tail origin: midpoint between the rear
standoffs, on the lower plate; the tail runs back along -Y.

`CamHolder` is modelled around its own origin (camera axis along Y, the M2
hole at the origin) and the body is moved to a schematic place at the nose by
`cam_at_y` / `cam_at_z`. These two only move the picture.

## Editing notes

- `sma_back` sets how far back (and so how high) the SMA plate is. The default
  suits about 30 - 45 mm of free cable; increase it for a longer pigtail.
- `t_back` sets how far back the T antenna is.
- `brace_front` / `brace_back` are where the X brace meets the arms. Keep
  `brace_back` ahead of the eyelets (`t_back` minus about 6); lower it if you
  lower `t_back`.
- The standoff bores are hexagons for 5 mm (across flats) hex standoffs, flats
  facing left and right. `so_d` is the size across flats, `so_fit` the total
  play; raise `so_fit` if the printed bore is tight.
- `low_h` splits the standoff height between the two parts.
- `plate_edge` is where the arm starts to rise; it must be behind the rear
  edge of the top carbon plate.
- The arm is fixed at 45 deg: it prints without support, and the profile
  sketches, `SmaPlane` and the `VTX_Antenna` reference all rely on it.
- `VtxRelief` thins the collars where the VTX sits between them (1.5 mm wall
  beside the hex bore). `vtx_clear` trades that wall against room beside the
  VTX. In `SmaMount` it stops `vtx_top_clear` above the VTX; from there up the
  collars are full thickness (2.4 mm).
- After a change both bodies must still be one solid each.
- The sleeve corner radius is `sleeve_r` = the smaller of `sleeve_r_max` and
  what the side wall allows.
- Sketch dimensions that are a signed position (for example
  `-so_half`) are stored as a positive distance with a negated expression.
  If a change makes such a position cross zero, the sketch flips: redo that
  dimension.

## Assembly

0. Turn both rear standoffs so that two flats face left and right, and tighten
   them; the hex bores fit only that way (or 60 deg from it).
1. Snap the T antenna into the eyelets from behind. Slide `ElrsMount` over the
   rear standoffs.
2. Thread the MMCX end of the pigtail through the SMA hole from outside, until
   the flange lies on the plate. Fix the flange with two M2 x 6 screws; they
   cut their thread in the plate. For nuts, set `flange_hole` to 2.2 and use
   M2 x 8.
3. Lead the cable down through the open underside of the arm, slide `SmaMount`
   over the standoffs and push the MMCX plug into the VTX.

## Not checked automatically

The old build script printed, for both parts, that the shape is valid, is one
solid, and its volume and bounding box. After a change look at this yourself:
Part > Check geometry on the body, and that the body is still one piece. Nothing checked fits against the
frame: show `Reference` and look, or use a boolean Common.

Values marked MEASURE in the `Params` notes are estimates: check them with
calipers before printing.

## Printing / export

- `stl/ElrsMount.stl`: as modelled, flat on the bed.
- `stl/SmaMount.stl`: as modelled, collars on the bed. The 45 deg arm needs no
  support; the tie between the collars is a 27 mm bridge.
- `stl/CamHolder.stl`: sleeve standing on its end (turned 90 deg about X).
- `step/*.step`: bodies as placed in the document.

To re-export after a change: select the body, File > Export, STL or STEP.
Stand the sleeve on its end in the slicer.
