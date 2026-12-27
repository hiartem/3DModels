# BetaFPV Air75 II — carry case

A copy of the FPV whoop case sold as *"For BETAFPV Case Air65 Ⅱ / Air75 Ⅱ /
Meteor75 Pro Ⅱ Protective Storage Case … VIFLY WhoopStor 3 HexaCharger"*
(AliExpress 1005013183744007), modelled from the listing's seven product photos.

Plan dimensions were scaled off the quatrefoil drone cradle, whose outer
profile is the drone's own 100 × 100 mm footprint — giving a case exterior of
about 190 × 132 mm. **Model: 186 × 132 × 68 mm closed.**

## Printed parts

| Part | Qty | Colour | Notes |
|---|---|---|---|
| Base | 1 | blue | quatrefoil drone bay with sunken duct wells, charger bay, hinge tabs, latch ears, cable flap |
| Lid | 1 | blue | parts compartment with door rails, clamp mounts, latch ears, hinge |
| CradleRing | 1 | orange | 4-lobe fence around the ducts, 4 locating tabs, pegged to the plateau |
| ChargerFrame | 1 | orange | bezel filling the charger bay, holding the BETAFPV HexaCharger in a 56.6 × 106.6 window on crush ribs, glued to the floor |
| PartsCover | 1 | orange | sliding door on dovetail rails, finger pull, engraved "Parts / Tools" |
| BatteryClamp | 1 | orange | 4 slots between round-nosed leaf springs, for 6.0–6.5 mm packs |
| Latch | 1 | orange | strap: eye on the lid pin, C-cradle snapping over the base pin, S-curved thumb lever below |
| CableDoor | 1 | orange | bead-and-groove panel in the front wall for the charger lead |

Hardware: 2 × M2 × 25 bolt + nut for the hinge, 2 × ~35 mm of 3 mm rod for the
latch pins. Nothing else.

## Interior

| | mm |
|---|---|
| Drone bay | 113 × 125; four Ø49 duct wells sunk 6 mm into the floor, 14 mm fence above |
| Cradle span | 108 mm over the ducts (ducts Ø47 on a 75 mm diagonal = 100 mm footprint) |
| Charger bay | 62 × 125 × 36 |
| Parts box (lid) | 42 × 109 × 14.3 behind the sliding door |
| Battery clamp (lid) | 4 slots, 5.6 mm nose-to-nose, roots open to 6.8 |

Sinking the ducts into the floor is what keeps the real case short: the drone's
top lands 2 mm below the base rim, so the lid's parts compartment clears it.
The wells are sunk into a 5 mm plateau rather than the shell floor, so **2.5 mm
of solid floor remains under them — the outside bottom is closed**.

## Battery clamp

Both walls of every slot are leaf springs with a rolled nose, so the pack rides
on the round noses and each blade works as a tip-loaded cantilever. Nominal
nose-to-nose is 5.6 mm, under the thinnest pack, so there is always preload:

| pack | each nose moves | grip | root strain |
|---|---|---|---|
| 6.0 mm | 0.20 mm | 2.8 N (0.28 kgf) | 0.24 % |
| 6.5 mm | 0.45 mm | 6.2 N (0.63 kgf) | 0.54 % |

Well inside PETG's elastic range at both ends of the range. The blade roots sit
6.8 mm apart, so a thick pack never bottoms on them — all the load is on the noses.

## Back hinge

Two M2 bolt pivots 90 mm apart instead of a piano hinge: each is a Ø8 tab on the
lid in double shear between two base tabs, with a hex pocket for the nut in the
outboard tab. No long rod to source, and the pivot axis sits clear of the back
wall so the lid swings to 130°.

The tabs are wide — 12 mm on the lid between two 6 mm base tabs, 0.3 mm gaps,
24.6 mm per station — because the lid's side play is the running clearance
divided by the tab width. An M2 × 25 bolt spans the stack exactly, ending flush
in the nut.

## Inserts

The cradle ring and the lid's clamp locate on Ø4 × 1.8 mm pegs dropped into
Ø4.3 × 2.0 mm blind holes — the clamp into the lid ceiling, the cradle ring
into the base. The charger frame has no pegs: it is glued flat to the bay
floor. 2.0 mm deep leaves 1.5 mm behind a 3.5 mm
shell, and 6.5 mm behind the bay plateau.

