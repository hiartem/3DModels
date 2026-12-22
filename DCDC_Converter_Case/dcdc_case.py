# -*- coding: utf-8 -*-
"""Snap-lid case for a 51 x 26.12 x 14 mm DC-DC buck module (CC/CV, two trimpots).

Base - tray; the PCB drops onto four posts with locating pins in its mounting
       holes.  Two pairs of slots through the long walls, level with the
       floor, take zip ties: each tie goes in through one wall, across the
       floor under the PCB and out through the other wall.  Both end walls have a notch, open to the top, in front of the
       screw terminals, so the board goes in with the wires already fitted.
Lid  - plate with a lip that sits in a rebate of the base wall; four snap
       beads on the long sides.  Window over the two trimpot screws, vent
       slots over the regulator / inductor.  Pry it off with a screwdriver in
       the slot on the front long wall.

Board coordinates: origin at the PCB corner next to the 220 uF capacitor,
X along the 51 mm side (input terminal at X = 0), Y along the 26.12 mm side,
Z up, Z = 0 is the underside of the case.

Values marked MEASURE were estimated from a photo.  Check with calipers,
edit P, re-run.

Run inside FreeCAD (Macro -> Execute, or exec from the Python console).
"""

import os

import FreeCAD as App
import Part
from FreeCAD import Vector

DOC_NAME = "DCDC_Converter_Case"
OUT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()

P = dict(
    # --- board ---------------------------------------------------------------
    pcb_l=51.0,
    pcb_w=26.12,
    pcb_t=1.6,
    total_h=14.0,         # underside of the PCB to the top of the tallest part
    hole_dx=47.34,        # mounting holes, centre to centre
    hole_dy=22.18,
    hole_d=3.0,           # MEASURE: mounting hole diameter
    # --- case ----------------------------------------------------------------
    pcb_clear=0.3,        # per side, PCB edge to wall
    wall=2.4,
    floor_t=1.6,
    lid_t=1.6,
    under=3.0,            # room under the PCB for the solder joints
    headroom=0.8,         # tallest part to the lid
    corner_r=2.0,
    post_d=5.0,
    pin_fit=0.3,          # pin = hole_d - pin_fit
    pin_h=1.4,            # below pcb_t: the input terminal sits over / next to one hole
    # --- lid fit ---------------------------------------------------------------
    rebate=1.2,           # rebate width; the wall above it is wall - rebate thick
    rebate_d=3.0,
    lip_clear=0.15,       # per side, lip to rebate
    bead_r=0.45,
    bead_len=10.0,
    bead_x=14.0,          # beads at pcb_l / 2 +- bead_x
    bead_drop=1.5,        # bead centre below the top of the wall
    pry_w=8.0,
    pry_h=1.0,
    # --- zip ties: slots through both long walls, the tie runs under the PCB ----
    tie_x=(10.5, 39.0),   # MEASURE: slot centres, between the through-hole solder joints
    tie_w=8.0,            # slot length along X (tie width + play)
    tie_t=2.0,            # slot height above the floor (tie thickness + play)
    # --- openings ------------------------------------------------------------
    in_notch=(13.5, None),    # MEASURE: Y range of the input terminal (X = 0 end); None = to the wall
    out_notch=(4.5, 18.5),    # MEASURE: Y range of the output terminal (X = pcb_l end)
    pot_win=(19.0, 13.5),     # MEASURE: centre of the window over the two trimpot screws
    pot_win_l=15.0,
    pot_win_w=7.0,
    vent_x0=28.5,             # first vent slot
    vent_pitch=3.5,
    vent_n=5,
    vent_w=1.6,
    vent_y=(4.0, 22.0),
)


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, Vector(x0, y0, z0))


def cyl_z(d, x, y, z0, z1):
    return Part.makeCylinder(d / 2.0, z1 - z0, Vector(x, y, z0))


def bar_x(r, x0, x1, y, z):
    return Part.makeCylinder(r, x1 - x0, Vector(x0, y, z), Vector(1, 0, 0))


def rounded_box(x0, x1, y0, y1, z0, z1, r):
    b = box(x0, x1, y0, y1, z0, z1)
    return b.makeFillet(r, [e for e in b.Edges if abs(e.tangentAt(e.FirstParameter).z) > 0.99])


