# -*- coding: utf-8 -*-
"""Caddx Ratel Pro camera mount for the SpeedyBee Mario 5 frame.

The Mario 5 holds its FPV camera between two CNC aluminium heads.  Each head
has a keyed D-shaped through-hole, and the stock camera sits on a pair of
silicone bushings (SpeedyBee file MARIO5-TPU-CAM.stl) that plug into those
holes: 1.5 mm flange, a 1.5 mm key on one face and a 2.0 mm key on the other,
so flipping the bushing switches between 20 mm and 19 mm cameras.  The heads'
inner faces are therefore 26 mm apart and a 19 mm camera sits 3.5 mm off each
head.

This mount replaces the bushings with a rigid pair of side plates:

  * the same D key (outline lifted from SpeedyBee's STL, 2 mm deep) so the
    plate cannot rotate in the head;
  * a 3.5 mm plate that puts the Ratel Pro (19 x 19 x 27 mm, one M2 hole per
    side, vertically centred) at the stock 19 mm spacing;
  * two 1 mm rails that trap the camera's top and bottom edges at a fixed
    tilt, so the single M2 screw per side only clamps, it does not have to
    hold the angle.

Frame coordinates: X right, Y forward, Z up.  Origin at the key centroid
(the D hole in the heads), i.e. SpeedyBee's STL frame with Y negated.

Printed parts: MountR, MountL.  Reference only (grey): RatelPro, HeadR, HeadL.
Hardware: 2 x M2 x 8 screws (the frame kit's M2 x 7 also work).

Run inside FreeCAD (Macro -> Macros... -> Execute, or exec from the Python
console) so the view state is saved with the document.
"""

import math
import os

import FreeCAD as App
import Part
from FreeCAD import Vector, Rotation, Placement

DOC_NAME = "Mario5_RatelPro_Mount"
OUT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
STL_DIR = os.path.join(OUT_DIR, "stl")
STEP_DIR = os.path.join(OUT_DIR, "step")

P = dict(
    # --- frame interface (SpeedyBee Mario 5 CNC heads) -------------------
    head_gap=26.0,            # inner faces of the CNC heads
    boss_h=2.0,               # key depth into the head (stock bushing: 1.5 / 2.0)
    boss_clear=0.10,          # key outline shrink per side
    pivot="high",             # "high": stock hole at camera-axis height
                              # "low":  stock hole 3 mm lower
    # --- camera (Caddx Ratel Pro) ----------------------------------------
    cam_w=19.0,               # width between the side faces
    cam_h=19.0,               # body height
    cam_len=27.0,             # body length incl. lens ring (reference only)
    cam_hole_from_front=8.0,  # M2 hole behind the front face (reference only, measure!)
    lens_d=14.0,              # lens barrel (reference only)
    lens_len=5.0,
    screw_d=2.0,
    hole_clear=0.3,
    # --- mount ------------------------------------------------------------
    tilt=25.0,                # camera up-tilt, degrees
    slot_clear=0.3,           # rail-to-rail minus cam_h
    rail_h=1.0,               # rail height above the camera face
    rail_w=1.5,               # rail thickness
    plate_back=11.0,          # plate behind the pivot, along the camera
    plate_fwd=5.5,            # plate ahead of the pivot, along the camera
    plate_r=4.0,              # plate corner radius
    boss_chamfer=0.3,
    # --- reference head (schematic, only for the picture) -----------------
    head_t=3.5,

    export_stl=True,
    export_step=True,
)

# D key of the stock bushing, mm, relative to the key centroid, in (y, z) of
# SpeedyBee's MARIO5-TPU-CAM.stl (y points backward there).  Mirror symmetric
# about an axis 55 deg above the +y axis, so the key fits both heads.
KEY_STL = [
    (5.16, 1.99), (5.55, 1.36), (6.04, 0.36), (6.25, -0.25), (6.34, -0.93),
    (6.26, -1.61), (6.02, -2.25), (5.63, -2.81), (5.11, -3.26), (4.50, -3.57),
    (-1.14, -5.63), (-1.67, -5.76), (-2.08, -5.79), (-2.50, -5.77), (-2.90, -5.68),
    (-3.29, -5.53), (-3.87, -5.16), (-4.17, -4.88), (-4.42, -4.55), (-4.73, -3.94),
    (-4.84, -3.54), (-4.89, -3.13), (-4.88, 3.28), (-4.73, 3.95), (-4.50, 4.45),
    (-4.08, 4.99), (-3.65, 5.33), (-3.17, 5.59), (-2.78, 5.72), (-2.23, 5.80),
    (-1.73, 5.80), (-0.99, 5.74), (-0.26, 5.61), (0.46, 5.43), (1.16, 5.18),
    (1.84, 4.88), (2.49, 4.52), (3.40, 3.88), (3.96, 3.39), (4.47, 2.86),
]
# stock bushing holes, same frame: two at the front (one at axis height, one
# 3 mm lower) and the mirror of the upper one at the back
HOLES_STL = {"high": (-2.1, 0.0), "low": (-2.1, -3.0), "back": (0.72, -1.97)}
FLANGE_OFFSET = 1.1       # stock flange = key outline grown by 1.1 mm


