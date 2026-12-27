# Raspberry Pi Zero 2 W + Waveshare PoE Ethernet / USB HUB HAT case

Case for a Pi Zero 2 W (GPIO header soldered, pins up) sitting on a Waveshare
PoE Ethernet / USB HUB HAT (SKU 19635). The stack stands on its own brass feet
on the case floor, is dropped in from above and is held down by four posts on
the lid. The lid is fixed with four M2.5 x 8 screws that cut their thread in
the corner blocks.

The model is `pi_case.FCStd`, edited directly in FreeCAD; no script builds it.

## Document layout

| Object | What it is |
|---|---|
| `Params` | spreadsheet with every dimension; change a value in column B and recompute |
| `Case / CaseBase` | PartDesign body: Shell, Cavity, CornerBlocks, BoardStops, Ears, PilotHoles, FrontWindows, SdEndWindows, FarEndWindow, BackVents |
| `Case / CaseLid` | PartDesign body: Plate, Posts, ScrewHoles, HeaderSlot, HeatsinkWindow, LidVents |
| `BoardStack` | block model of the boards and sockets, for checking the openings; not printed |

Every sketch is fully constrained and its dimensions are bound to `Params`
by expressions. Margins around a socket (for example the 1.4 mm around the
header) are numbers inside the sketch dimension's expression: open the
sketch, double-click the dimension.

Frame: x along the 65 mm side, x = 0 at the SD card end of the Pi; y across,
y = 0 at the edge with the Pi's HDMI / USB sockets; z = 0 is the case floor.
The lid is modelled in place, underside at `wall_h`.

## Changing the lid

- Move or resize an opening: edit its values in `Params`, or the dimensions
  in the sketch under the feature.
- New opening: select the top face of the lid, new sketch, draw, Pocket.
- New feature underneath: sketch on the underside, Pad.
- Number of vent slots: `lid_vent_n` in `Params`.

## Not checked automatically

The old build script checked two things that are now up to you after a change:
the boards must not touch the case (show `BoardStack` and look, or use
Part > Check geometry / a boolean Common), and the windows of one wall must
keep at least `frame` (1.3 mm) of wall between them and under the wall top.

Values marked MEASURE in the `Params` notes are estimates from photos and
Waveshare's STEP model: check them with calipers before printing.

## Printing

`stl/pi_case_base.stl` prints as exported. `stl/pi_case_lid.stl` is exported
turned over, top face on the bed. To re-export after a change: select the
body, File > Export, STL; turn the lid over in the slicer.