| insert | seats on | contact area | pegs |
|---|---|---|---|
| BatteryClamp | lid ceiling | 2588 mm² | 2 |
| ChargerFrame | bay floor | 2037 mm² | — glued |
| CradleRing | bay plateau | 1374 mm² | 4, one per waist tab |
| PartsCover | dovetail rails in the box end walls | — | — slides in |
| CableDoor | sill groove | 85 mm² | — bead and groove |

The charger frame fills the bay rather than sitting inside it: a frame smaller
than the bay just leaves the floor showing round it.

## Parts door

The cover is a sliding door rather than a drop-in plate. Three of its edges are
chamfered 1.4 mm into a dovetail; the two end walls of the parts box are
undercut to match and carry on 40 mm inboard as rail arms, so the door is held
along both ends through its whole travel and cannot drop out of the lid. The
inboard wall is cut down into a sill the door passes over.

| | |
|---|---|
| travel | 40.6 mm toward the middle of the lid — opens 39.5 of the 42 mm box |
| dovetail | 1.4 mm at 45°, 1.6 mm of wall left behind it |
| fit across the rails | door 112.0 mm in a 111.8 mm slot — 0.1 mm a side over nominal, set from a print that rattled at 0.3 mm clearance |
| fit at the closed end | 0.3 mm clearance |
| detent | R1.0 ridge on the sill, 0.6 mm proud, clicking into a groove at shut and at fully open |
| in between | the ridge drags 0.4 mm on the door's inside face, so it stays where it is left |
| open end | 21 mm short of the battery clamp |

Slide it in from the open end of the rail arms; pulling past the open detent
takes it back out. `cover_clr_y` sets the fit across the rails (door only — the
lid does not change with it), `cover_rail` and `cover_det_h` the rest.

## Latch

The strap pivots on the pin through the lid ears and its lower end is a C-cradle
that snaps over the pin through the base ears:

| | |
|---|---|
| cradle bore | Ø3.5 on a Ø3.0 pin — 0.25 mm running clearance |
| wrap | 214°, so the pin is captured (>180° is the threshold) |
| mouth | 2.6 mm, i.e. 0.4 mm narrower than the pin — it snaps on |
| wall around the cradle | 1.6 mm |
| top of cradle | 1.6 mm above the pin centre |

Strap tension pulls the hook upward, so the pin bears on the cradle's **lower**
interior arc — material high above the pin carries no load and was trimmed away.
What is kept above the centre is only the lip that gives the snap: drop it to
0.8 mm and the wrap falls to exactly 180°, at which point the cradle still holds
under tension but no longer clips on. `hook_top` sets this.

The mouth opens inboard and tilted 20° up off horizontal, so strap tension seats
the pin against closed material, while pushing the lever outward swings the
mouth off it.

## Opening it

Push the thumb lever on the lower edge of the latch strap outward — the strap
levers off the base pin without needing a fingernail. The strap then swings up
on its lid pin and the lid is free.

The lever is an ogee: a cubic Bezier with both end tangents vertical, so the
curvature reverses exactly once, offset by a thickness tapering 2.0 → 1.2 mm
root to tip. It hangs off the bottom face of the clip, runs the full 27.2 mm
width of the strap and falls 4.5 mm while swinging 2.25 mm outward. It stays
inside the strap's own envelope, so the latch sits 15.0 mm proud of the front
face.

## Charger frame

Holds a BETAFPV HexaCharger (or HexaCharger Pro, same shape). Measured: a
106 × 56 × 23 mm body on four Ø8.8 legs 2.4 mm tall, one in each corner with
its edge 3 mm in from both sides. The body rests on four 5 mm corner pads. The
legs hang in holes through the pads, 2.6 mm clear of the floor. That leaves a
5 mm air gap under the charger.

| | |
|---|---|
| window | 56.6 × 106.6 mm — 0.3 mm clear of the body a side |
| walls | 30 mm tall, 2 mm above the top of the body |
| crush ribs | 10 R0.8 half-rounds the full wall height, 3 on each long wall and 2 on each end, reaching 0.25 mm into the body, with a cone on top to lead it in |
| leg pads | 5 mm tall in each window corner, Ø9.2 hole per leg (0.2 mm a side) |
| vents | 6 mm channels up the window walls from the gap under the body to the top: 2 on each long wall (1 mm deep), 1 on each end (3 mm deep) |
| cable notch | 38 mm wide in the front wall, in line with the cable door, down to the pad tops |
| above | 13 mm between the top of the walls and the lid's battery clamp |