def layout(p):
    c, w = p["pcb_clear"], p["wall"]
    g = dict(
        x0=-c, x1=p["pcb_l"] + c, y0=-c, y1=p["pcb_w"] + c,      # cavity
        zp0=p["floor_t"] + p["under"],                            # PCB underside
    )
    g["X0"], g["X1"], g["Y0"], g["Y1"] = g["x0"] - w, g["x1"] + w, g["y0"] - w, g["y1"] + w
    g["zp1"] = g["zp0"] + p["pcb_t"]
    g["ztop"] = g["zp0"] + p["total_h"] + p["headroom"]           # top of the wall
    hx = (p["pcb_l"] - p["hole_dx"]) / 2.0
    hy = (p["pcb_w"] - p["hole_dy"]) / 2.0
    g["holes"] = [(hx, hy), (hx + p["hole_dx"], hy), (hx, hy + p["hole_dy"]), (hx + p["hole_dx"], hy + p["hole_dy"])]
    a, b = p["in_notch"]
    g["in_notch"] = (g["y0"] if a is None else a, g["y1"] if b is None else b)
    a, b = p["out_notch"]
    g["out_notch"] = (g["y0"] if a is None else a, g["y1"] if b is None else b)
    g["bead_z"] = g["ztop"] - p["bead_drop"]
    g["bead_xs"] = [p["pcb_l"] / 2.0 - p["bead_x"], p["pcb_l"] / 2.0 + p["bead_x"]]
    return g


def build_base(p, g):
    rb = p["rebate"]
    zt = g["ztop"]
    body = rounded_box(g["X0"], g["X1"], g["Y0"], g["Y1"], 0, zt, p["corner_r"])
    body = body.cut(box(g["x0"], g["x1"], g["y0"], g["y1"], p["floor_t"], zt + 1))
    body = body.cut(box(g["x0"] - rb, g["x1"] + rb, g["y0"] - rb, g["y1"] + rb, zt - p["rebate_d"], zt + 1))

    pin_d = p["hole_d"] - p["pin_fit"]
    for x, y in g["holes"]:
        body = body.fuse(cyl_z(p["post_d"], x, y, p["floor_t"] - 0.1, g["zp0"]))
        pin = cyl_z(pin_d, x, y, g["zp0"] - 0.1, g["zp0"] + p["pin_h"])
        pin = pin.makeChamfer(0.3, [e for e in pin.Edges if abs(e.BoundBox.ZMin - (g["zp0"] + p["pin_h"])) < 1e-6])
        body = body.fuse(pin)

    # wire notches in the end walls, open to the top
    zn = g["zp1"] - 0.3
    a, b = g["in_notch"]
    body = body.cut(box(g["X0"] - 1, g["x0"] + 0.01, a, b, zn, zt + 1))
    a, b = g["out_notch"]
    body = body.cut(box(g["x1"] - 0.01, g["X1"] + 1, a, b, zn, zt + 1))

    # snap grooves in the rebate, long sides
    for y in (g["y0"] - rb, g["y1"] + rb):
        for xc in g["bead_xs"]:
            h = p["bead_len"] / 2.0 + 0.5
            body = body.cut(bar_x(p["bead_r"], xc - h, xc + h, y, g["bead_z"]))

    # zip-tie slots through both long walls, level with the floor
    for xc in p["tie_x"]:
        h = p["tie_w"] / 2.0
        body = body.cut(box(xc - h, xc + h, g["Y0"] - 1, g["Y1"] + 1, p["floor_t"], p["floor_t"] + p["tie_t"]))

    # pry slot, front long wall
    xc = p["pcb_l"] / 2.0
    body = body.cut(box(xc - p["pry_w"] / 2.0, xc + p["pry_w"] / 2.0,
                        g["Y0"] - 1, g["y0"] - rb + 0.01, zt - p["pry_h"], zt + 1))
    return body.removeSplitter()


def build_lid(p, g):
    rb, lc = p["rebate"], p["lip_clear"]
    zt = g["ztop"]
    z1 = zt + p["lid_t"]
    zl = zt - p["rebate_d"] + 0.2                       # underside of the lip

    plate = rounded_box(g["X0"], g["X1"], g["Y0"], g["Y1"], zt, z1, p["corner_r"])
    plate = plate.makeChamfer(0.5, [e for e in plate.Edges
                                    if abs(e.BoundBox.ZMin - z1) < 1e-6 and abs(e.BoundBox.ZMax - z1) < 1e-6])
    lip = box(g["x0"] - rb + lc, g["x1"] + rb - lc, g["y0"] - rb + lc, g["y1"] + rb - lc, zl, zt + 0.1)
    lip = lip.cut(box(g["x0"], g["x1"], g["y0"], g["y1"], zl - 1, zt + 1))
    lid = plate.fuse(lip)

    # tongues that close the top of the wire notches
    a, b = g["in_notch"]
    lid = lid.fuse(box(g["X0"], g["x0"] - rb + lc + 0.1, a + 0.2, b - 0.2, zl, zt + 0.1))
    a, b = g["out_notch"]
    lid = lid.fuse(box(g["x1"] + rb - lc - 0.1, g["X1"], a + 0.2, b - 0.2, zl, zt + 0.1))

    # snap beads
    for y, s in ((g["y0"] - rb + lc, 1), (g["y1"] + rb - lc, -1)):
        for xc in g["bead_xs"]:
            h = p["bead_len"] / 2.0
            lid = lid.fuse(bar_x(p["bead_r"], xc - h, xc + h, y + s * 0.05, g["bead_z"]))

    # trimpot window (obround along X)
    cx, cy = p["pot_win"]
    r = p["pot_win_w"] / 2.0
    h = p["pot_win_l"] / 2.0 - r
    win = box(cx - h, cx + h, cy - r, cy + r, zt - 1, z1 + 1)
    for sx in (-1, 1):
        win = win.fuse(cyl_z(2 * r, cx + sx * h, cy, zt - 1, z1 + 1))
    lid = lid.cut(win)

    # vent slots
    a, b = p["vent_y"]
    r = p["vent_w"] / 2.0
    for i in range(p["vent_n"]):
        x = p["vent_x0"] + i * p["vent_pitch"]
        slot = box(x - r, x + r, a + r, b - r, zt - 1, z1 + 1)
        for y in (a + r, b - r):
            slot = slot.fuse(cyl_z(2 * r, x, y, zt - 1, z1 + 1))
        lid = lid.cut(slot)
    return lid.removeSplitter()


