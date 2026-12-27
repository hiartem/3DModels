# ArduCanopy for the BetaFPV Air75 II Champion

Camera canopy on the four FC posts (25.5 mm whoop pattern) for the C03 camera
(10 mm barrel), with a split ring for the BetaFPV 5.8G U.FL dipole on the arc
behind the camera. Two models:

| File | What it is |
|---|---|
| `Air75_ArduCanopy_param.FCStd` | parametric redraw, camera tilt is a parameter; edited directly in FreeCAD, no script builds it |
| `Air75_ArduCanopy.FCStd` + `air75_arducanopy.py` | the original ArduCanopy_20 mesh (20 deg tilt) with narrowed screw holes and a small antenna tube |

Frame of both: X right, Y forward, Z up, origin at the centre of the hole
pattern, underside at z = 0.

## Parametric model (`Air75_ArduCanopy_param.FCStd`)

| Object | What it is |
|---|---|
| `Params` | spreadsheet with every dimension; change a value in column B and recompute. The "Derived" block is formulas, do not type over it |
| `Canopy` | PartDesign body, the printed part |
| `Reference` | C03 camera (`C03_Lens`, `C03_Holder`, `C03_PCB`) and the 50 mm `VTX_Antenna`; follow `Params`, not printed |

Features of `Canopy`, in order:

- `BaseRing`, `PostPads`: the diamond ring. `BaseRingSketch` is turned 45 deg,
  so the ring is two squares of side `post_pitch` +- `bar_w`.
- `Collar`, `FinLeft`, `FinRight`: joint at the front post; `Joints` repeats
  it at the other three posts (polar pattern).
- `Arc`: strut from the rear post to the frame top, sketched in the YZ plane.
- `AntennaRing`: circle on `AntennaPlane`, padded down to
  `RingUndersidePlane` (the 45 deg underside).
- `ArcBlock`, `FramePlate`, `FrameWalls`, `StrapTube`, `StrapWindows`,
  `LensFlange`, `LensTube`: the camera cage. All their sketches sit on
  `CameraPlane`: x right, y camera-up, origin on the lens axis at the middle
  of the PCB frame. The plane's normal points back along the lens axis, so a
  pad grows rearwards and a pocket cuts forwards.
- `ArmLeft` (sketch in a vertical plane from the left post to the frame side),
  `ArmRight` (mirror), `Stem` (YZ plane).
- `AntennaBore`, `AntennaSlit`, `CameraBore`, `LensBore`, `ScrewHoles`: cuts,
  last so that they also clear anything the arms, stem and arc put in a bore.

Every sketch is fully constrained and bound to `Params`. Small fixed margins
(for example the 0.3 mm between a collar and a fin) are numbers inside the
expression of the sketch dimension or of the feature length.

### Camera tilt

Set `tilt` in `Params` and recompute. `CameraPlane` turns about X through
(`cam_y`, `cam_z`); the cage, the arm and stem ends, the arc and the antenna
ring follow. The source canopy at 20 deg had `cam_y` 1.4, `cam_z` 11.4. Checked
from 0 to 20 deg.

### Limits

- The model is symmetric about the YZ plane: the camera cannot be moved
  sideways.
- `ant_tilt` must stay under 45, otherwise the ring underside is no longer a
  single 45 deg plane.
- `pad_r` must be at least `bar_w` / 1.41, or the ring corners stick out of
  the post pads.

### Not checked automatically

The old build script printed these after every run; now look at them yourself
after a change (show `Reference`; Part > Check geometry, a boolean Common, or
Measure):

- canopy is one valid solid;
- camera against canopy: the block model of the C03 overlaps the canopy by
  5.2 mm3 at the default values (its 11 mm PCB corner against the cage); the
  camera's lowest point, 4.6 mm, must stay above the base ring (`base_t`);
- antenna against canopy and against camera: 0 mm3; antenna to camera 4.8 mm;
  antenna lowest point z = 8.0, top z = 53.8;
- arc to camera PCB: 0.5 mm;
- driver access: nothing of the canopy inside a `head_r` column above each
  post;
- the exported mesh is one closed shell.

Values marked MEASURE in the `Params` notes (`pocket_d`, `ant_d`) are not
confirmed by a drawing: check them with calipers before printing.

### Export

Select `Canopy`, File > Export. `stl/Canopy_param_5deg.stl` and
`step/Canopy_param_5deg.step` are the body as modelled (no move, no turn);
the number in the name is `tilt`. The STL was meshed with 0.01 mm linear and
0.1 rad angular deflection (Mesh workbench > Create mesh from shape, Standard).

## Mesh model (`Air75_ArduCanopy.FCStd`)

Not parametric and not converted: the canopy there is the downloaded
ArduCanopy_20.STL kept as a mesh (it does not convert to a valid solid).
`air75_arducanopy.py` loads the STL (not in this repo; set `SRC`), moves the
hole-wall vertices from 2.0 to 1.6 mm, appends a slotted antenna tube as a
second shell and writes `Air75_ArduCanopy.FCStd` and `stl/Canopy.stl`. To
change it, edit the `P` table in the script and run it in FreeCAD.