The six battery ports face up, so the lid can't press the charger down. The
ribs hold it by friction. The window and the leg holes stop it sliding. Press
it in until it sits on the pads. If it is loose, raise `cf_rib_bite`. If it is
too tight, lower it. `chg_*` sets the charger size, `cf_h` the wall height and
`cf_pad_h` the pad height. The frame has no pegs and is glued to the bay floor.

## Charger cable door

A separate panel captured in the wall by a bead-and-groove seat. Its edges carry
a convex half-round bead; the opening carries the matching concave groove, so
the bead sits in the groove and **the door cannot move in or out of the wall at
all**. It can only slide up the side grooves, which the closed lid blocks.

| | |
|---|---|
| panel | 38 × 29.7 mm — 2/3 of the 44.5 mm wall height, measured down from the rim |
| groove | R1.0 in the wall, run as a cylinder along each edge at mid-wall |
| bead | R0.8 on the door — 0.2 mm clearance front-to-back |
| fit across the width | door 1 mm wider than nominal: flat 38.6 mm in a 38 mm opening, bead tips 40.2 mm in a 40 mm groove span — 0.3 mm a side into the wall faces, fitted to the print |
| seating | ~85 mm², the sill bead resting in the bottom of its groove |

It slides in from the rim with no force at all — the beads run in the grooves as
a track rather than snapping across them. `door_h_frac` sets the height as a
fraction of the wall, so it tracks if the base depth changes. `door_clr_x` sets
the fit across the width (door only — the opening in the base does not change
with it).

## Files

- `BetaFPV_Air75_Case.FCStd` — the model, edited directly in FreeCAD; no
  script builds it.
- One `.step` (model position) and one `.stl` (print orientation) per part.
- `air75_case_v1_screwbox.py.bak`, `air75_case_v2_clamshell.py.bak`,
  `air75_case_v3_guess.py.bak` — earlier script versions, the last being the
  pre-photo interpretation. They are history only.

## Document layout

| Object | What it is |
|---|---|
| `Params` | spreadsheet with every dimension; change a value in column B and recompute. The last block, "Derived", is formulas — do not type over it |
| `Base` | BaseShell, BottomChamfer, BaseCavity, Divider, Plateau, Lip, LipChamfer, latch ears, DuctWells, hinge necks and lugs, BaseBoltHoles, NutPockets, BasePinHole, PegHoles, DoorOpening and its two grooves |
| `Lid` | LidShell, TopFillet, LidCavity, PartsBox, RailArms, DoorSlot, DoorSlotDovetail, DetentRidge, latch ears, LidPinHole, ClampPegHoles, hinge necks and lugs, LidBoltHoles, LipClearance |
| `CradleRing` | Ring, Tabs, RingPegs |
| `ChargerFrame` | Frame, LegPads, CrushRibs, RibLeadIn, Vents, CableNotch |
| `PartsCover` | DoorPlate, Dovetail, FingerPull, DetentGrooves, Engraving (pocket of the `EngravingText` ShapeString) |
| `BatteryClamp` | ClampPlate, Blade, Blades (MultiTransform: SlotWalls x Slots x BladeRows), ClampPegs |
| `Latch` | Strap, Eye, HookArm, Cradle, Mouth, Bore, TopTrim, EyeHole, Lever |
| `CableDoor` | Panel, SideBeads, SillBead |

All eight bodies are PartDesign bodies modelled in place, case closed: x along
the long side, y from the front (latch, y = 0) to the back (hinge), z up from
the underside of the base; the seam is at `seam`.

Every sketch is fully constrained and its dimensions are bound to `Params` by
expressions. Small fixed numbers (the 10 mm ring tab width, the rib and vent
positions in the charger frame, the finger pull) sit inside the expression of
the sketch dimension: open the sketch and double-click the dimension.

## Editing

- Resize or move something: change its value in `Params`. The notes in
  column C say what each one does; MEASURE marks a value to check on the real
  thing.
- Change a shape: open the sketch under the feature.
- Add an opening or a boss: select a face of the body, new sketch, Pocket or
  Pad. Add it after the last feature of the body.
- Engraved text: `engrave` and `engrave_h` in `Params`. The font is the
  `FontFile` property of `EngravingText`
  (`/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf`, the path inside the FreeCAD
  flatpak); if the text shows an error on another machine, point it at a font
  that exists there.
