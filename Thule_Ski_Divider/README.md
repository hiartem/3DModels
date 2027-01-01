# Thule box ski carrier divider

Block for the bars of the Thule Box Ski Carrier Adapter (694600; the 6945-6949
kits look like the same profile in other lengths). It lifts the skis 8 mm for
the bindings, keeps neighbouring skis apart, and stops them jumping up on bumps.

The stem is an arc that leans out over the skis on both sides and curls into a
hook. A ski is pushed in until its upper edge meets the arc, so anything up to
31 mm high is held: a thin ski goes in deeper, a thick one stops nearer the tip.

Two hooks run in the strap slots of the bar. An elastic cord on each side ties
the blocks together; it is pressed in from the side, not threaded through.

The idea follows [Thule Ski Carrier add-on](https://www.printables.com/model/835744-thule-ski-carrier-add-on)
by Whitewater; the geometry is our own.

## Dimensions

The bar was measured on 2027-01-01.

| Parameter | mm | What it is |
|---|---|---|
| `bar_w` | 31.71 | width of the bar head above the slots, outside |
| `bar_lip` | 18.82 | flat top of the bar, without the strips, to the upper edge of the slot |
| `bar_slot` | 7.83 | height of the slot opening |
| `bar_depth` | 8.55 | slot depth from the outside of the bar; the hooks reach in 7.55 |
| `strip_span`, `strip_w`, `strip_h` | 19.8, 3.75, 2.63 | the two raised strips on top: outer edge to outer edge, width, height |
| `rope_d` | 3 | elastic cord diameter |
| `lift` | 8 | pad above the flat top of the bar, so 5.4 above the strips; keep at least 2 above `strip_h` |
| `ski_t` | 31 | tallest ski (or pair) the hook must take |

Recompute, check that `slope_room` stays above 0, and export. Print one
`Divider` and try it on the bar with the cord before printing the rest.

- Slides too freely: raise `grip`. Too tight: lower `grip`, or raise `side_clear`
  if the sides rub.
- Thin skis still move: raise `arc_a` (more lean). Skis take too much room along
  the bar: lower it.
- Stronger still: raise `lip_t` (stem at its foot), `root_r` (fillet at the foot)
  and `leg` (side walls). `lip_t` takes room along the bar once per block.
- Cord falls out: raise `rope_snap`. Hard to press in: lower it.

## Assembly

Slide the blocks onto the bar from its end, one between every two skis and one
outside each outer ski, symmetrically about the middle of the bar: 4 skis need
5 per bar, 10 in all. Press a cord into the
channel on each side and knot it outside the end blocks.

To load a ski, slide the block on one side away, put the ski edge under the hook
of the other block, lower it onto the pads and slide the block back until the
arc touches the ski. The hook tip reaches 16 mm out from the stem. The hooks
only limit how far a ski can jump; the straps still hold the skis.

## Document layout

The model is `Thule_Ski_Divider.FCStd`, edited directly in FreeCAD; no script
builds it.

| Object | What it is |
|---|---|
| `Params` | spreadsheet with every dimension; change a value in column B and recompute. Do not type over the "Derived" block |
| `Divider` | PartDesign body, the printed part: Block, Rib + GripRibs, CordChannel + CordMouth + CordOtherSide, PadEnds, TopHook, CornerCut + HookCorners, StripGroove + StripGrooves |
| `Reference` | the bar with its strips, both cords and four linked copies of `Divider` (`DividerL2` to `DividerR2`), showing the set for 4 skis, and the skis as boxes of the tallest size; not printed. `bar_l` and `ski_w` only shape this |

Every sketch is fully constrained and bound to `Params`. Frame: X along the
bar, Y across it, Z up; the origin is on the flat top of the bar at its middle.

After inserting or deleting rows in `Params`, check that the model still
follows: FreeCAD 26.3 can drop the link of a formula until it is entered again.

## Printing

- `stl/Divider.stl` prints as exported: standing on one end of the pad, bar
  opening sideways. Keep this orientation: the layers then run along the stem,
  so a ski pushing on it does not pull them apart, as it would printed upright.
- Support is needed under the stem and hook on the lower side, from the bed. Use
  a brim. After a new export from FreeCAD, turn the part the same way.
- PETG or ASA, 5 walls, 40 % infill or more. PLA softens in a box in the sun.
