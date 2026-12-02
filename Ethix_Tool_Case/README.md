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
`grip_half` and the clips follow. Type the numbers into `P` in
`ethix_case.py` and rerun; the openings, clip heights, screw positions and
channel length are all derived.

## Rounding

The kernel will not fillet the fused body in one go, so the script rounds in
stages after fusion: plate outline, saddle mouths, vertical corners, wall
tops, underside, countersinks and finally the concave feet where walls meet
the plate. Each stage is re-picked from the current shape, split into convex
and concave edges if it fails, and retried at 0.4 and 0.3 mm before being
reported as skipped. The only edges left sharp are the two where each
countersink meets its screw hole, where the screw head seats.

Rebuild headless with `freecadcmd ethix_case.py` from this folder, or run it
as a macro inside FreeCAD.
