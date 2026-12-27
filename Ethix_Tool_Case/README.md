# Ethix Prop Tool — snap-in holder

Minimal one-piece holder for the TBS / Ethix prop tool (1.5 mm version: two
ratcheting 8 mm prop-nut sockets, 1.5 mm hex, flathead). No lid: a cross
plate with a snap saddle on each arm, so the tool clicks in and is held on all
four arms while the hub stands clear for pulling it out. The bit arms carry on
as deep closed-end channels, so the hex and flathead tips sit shielded from the
ends and sides while the tool still drops in from above. Every edge is rounded 0.5 mm. **Model: 46 × 84 × 14 mm.**

## Printed part

| Part | Qty | Notes |
|---|---|---|
| Holder | 1 | 2.4 mm cross plate under the clips, four 8 mm long C-clips, two closed-end bit channels on their own footprint, two countersunk M3 holes for wall or bench mounting, all edges rounded 0.5 mm (lip tops 0.4) |

No hardware unless you screw it down. Print flat as exported, 0.2 mm layers,
no supports. PETG preferred: the clips strain about 0.8 % at full snap, which
is fine for PETG and acceptable for PLA.

## Fit

| | mm |
|---|---|
| Socket saddle radius | 6.25 (arm Ø12 + 0.25) |
| Grip saddle radius | 5.25 (arm Ø10 + 0.25) |
| Lip openings | 11.0 on the sockets, 9.0 on the grips, so each lip reaches 0.5 inside the arm |
| Clip wall | 1.2 |
| Saddle floor above the plate | 1.2, so the mouth and foot fillets never meet |
| Socket-arm clips | ±12.5 to ±20.5 from the hub, socket face at ±23.5 |
| Bit-arm clips | ±11.5 to ±19.5, on the knurled grip |
| Bit channel | 6.2 wide inside (Ø3.2 shank + 1.5 each side), 1.4 walls, 9 wide outside with no plate around it, 2.5 above the bit; end arcs centred on the bit tips, 74 apart, inside end 3.1 past the tip |
| Screw holes | ±8.5 on the socket axis, M3 flat head flush, just inboard of the socket clips |

## What is measured and what is not

Measured: socket arm diameter 12 mm (`tool_d`), knurled grip diameter 10 mm
(`grip_d`), socket side 47 mm end to end (`sock_half` = 23.5), screwdriver
side 74 mm tip to tip (`grip_half` + `bit_len` = 37). Still from the photo:
where the knurled grip ends and the bare bit begins (`grip_half` = 20.5), and
the bit shank diameter (`bit_d` = 3.2). The grip clips sit at 11.5 to 19.5
from the hub, so the grip must be at least 19.5 long; if it is shorter, lower
`grip_half` and the clips follow. Type the numbers into the `Params`
spreadsheet and recompute; the openings, clip heights, screw positions and
channel length are all derived.

## Document layout

The model is `Ethix_Tool_Case.FCStd`, edited directly in FreeCAD; no script
builds it. `ethix_case.py` is kept as a fallback, see below.

| Object | What it is |
|---|---|
| `Params` | spreadsheet with every dimension; change a value in column B and recompute. The lower block is derived by formulas, including `strain_pct` (clip strain at full snap) and `height` |
| `Holder` | PartDesign body, the printed part: PlateSocketArm, PlateBitArm, PlateCorners, SocketClips, GripClips, SocketBore, GripBore, RoundSaddleMouths, RoundClipCorners, BitCover, BitChannel, BitCoverMirror, Screws, then the remaining `Round...` fillets |
| `Tool` | the prop tool from cylinders bound to `Params`, for checking the fit; not printed |

Every sketch is fully constrained and its dimensions are bound to `Params`
by expressions. Frame: hub centre at x = y = 0, socket arms along X, bit arms
along Y, z = 0 is the underside of the plate. The bit cover and its channel
are modelled on the +Y arm and mirrored to the other.

## Rounding

The kernel will not fillet the fused body in one go, so the rounding is a
chain of Fillet features, in this order: saddle mouths and clip corners
(right after the bores), then plate top edge, cover corners (convex, then
concave), wall tops, underside, countersinks and finally the concave feet
where walls meet the plate. All use `round_r` except `RoundWallTops`, which
the kernel only accepts at `round_r * 0.8` (0.4 mm). The only edges left
sharp are the two where each countersink meets its screw hole, where the
screw head seats.

A fillet keeps a list of edges, so it is the part of the tree that breaks
when a change moves edges around. If a `Round...` feature shows an error
after a recompute, the body stays at its last good shape: open that fillet,
re-select its edges (the name says which), or lower its radius. Known cases:

- the bit cover is 9 mm wide on a plate end with 10.5 mm of straight edge;
  anything that closes this gap (`grip_d` 9, `cover_wall` 2, `bit_d` 4,
  `cover_clear` 2, `plate_r` 3) breaks `RoundUnderside` or
  `RoundPlateTopEdge`;
- `round_r` 0.4 is refused by `RoundWallFeet`;
- large changes of several values at once can lose the edges of
  `RoundSaddleMouths`; change values one at a time.

## Fallback script

`ethix_case.py` is the old generator. Use it when a dimension change breaks
the `Round...` fillets and re-picking edges is not worth it: type the numbers
into `P` at the top of the script (same names as `Params`, except `clear` for
`arm_clear`; the values that are separate cells in `Params`, such as
`socket_d`, are plain numbers in the script) and run it as a macro in
FreeCAD. It re-picks the fillet edges on every run, overwrites `Holder.stl`
and `Holder.step`, and saves a static, non-editable model as
`Ethix_Tool_Case_script.FCStd`. It does not touch `Ethix_Tool_Case.FCStd`,
so `Params` there will no longer agree with the exports until you type the
same values in.

## Not checked automatically

The old build script did these on every run; they are now up to you:

- holder / tool interference must be 0: show `Tool` and look, or make a
  boolean Common of `Holder` with the tool parts;
- every fillet stage applied: no `Round...` feature in an error state;
- clip strain: read `strain_pct` in `Params` (PLA ok below about 1.5,
  PETG below about 3).

## Export

`Holder.stl` and `Holder.step` are the body as modelled, flat on the bed,
moved so its corner is at the origin. To re-export after a change: select
`Holder`, File > Export. The export is then centred on the hub instead;
the slicer does not care.
