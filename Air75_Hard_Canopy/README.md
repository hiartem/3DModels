# Rigid canopy for the BetaFPV Air75 II Champion

Rounded helmet shell in the style of the classic whoop canopy, fixed 5 degree
camera tilt: bulbous nose with the lens opening, triangular side windows, roof
vents and a tail that tapers down to the rear post. The C03 camera (10 mm
barrel) pushes into a ring inside the nose. Three ears screw to the left,
right and rear flight-controller posts (25.5 mm whoop pattern, posts 18.03 mm
from the centre) with the stock M1.4 self-tapping screws. The VTX whip leaves
through a hole in the rear slope, leaning back.

The model is `Air75_Hard_Canopy.FCStd`, edited directly in FreeCAD; no script
builds it. `air75_canopy_v1_skeleton.py.bak` and
`air75_canopy_v2_faceted.py.bak` are earlier, script-built designs.

## Document layout

| Object | What it is |
|---|---|
| `Params` | spreadsheet with every dimension; change a value in column B and recompute |
| `Canopy` | PartDesign body, the printed part: Pod, Webs, TailRiser, Necks, Feet, AntennaBoss, Cavity, Windows, Vents, LensRing, NoseTrim, LensBore, AntennaBore, ScrewHoles |
| `CavityCore` | PartDesign body, hidden, not printed: the hollow inside. `Canopy / Cavity` is a Boolean cut with this body |
| `Drone` | camera (`C03`), flight controller, posts and VTX antenna as blocks, for checking the fit; not printed |

Frame: X right, Y forward, Z up. Origin at the centre of the post pattern;
z = 0 is the plane the ears sit on. The shell's lower edge floats `skirt_z`
above that so it clears the FC components.

Every sketch is fully constrained and its dimensions are bound to `Params` by
expressions. A few margins (window base 1 mm below the skirt, bore lengths)
are numbers inside the expression of a dimension or of a Pad / Pocket length.

### The shell

`Pod` is a loft through seven cross-section sketches `Section1` (nose tip) to
`Section7` (tail tip). Each sits in a plane y = `secN_y` and is an arch over a
flat bottom at `skirt_z`: one B-spline with seven control points, `secN_hw`
half wide and reaching up to `secN_top`. The four control points between the
corners and the apex are its handles; their length is `bulge` times the half
width / height, and `bulge` is computed from `roundness` (2 = ellipse, more =
boxier).

`CavityCore / Core` is the same loft made smaller by `wall` (end sections
moved in by `end_shrink * wall`), and `SolidTail` cuts the core off behind
`plug_y`, which leaves the last `tail_plug` mm of the tail solid.

To reshape the shell change `secN_*`, `roundness` or `wall` in `Params`: both
lofts follow. If you drag control points in a section sketch by hand instead
(delete the handle dimensions first), do the same in the matching
`CoreSection`, or the wall thickness changes there.

### The rest

- `Webs`, `Necks`, `Feet`, `TailRiser`: the three ears. Side ears: round foot,
  flat neck and a web that sweeps up into the wall on a concave curve
  (`WebsSketch`, a side view of both webs). Rear: foot, neck and a riser into
  the solid tail tip.
- `AntennaBoss` / `AntennaBore`: sketches tilted by `ant_lean` about X, placed
  from `ant_y`, `ant_z` (Attachment offset of the sketch, bound to `Params`).
- `LensRing` / `LensBore`: sketches tilted by `tilt`, placed from `lens_y`,
  `lens_z`. `NoseTrim` cuts off whatever part of the ring would poke out
  through the flat nose face (nothing with the present values).
- `Windows`: two triangles in a side view, cut through both flanks.
- `Vents`: four rectangles in a top view, cut down to `vent_floor_z`.

## Not checked automatically

The old build script printed these after every build; they are now up to you
after a change:

- the canopy is one valid solid (Part > Check geometry), and its volume / mass
  (now 1.29 cm3, about 1.6 g in PETG or PLA);
- the canopy does not overlap the camera in place, nor the camera slid 5.5 mm
  back along its axis (the insertion path): show `Drone`, or make a boolean
  Common of `Canopy` and the `C03` blocks;
- the camera lies inside the cavity (`CavityCore / Core`) apart from the
  barrel in the lens bore;
- the lowest point of the camera (z = 3.98 mm now) against what is on the FC.

Also not checked: the lens ring is only trimmed at the nose face, so with a
very different `lens_z` or `tilt` look that it does not come out through the
dome; `web_bite` must stay below `wall`, or the ear webs show inside.

Values marked MEASURE in the `Params` notes are not published by BetaFPV:
check them with calipers before printing.

## Printing and export

Prints ears down, as modelled; the domed roof needs support inside (or a slow
bridge).

`stl/Canopy.stl` and `step/Canopy.step` are exports of the `Canopy` body. To
re-export after a change: select `Canopy`, File > Export. The STL here was
meshed with a 0.01 mm surface deviation (Mesh workbench > Create mesh from
shape, Standard), finer than the default of File > Export.
