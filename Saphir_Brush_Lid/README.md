# Saphir shoe brush lid

Slip-on cap that protects the bristles (30.8 x 15.35 x 40 mm) of a small
Saphir shoe brush. It covers the bristles only; the rim stops against the
wooden handle.

- Five ribs on each long wall press in between the six bristle tufts near the
  handle and hold the lid by friction.
- Three holes in the closed end let the bristles dry.

The model is `Saphir_Brush_Lid.FCStd`, edited directly in FreeCAD; no script
builds it.

## Document layout

| Object | What it is |
|---|---|
| `Params` | spreadsheet with every dimension; change a value in column B and recompute. Do not type over the "Derived" block |
| `Lid` | PartDesign body: Shell, Cavity, Vent + Vents, MouthLeadIn, ClosedEndChamfer, Rib + GripRibs |
| `Reference / Bristles` | the measured bristle block, for checking the fit; not printed |

Frame: origin at the centre of the closed end's outer face, X along the width,
Z towards the handle.

## Editing notes

- Too loose / too tight: change `rib_h` (default 1.2; 0.3 of it is taken up by
  `hair_gap`, so the ribs press 0.9 mm into the bristles per side).
- Bristles catch on the rim: raise `hair_gap`.
- The rim is `out_w` x `out_t` = 34.6 x 19.15 mm. The handle was not measured;
  if it is smaller than that, the rim overhangs it slightly.

## Printing

`stl/Lid.stl` prints as exported: closed end on the bed, no support.
