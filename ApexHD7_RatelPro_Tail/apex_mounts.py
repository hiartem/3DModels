# -*- coding: utf-8 -*-
"""ImpulseRC Apex HD 7": Caddx Ratel Pro camera holder + antenna tail.

CamHolder  - a sleeve around the 19 x 19 mm Ratel Pro that fills the gap to
             the Apex HD carbon camera side plates (made for a 20 mm DJI
             camera plus 2 x 1 mm shims = 22 mm).  The camera's two M2 side
             screws go through the carbon plates and the sleeve walls.
AntennaTail- slides over the two rearmost 20 mm standoffs.  Carries an SMA
             bulkhead (5.8 GHz VTX pigtail, Rush Max Solo: MMCX -> SMA) at 45
             deg up/back and a horizontal 2.4 GHz ELRS T-dipole below it.

Frame coordinates: X right, Y forward, Z up.
Tail origin: midpoint between the rear standoffs, on the lower plate.

Values marked MEASURE are estimates - nobody publishes them.  Check with
calipers, edit P, re-run.

Run inside FreeCAD (Macro -> Execute, or exec from the Python console).
"""

import math
import os

import FreeCAD as App
import Part
from FreeCAD import Vector

DOC_NAME = "ApexHD7_RatelPro_Tail"
OUT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()

P = dict(
    # --- camera holder ----------------------------------------------------
    cage_w=22.0,          # MEASURE: between the inner faces of the carbon camera plates
    cam_w=19.0,           # Ratel Pro body
    cam_h=19.0,
    cam_clear=0.15,       # per side, sleeve to camera
    cam_hole_back=8.0,    # MEASURE: M2 side hole behind the body's front face
    sleeve_fwd=5.0,       # sleeve ahead of the M2 hole (<= cam_hole_back)
    sleeve_back=7.0,      # sleeve behind the M2 hole
    sleeve_tb=1.5,        # top / bottom wall
    cam_screw_hole=2.3,
    cam_len=22.0,         # reference camera only
    lens_d=14.0,
    lens_len=5.0,
    # --- tail: frame interface ---------------------------------------------
    so_cc=50.0,           # MEASURE: rear standoffs, centre to centre
    so_d=5.8,             # MEASURE: standoff across corners (hex) or diameter (round)
    so_h=20.0,            # rear standoff length
    so_fit=0.1,           # bore = so_d + so_fit
    collar_wall=2.4,
    h_clear=0.4,          # tail is this much shorter than the standoffs
    wall_t=3.0,           # cross wall behind the standoffs
    # --- tail: 5.8 GHz SMA ---------------------------------------------------
    boom_w=16.0,
    sma_hole=6.6,         # 1/4-36 UNS thread
    sma_plate_t=3.0,
    floor_t=2.5,
    window_w=9.5,         # cable window in the cross wall
    # --- tail: 2.4 GHz T antenna --------------------------------------------
    t_tube_d=3.0,         # MEASURE: T antenna element tube
    t_fit=0.2,
    t_bar_len=30.0,       # holder length along the element
    t_gap=7.0,            # centre gap for the T junction
    t_cable_w=4.0,        # tunnel for the feed cable
)


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, Vector(x0, y0, z0))


def prism_x(pts_yz, x0, x1):
    v = [Vector(x0, y, z) for y, z in pts_yz]
    return Part.Face(Part.makePolygon(v + [v[0]])).extrude(Vector(x1 - x0, 0, 0))


def build_tail(p):
    H = p["so_h"] - p["h_clear"]
    hx = p["so_cc"] / 2.0
    bore_r = (p["so_d"] + p["so_fit"]) / 2.0
    R = bore_r + p["collar_wall"]
    y0 = -R                                   # rear face of the cross wall
    bw = p["boom_w"] / 2.0
    t, ft = p["sma_plate_t"], p["floor_t"]

    body = box(-hx, hx, y0, y0 + p["wall_t"], 0, H)
    for sx in (-1, 1):
        body = body.fuse(Part.makeCylinder(R, H, Vector(sx * hx, 0, 0)))

    # boom: triangle frame, 45 deg SMA plate on top, floor below
    outer = prism_x([(y0, H), (y0 - H, 0), (y0, 0)], -bw, bw)
    k = t * math.sqrt(2)
    cav = prism_x([(y0 + 1, ft), (y0 + 1, H - k + 1), (y0 + ft - H + k, ft)], -bw - 1, bw + 1)
    body = body.fuse(outer.cut(cav))

    # T antenna bar across the rear tip
    td = p["t_tube_d"] + p["t_fit"]
    bar_h = td + 3.4
    yb = y0 - H + 1.0
    bl = p["t_bar_len"] / 2.0
    bar = box(-bl, bl, yb - 3.5, yb + 3.5, 0, bar_h)
    bar = bar.makeFillet(1.0, [e for e in bar.Edges if abs(e.tangentAt(e.FirstParameter).z) > 0.99])
    body = body.fuse(bar)
    zc = bar_h / 2.0
    yc = yb - 0.3
    body = body.cut(Part.makeCylinder(td / 2.0, 2 * bl + 2, Vector(-bl - 1, yc, zc), Vector(1, 0, 0)))
    body = body.cut(box(-bl - 1, bl + 1, yb - 4, yc, zc - td * 0.4, zc + td * 0.4))   # snap slit, rear
    g = p["t_gap"] / 2.0
    body = body.cut(box(-g, g, yb - 4, yb + 3.6, ft, bar_h + 1))                     # T junction
    c = p["t_cable_w"] / 2.0
    body = body.cut(box(-c, c, yb - 4, y0 + ft - H + k + 1, ft, ft + 3.0))            # feed cable tunnel

    # SMA hole, normal to the 45 deg plate
    ys = y0 - H * 0.42
    zs = H + (ys - y0)
    n = Vector(0, 1, -1).normalize()
    body = body.cut(Part.makeCylinder(p["sma_hole"] / 2.0, t + 4,
                                      Vector(0, ys, zs) - n * 2, n))
    # cable window through the cross wall
    w = p["window_w"] / 2.0
    body = body.cut(box(-w, w, y0 - 0.1, y0 + p["wall_t"] + 0.1, ft, H - k - 1.5))
    # standoff bores
    for sx in (-1, 1):
        body = body.cut(Part.makeCylinder(bore_r, H + 2, Vector(sx * hx, 0, -1)))
    info = dict(H=H, sma=(ys, zs), t_axis=(yc, zc))
    return body.removeSplitter(), info