def build_board(p, g):
    """Reference only: PCB with holes and rough blocks for the big parts (MEASURE)."""
    z = g["zp1"]
    pcb = box(0, p["pcb_l"], 0, p["pcb_w"], g["zp0"], z)
    for x, y in g["holes"]:
        pcb = pcb.cut(cyl_z(p["hole_d"], x, y, g["zp0"] - 1, z + 1))
    top = g["zp0"] + p["total_h"]
    parts = [
        box(0.3, 8.0, 15.5, 25.7, z, z + 10.0),                 # input terminal
        box(43.0, 50.7, 6.0, 16.2, z, z + 10.0),                # output terminal
        cyl_z(8.0, 7.0, 6.5, z, top),                           # 220 uF
        cyl_z(8.0, 43.5, 21.0, z, top),                         # 100 uF
        box(13.4, 18.2, 3.0, 14.6, z, z + 10.0),                # trimpots
        box(19.7, 24.5, 3.0, 14.6, z, z + 10.0),
        cyl_z(2.3, 15.2, 13.3, z + 10.0, z + 11.0),             # trimpot screws
        cyl_z(2.3, 22.9, 13.3, z + 10.0, z + 11.0),
        cyl_z(12.0, 24.5, 20.0, z, z + 6.5),                    # inductor
        box(27.0, 37.5, 4.5, 14.5, z, z + 4.5),                 # regulator
    ]
    return pcb, Part.makeCompound(parts)


def add(doc, name, shape, color, transparency=0):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    if App.GuiUp:
        o.ViewObject.ShapeColor = color
        o.ViewObject.Transparency = transparency
    return o


def main():
    p = P
    g = layout(p)
    if DOC_NAME in App.listDocuments():
        App.closeDocument(DOC_NAME)
    doc = App.newDocument(DOC_NAME)
    blue, red, dark = (0.20, 0.45, 0.85), (0.75, 0.15, 0.15), (0.25, 0.25, 0.28)

    base = build_base(p, g)
    lid = build_lid(p, g)
    pcb, comps = build_board(p, g)

    parts = {"Base": add(doc, "Base", base, blue), "Lid": add(doc, "Lid", lid, blue, 60)}
    add(doc, "PCB", pcb, red)
    add(doc, "Components", comps, dark)
    doc.recompute()

    for name, o in parts.items():
        s = o.Shape
        print("%s: valid=%s solids=%d vol=%.0f mm3 bbox=%s" % (name, s.isValid(), len(s.Solids), s.Volume, s.BoundBox))
    print("interference mm3: base/lid=%.3f base/pcb=%.3f lid/pcb=%.3f base/comps=%.3f lid/comps=%.3f" % (
        base.common(lid).Volume, base.common(pcb).Volume, lid.common(pcb).Volume,
        base.common(comps).Volume, lid.common(comps).Volume))

    doc.saveAs(os.path.join(OUT_DIR, DOC_NAME + ".FCStd"))

    import MeshPart
    os.makedirs(os.path.join(OUT_DIR, "stl"), exist_ok=True)
    os.makedirs(os.path.join(OUT_DIR, "step"), exist_ok=True)
    # print orientation: base as modelled; lid upside down (outer face on the bed)
    pr = {"Base": base.copy(), "Lid": lid.copy()}
    pr["Lid"].rotate(Vector(0, 0, 0), Vector(1, 0, 0), 180)
    for name, s in pr.items():
        bb = s.BoundBox
        s.translate(Vector(-bb.XMin, -bb.YMin, -bb.ZMin))
        MeshPart.meshFromShape(Shape=s, LinearDeflection=0.02, AngularDeflection=0.2,
                               Relative=False).write(os.path.join(OUT_DIR, "stl", name + ".stl"))
        parts[name].Shape.exportStep(os.path.join(OUT_DIR, "step", name + ".step"))

    if App.GuiUp:
        import FreeCADGui as Gui
        Gui.activeDocument().activeView().viewIsometric()
        Gui.SendMsgToActiveView("ViewFit")
    return doc


if __name__ == "__main__" or "__file__" in dir():
    main()
