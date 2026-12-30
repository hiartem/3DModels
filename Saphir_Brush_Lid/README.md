# Saphir shoe brush lid

Slip-on cap that protects the bristles (30.8 x 15.35 x 40 mm) of a small
Saphir shoe brush. It covers the bristles only; the rim stops against the
wooden handle.

- Five ribs on each long wall press in between the six bristle tufts near the
  handle and hold the lid by friction.
- The mouth flares out in a cone that guides the bristles in, so they do not
  catch on the rim and bend outwards.
- Three holes in the closed end let the bristles dry.

The model is `Saphir_Brush_Lid.FCStd`, edited directly in FreeCAD; no script
builds it.

## Document layout

| Object | What it is |
|---|---|
| `Params` | spreadsheet with every dimension; change a value in column B and recompute. Do not type over the "Derived" block |
| `Lid` | PartDesign body: Shell, Cavity, MouthCone, MouthConeCavity, Vent + Vents, MouthLeadIn, ClosedEndChamfer, Rib + GripRibs |
| `Reference / Bristles` | the measured bristle block, for checking the fit; not printed |

Frame: origin at the centre of the closed end's outer face, X along the width,
Z towards the handle.

## Editing notes

- `cav_t` (18 mm) is the inside length of the short walls. It is set directly
  and does not follow `hair_t`; `hair_gap` only affects the width.
- Too loose / too tight: change `rib_h` (default 1.6). Opposite ribs are
  `cav_t - 2 * rib_h` = 14.8 mm apart, which presses about 0.3 mm into the
  bristles per side. Change `rib_h` together with `cav_t`.
- The mouth cone is `cone_h` (5 mm) high and flares `cone_out` (2 mm) per side.
  `rib_top` follows `cone_h` so the ribs start below the cone.
- The rim is `out_w` x `out_t` plus the cone = 38.6 x 25.2 mm. The handle was not measured;
  if it is smaller than that, the rim overhangs it slightly.

## Printing

`stl/Lid.stl` prints as exported: closed end on the bed, no support.
