# DC-DC converter case

Snap-lid case for a 51 x 26.12 x 14 mm DC-DC buck module (CC/CV, two
trimpots).

- Base: tray; the PCB drops onto four posts with locating pins in its
  mounting holes. Two pairs of slots through the long walls, level with the
  floor, take zip ties: each tie goes in through one wall, across the floor
  under the PCB and out through the other wall. Both end walls have a notch,
  open to the top, in front of the screw terminals, so the board goes in with
  the wires already fitted.
- Lid: plate with a lip that sits in a rebate of the base wall; four snap
  beads on the long sides. Window over the two trimpot screws, vent slots over
  the regulator / inductor. Pry it off with a screwdriver in the slot on the
  front long wall.

The model is `DCDC_Converter_Case.FCStd`, edited directly in FreeCAD; no
script builds it.

## Document layout

| Object | What it is |
|---|---|
| `Params` | spreadsheet with every dimension; change a value in column B and recompute |
| `Case / Base` | PartDesign body: Shell, Cavity, Rebate, Posts, Pins, PinChamfer, WireNotches, SnapGrooves, TieSlots, PrySlot |
| `Case / Lid` | PartDesign body: Plate, PlateChamfer, Lip, Tongues, SnapBeads, PotWindow, Vents |
| `Board / PCB`, `Board / Components` | the PCB with its holes and rough blocks for the big parts, for checking the fit; not printed |

Every sketch is fully constrained and its dimensions are bound to `Params`
by expressions. A few small margins are numbers inside an expression rather
than cells: the lip ends 0.2 mm above the rebate floor (`lip_z`), the wire
notches start 0.3 mm below the PCB top (`notch_z`), the tongues are 0.2 mm
narrower than their notch on each side, the snap grooves are 0.5 mm longer
than the beads at each end, and the beads sit 0.05 mm inside the lip face.
To change one, open the sketch and double-click the dimension, or edit the
formula in the `Derived` block of `Params`.

Frame: origin at the PCB corner next to the 220 uF capacitor, x along the
51 mm side (input terminal at x = 0), y along the 26.12 mm side, z up, z = 0
is the underside of the case. The lid is modelled in place, on the base.

## Editing

- Move or resize an opening, slot or notch: edit its values in `Params`.
- `in_notch_yb` holds a formula (`pcb_w + pcb_clear`): the input notch runs up
  to the inner wall. Replace it with a number to end the notch earlier.
- Number of vent slots: `vent_n`; the snap beads and grooves are a pattern of
  two, `2 * bead_x` apart.
- New opening in the lid: select the top face, new sketch, draw, Pocket.
- The two chamfers (`PinChamfer`, `PlateChamfer`) refer to edges of the
  feature before them. If one breaks after a change in the tree above it,
  edit the chamfer and pick the edges again: the top edge of each of the four
  pins; the outline of the lid's top face.
- The components in `Board` are placed by plain numbers in their Placement
  (only their height above the floor follows `Params`).

## Not checked automatically

The old build script printed these on every run; now they are up to you
after a change:

- each body is one valid solid (Part > Check geometry);
- interference, which must be 0 for all five pairs: base / lid, base / PCB,
  lid / PCB, base / components, lid / components (show `Board` and look, or
  make a boolean Common of the two).

Values marked MEASURE in the `Params` notes were estimated from a photo:
check them with calipers before printing.

## Printing

`stl/Base.stl` prints as exported. `stl/Lid.stl` is exported turned over,
outer face on the bed. `step/Base.step` and `step/Lid.step` are in the model
position. To re-export after a change: select the body, File > Export, STL or
STEP; turn the lid over in the slicer.