def derive(p):
    d = dict(p)
    d["standoff"] = (p["head_gap"] - p["cam_w"]) / 2.0          # 3.5
    d["slot_h"] = p["cam_h"] + p["slot_clear"]
    d["plate_h"] = d["slot_h"] + 2 * p["rail_w"]
    d["hole_r"] = (p["screw_d"] + p["hole_clear"]) / 2.0
    y, z = HOLES_STL[p["pivot"]]
    d["pivot_y"], d["pivot_z"] = -y, z
    d["x_head"] = p["head_gap"] / 2.0
    return d


# --------------------------------------------------------------------------
# helpers: everything is built in a local frame where x = 0 is the head's
# inner face and +x points INTO the frame (towards the camera).  Y, Z are the
# frame's Y (forward) and Z (up).
# --------------------------------------------------------------------------

def key_wire(offset=0.0):
    pts = [Vector(0, -y, z) for (y, z) in KEY_STL]
    w = Part.makePolygon(pts + [pts[0]])
    if abs(offset) > 1e-9:
        w = w.makeOffset2D(offset, 0, False, False, False)
        if hasattr(w, "Wires"):
            w = w.Wires[0]
    return w


def prism_x(wire, x0, x1):
    f = Part.Face(wire)
    f.translate(Vector(x0, 0, 0))
    return f.extrude(Vector(x1 - x0, 0, 0))


def rounded_box_x(x0, x1, y0, y1, z0, z1, r):
    b = Part.makeBox(x1 - x0, y1 - y0, z1 - z0, Vector(x0, y0, z0))
    edges = [e for e in b.Edges
             if abs(abs(e.tangentAt(e.FirstParameter).x) - 1.0) < 1e-6]
    return b.makeFillet(r, edges)


def tilt_about_pivot(shape, d):
    s = shape.copy()
    s.rotate(Vector(0, d["pivot_y"], d["pivot_z"]), Vector(1, 0, 0), d["tilt"])
    return s


def build_mount_local(d):
    """One mount, head face at x = 0, camera side at +x."""
    st, rh, rw = d["standoff"], d["rail_h"], d["rail_w"]
    py, pz = d["pivot_y"], d["pivot_z"]
    yb, yf = py - d["plate_back"], py + d["plate_fwd"]
    zb, zt = pz - d["plate_h"] / 2.0, pz + d["plate_h"] / 2.0

    # plate following the camera (rotated by the tilt) ...
    plate = rounded_box_x(0, st, yb, yf, zb, zt, d["plate_r"])
    # ... plus the stock flange footprint so the key is always backed
    flange = prism_x(key_wire(FLANGE_OFFSET), 0, st)
    # rails: the same outline, minus the camera band, one layer higher
    rails = rounded_box_x(st, st + rh, yb, yf, zb, zt, d["plate_r"])
    band = Part.makeBox(rh + 2, yf - yb + 4, d["slot_h"],
                        Vector(st - 1, yb - 2, pz - d["slot_h"] / 2.0))
    rails = rails.cut(band)
    body = tilt_about_pivot(plate.fuse(rails), d).fuse(flange)

    # D key into the head, with a lead-in chamfer
    boss = prism_x(key_wire(-d["boss_clear"]), -d["boss_h"], 0)
    if d["boss_chamfer"] > 0:
        try:
            end = [e for e in boss.Edges
                   if abs(e.BoundBox.XMin + d["boss_h"]) < 1e-6
                   and abs(e.BoundBox.XMax + d["boss_h"]) < 1e-6]
            boss = boss.makeChamfer(d["boss_chamfer"], end)
        except Exception as exc:  # noqa: BLE001
            App.Console.PrintWarning("boss chamfer skipped: %s\n" % exc)
    body = body.fuse(boss)

    # M2 through hole at the pivot
    hole = Part.makeCylinder(d["hole_r"], d["boss_h"] + st + rh + 2,
                             Vector(-d["boss_h"] - 1, py, pz), Vector(1, 0, 0))
    body = body.cut(hole)
    return body.removeSplitter()