- Slot count of the battery clamp: `bc_n`. `bc_blade_n` must stay 2 or more.
- A dimension keeps the sign it has now: `pivot_y` must stay negative, and
  `cover_clr_y` / `door_clr_x` may be negative only because they are used in
  sums.
- BottomChamfer, LipChamfer, TopFillet and Dovetail are attached to edges.
  After a change that removes those edges (for example `corner_r` = 0) the
  feature turns red: edit it and pick the edges again.
- The thumb lever is two cubic curves in `LeverSketch`. Their handle lengths
  are `lever_a` times a fixed factor (1.065 / 0.814 outer, 0.96 / 1.16
  inner), fitted so the outline stays within 0.03 mm of the old tapered
  offset at the current sizes. After a large change to the lever, look at the
  sketch and adjust the factors by eye.

## Not checked automatically

The old script checked or printed a few things on every run. Now, after a
change, look at them yourself:

- `cf_pad_h` must be larger than `chg_leg_h`, or the charger's legs reach the
  floor.
- No feature may be in an error state (red in the tree). The script used to
  stop if the door's dovetail chamfer failed, and it silently skipped any
  other chamfer or fillet that failed.
- Each body must be one solid (Part > Check geometry).
- The summary the script printed (closed size, door travel, bore and mouth of
  the latch, hinge stack) is in the "Derived" block of `Params`.
- Fits between parts: show the bodies together and look, or make a boolean
  Common of two bodies. As modelled: Base / Lid 0, every insert against its
  shell 0, CableDoor in the Base 32.5 mm3 and PartsCover in the Lid 25.8 mm3
  (both intended, see `door_clr_x` and `cover_clr_y`).

## Exporting

STEP: select the body, File > Export, STEP; the parts stay in model position.

STL: select the body, File > Export, STL, then turn it in the slicer: Lid,
PartsCover and BatteryClamp upside down (180 deg about x), Latch and CableDoor
on their side (-90 deg about x, so the strap profile and the door's outer
face lie on the bed), Base, CradleRing and ChargerFrame as they are. The
exported files in this folder are already turned and moved to the origin.

## Verified in CAD

The parts door, at its original 0.3 mm side clearance, has zero interference
with the lid at both detent positions — it is now deliberately 0.1 mm a side
over the slot, fitted to the print —
is blocked from lifting out or pushing in at either, and clears the clamp and
the base when left open. Base and lid: zero interference closed, lid swings clear to 130° about the
hinge. No insert collides with its shell. All eight parts are single watertight
solids. The Base is one solid, which also confirms the cable flap is still
attached by its hinge. The bay floor was probed at seven points under the duct wells — solid
everywhere, no break-through.

## Printing

Everything prints flat with no supports; each STL is already oriented.
0.2 mm layers, 3 perimeters, 20 % infill.
**The Latch wants TPU** — on the real case it is a flexible strap that stretches
over the lower pin. In PETG it still works but needs the pin fit to be loose.
**BatteryClamp wants PETG**, and so does the Base — its cable flap hinge relies
on flexure.
Expect cosmetic droop under the hinge tabs.
The parts door prints inside face down; its rails in the lid are 45° and need
no support. If it runs tight, raise `cover_clr_y`; if the click is too weak, raise
`cover_det_h`.
If the lid is tight on the base lip, take 0.2 mm off it or raise `lip_clr`.

## Known gaps

The photos do not resolve wall thickness or the exact section heights, so the
3.5 mm walls and the 39.5 / 23.5 mm base/lid split are inferred — the front-view
measurement put the two halves at roughly 25 mm of front face each, which the
height here follows only loosely because it is driven by `drone_h` instead.
Three things the old script described were never in its output, and are not
in this model either: the R1 curl at the battery clamp's blade roots
(`bc_root_r`), a chamfer under the lid's hinge necks, and a blend at the outer
waists of the cradle ring — in each case the script's fillet or chamfer failed
and was skipped silently. The base lip (`Lip`) stands 0.35 mm inside the wall
and starts at the seam, so it is joined to the base only where it crosses the
top of the divider; that is how the script built it and it is kept as it was.
The two fin combs the real case carries in the lid are not modelled — dropped
as not useful, leaving that area of the lid free. Two variant-only accessories
in the listing (a folding stand arm and a phone cradle for the right bay) are
likewise not modelled. The battery clamp and the tethered
cable door are additions, not copies — the real case has no battery holder and
its door appears to be retained only by the closed lid.