def build_cam_holder(p):
    """Sleeve, camera axis along Y, M2 hole at the origin."""
    iw = p["cam_w"] + 2 * p["cam_clear"]
    ih = p["cam_h"] + 2 * p["cam_clear"]
    ow = p["cage_w"]
    oh = ih + 2 * p["sleeve_tb"]
    y0, y1 = -p["sleeve_back"], p["sleeve_fwd"]
    o = box(-ow / 2, ow / 2, y0, y1, -oh / 2, oh / 2)
    o = o.makeFillet(min(1.0, (ow - iw) / 2 - 0.2),
                     [e for e in o.Edges if abs(e.tangentAt(e.FirstParameter).y) > 0.99])
    s = o.cut(box(-iw / 2, iw / 2, y0 - 1, y1 + 1, -ih / 2, ih / 2))
    s = s.cut(Part.makeCylinder(p["cam_screw_hole"] / 2.0, ow + 2, Vector(-ow / 2 - 1, 0, 0), Vector(1, 0, 0)))
    return s.removeSplitter()


def build_camera(p):
    w, h = p["cam_w"], p["cam_h"]
    yf = p["cam_hole_back"]
    cam = box(-w / 2, w / 2, yf - p["cam_len"], yf, -h / 2, h / 2)
    return cam.fuse(Part.makeCylinder(p["lens_d"] / 2.0, p["lens_len"], Vector(0, yf, 0), Vector(0, 1, 0)))


def add(doc, name, shape, color, transparency=0):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    if App.GuiUp:
        o.ViewObject.ShapeColor = color
        o.ViewObject.Transparency = transparency
    return o


def main():
    p = P
    if DOC_NAME in App.listDocuments():
        App.closeDocument(DOC_NAME)
    doc = App.newDocument(DOC_NAME)
    blue, grey, dark = (0.20, 0.45, 0.85), (0.55, 0.55, 0.55), (0.25, 0.25, 0.28)

    tail, info = build_tail(p)
    holder = build_cam_holder(p)
    cam_at = Vector(0, 150, 10)               # schematic position at the nose

    parts = {"AntennaTail": add(doc, "AntennaTail", tail, blue)}
    h = holder.copy(); h.translate(cam_at)
    parts["CamHolder"] = add(doc, "CamHolder", h, blue)

    # reference geometry
    c = build_camera(p); c.translate(cam_at)
    add(doc, "RatelPro", c, dark)
    for sx, n in ((-1, "L"), (1, "R")):
        add(doc, "Standoff" + n, Part.makeCylinder(p["so_d"] / 2.0, p["so_h"], Vector(sx * p["so_cc"] / 2.0, 0, 0)), grey)
        x = sx * p["cage_w"] / 2.0
        add(doc, "CamPlate" + n, box(min(x, x + sx * 2), max(x, x + sx * 2), 135, 160, -4, 24), grey, 60)
    ys, zs = info["sma"]
    n = Vector(0, -1, 1).normalize()
    ant = Part.makeCylinder(3.2, 12, Vector(0, ys, zs), n).fuse(
        Part.makeCylinder(1.5, 40, Vector(0, ys, zs) + n * 12, n)).fuse(
        Part.makeSphere(8, Vector(0, ys, zs) + n * 58))
    add(doc, "VTX_Antenna", ant, dark, 40)
    yc, zc = info["t_axis"]
    add(doc, "T_Antenna", Part.makeCylinder(p["t_tube_d"] / 2.0, 60, Vector(-30, yc, zc), Vector(1, 0, 0)), dark, 40)
    doc.recompute()

    for name, o in parts.items():
        s = o.Shape
        App.Console.PrintMessage("%s: valid=%s solids=%d vol=%.0f mm3\n" % (name, s.isValid(), len(s.Solids), s.Volume))
        print("%s: valid=%s solids=%d vol=%.0f mm3 bbox=%s" % (name, s.isValid(), len(s.Solids), s.Volume, s.BoundBox))

    doc.saveAs(os.path.join(OUT_DIR, DOC_NAME + ".FCStd"))

    import MeshPart
    os.makedirs(os.path.join(OUT_DIR, "stl"), exist_ok=True)
    os.makedirs(os.path.join(OUT_DIR, "step"), exist_ok=True)
    # print orientation: tail as modelled (floor on the bed); sleeve on its end
    pr = {"AntennaTail": tail.copy(), "CamHolder": holder.copy()}
    pr["CamHolder"].rotate(Vector(0, 0, 0), Vector(1, 0, 0), 90)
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