def build_camera_local(d):
    """Reference Ratel Pro, pivot at the M2 hole, untilted, centred on X."""
    w, h, L = d["cam_w"], d["cam_h"], d["cam_len"]
    py, pz = d["pivot_y"], d["pivot_z"]
    y_front = py + d["cam_hole_from_front"]
    body = Part.makeBox(w, L - d["lens_len"], h,
                        Vector(-w / 2.0, y_front - (L - d["lens_len"]), pz - h / 2.0))
    lens = Part.makeCylinder(d["lens_d"] / 2.0, d["lens_len"],
                             Vector(0, y_front, pz), Vector(0, 1, 0))
    cam = body.fuse(lens)
    # the camera's own M2 holes, so the pivot is visible
    for sx in (1, -1):
        cam = cam.cut(Part.makeCylinder(1.0, 4, Vector(sx * w / 2.0, py, pz), Vector(-sx, 0, 0)))
    return tilt_about_pivot(cam, d)


def build_head_local(d):
    """Schematic CNC head: a flat plate with the D hole, outboard of x = 0.
    Outline guessed from photos, only to show how the key seats."""
    t = d["head_t"]
    pts = [(-22, -10.5), (2, -10.5), (5, -21), (12, -21), (14.5, -5), (14.5, 6), (10, 12), (-22, 12)]
    w = Part.makePolygon([Vector(-t, y, z) for (y, z) in pts] + [Vector(-t, pts[0][0], pts[0][1])])
    plate = Part.Face(w).extrude(Vector(t, 0, 0))
    hole = prism_x(key_wire(0.0), -t - 1, 1)
    return plate.cut(hole)


def to_right(shape, d):
    s = shape.mirror(Vector(0, 0, 0), Vector(1, 0, 0))
    s.translate(Vector(d["x_head"], 0, 0))
    return s


def to_left(shape, d):
    s = shape.copy()
    s.translate(Vector(-d["x_head"], 0, 0))
    return s


# --------------------------------------------------------------------------

def add(doc, name, shape, color, transparency=0):
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    if App.GuiUp:
        obj.ViewObject.ShapeColor = color
        obj.ViewObject.Transparency = transparency
    return obj


def print_shape(shape, side):
    """Lay a mount on its rails (camera face down): no supports, the 19 mm
    slot floor prints as a bridge between the rails."""
    s = shape.copy()
    # right mount: camera face points -X;  left mount: +X.  Bring it to -Z.
    s.rotate(Vector(0, 0, 0), Vector(0, 1, 0), -90 if side == "R" else 90)
    bb = s.BoundBox
    s.translate(Vector(-bb.XMin, -bb.YMin, -bb.ZMin))
    return s


def main():
    d = derive(P)
    if DOC_NAME in App.listDocuments():
        App.closeDocument(DOC_NAME)
    doc = App.newDocument(DOC_NAME)

    mount = build_mount_local(d)
    cam = build_camera_local(d)
    head = build_head_local(d)

    blue = (0.20, 0.45, 0.85)
    grey = (0.55, 0.55, 0.55)
    dark = (0.25, 0.25, 0.28)

    parts = {
        "MountR": add(doc, "MountR", to_right(mount, d), blue),
        "MountL": add(doc, "MountL", to_left(mount, d), blue),
    }
    add(doc, "RatelPro", cam, dark)
    add(doc, "HeadR", to_right(head, d), grey, 60)
    add(doc, "HeadL", to_left(head, d), grey, 60)
    doc.recompute()

    for name, obj in parts.items():
        v = obj.Shape.Volume
        App.Console.PrintMessage("%s: %.0f mm3, bbox %s\n" % (name, v, obj.Shape.BoundBox))

    doc.saveAs(os.path.join(OUT_DIR, DOC_NAME + ".FCStd"))

    if d["export_stl"]:
        os.makedirs(STL_DIR, exist_ok=True)
        import MeshPart
        for side in ("R", "L"):
            m = MeshPart.meshFromShape(Shape=print_shape(parts["Mount" + side].Shape, side),
                                       LinearDeflection=0.02, AngularDeflection=0.2,
                                       Relative=False)
            m.write(os.path.join(STL_DIR, "Mount%s.stl" % side))
    if d["export_step"]:
        os.makedirs(STEP_DIR, exist_ok=True)
        for name, obj in parts.items():
            obj.Shape.exportStep(os.path.join(STEP_DIR, name + ".step"))

    if App.GuiUp:
        import FreeCADGui as Gui
        Gui.SendMsgToActiveView("ViewFit")
        Gui.activeDocument().activeView().viewIsometric()
    return doc


if __name__ == "__main__" or "__file__" in dir():
    main()
