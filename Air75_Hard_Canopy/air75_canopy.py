# -*- coding: utf-8 -*-
"""Rigid shell canopy for the BetaFPV Air75 II Champion, fixed 5 deg camera.

A rounded helmet shell in the style of the classic whoop canopy: bulbous nose
with the lens opening, arched side windows, roof vents and a tail that tapers
down to the rear post.  The C03 camera (10 mm barrel) pushes into a ring
inside the nose.  Three ears screw to the left, right and rear
flight-controller posts (25.5 mm whoop pattern, posts 18.03 mm from the
centre) with the stock M1.4 self-tapping screws.  The VTX whip leaves through
a hole in the rear slope, leaning back.

Frame coordinates: X right, Y forward, Z up.  Origin at the centre of the post
pattern; z = 0 is the plane the ears sit on.  The shell's lower edge floats
`skirt_z` above that so it clears the FC components.

Prints ears down; the domed roof needs support inside (or a slow bridge).
MEASURE marks values BetaFPV does not publish.
Run inside FreeCAD (Macro -> Execute, or exec from the Python console).
Earlier versions: air75_canopy_v1_skeleton.py.bak, air75_canopy_v2_faceted.py.bak.
"""

import math
import os

import FreeCAD as App
import Part
from FreeCAD import Vector

DOC_NAME = "Air75_Hard_Canopy"
OUT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()

P = dict(
    tilt=5.0,             # camera up-tilt, degrees
    # --- frame --------------------------------------------------------------
    post_pitch=25.5,      # adjacent posts (BetaFPV drawing; the FC page says 26 - MEASURE)
    screw_hole=1.6,       # M1.4 clearance
    head_clear=2.9,       # screw head; the ear web starts outside this
    foot_d=6.0,
    foot_t=1.0,
    ear_w=2.4,           # web / neck width
    tail_plug=2.2,        # solid length at the tail tip, over the rear tab
    ear_rise=4.0,         # how far the web runs up the shell wall
    # --- camera (C03) ---------------------------------------------------------
    lens_d=10.0,          # front barrel
    ring_fit=0.1,         # bore = lens_d + ring_fit (push fit)
    ring_wall=1.2,
    ring_len=4.0,
    lens_y=13.0,          # lens ring centre, ahead of the pattern centre
    lens_z=12.0,          # MEASURE: lens axis above the ears; camera PCB bottom is 7 mm lower
    # --- shell ------------------------------------------------------------------
    wall=0.6,
    skirt_z=1.5,          # MEASURE: lower edge above the ears (FC component clearance)
    roundness=2.4,        # superellipse exponent of the cross-sections
    # cross-sections front to back: (y, half width, top z)
    sections=[(16.0, 7.5, 19.5), (13.5, 10.0, 21.5), (8.0, 12.0, 23.0), (0.0, 12.5, 22.5),
              (-8.0, 9.5, 18.0), (-13.0, 5.5, 10.5), (-16.5, 3.2, 4.8)],
    # side windows, (y, z) triangles cut straight through both flanks
    windows=[[(3.5, 0.0), (11.0, 0.0), (8.5, 9.5)], [(-3.5, 0.0), (-11.5, 0.0), (-7.0, 8.0)]],
    # roof vents (x0, x1, y0, y1), mirrored about X
    vents=[(2.0, 4.6, 4.0, 8.5), (1.8, 3.8, -5.5, -1.5)],
    # --- VTX antenna exit in the rear slope -----------------------------------------
    ant_d=2.0,            # MEASURE: VTX whip over its sleeve
    ant_fit=0.4,
    ant_y=-9.0,
    ant_z=16.3,
    ant_lean=35.0,        # degrees back from vertical
    ant_boss_d=4.4,
)


def section(y, hw, zt, zs, n):
    """Closed arch: superellipse dome over a flat bottom at zs."""
    e = 2.0 / n
    pts = []
    for i in range(25):
        t = math.pi * i / 24.0
        c, sn = math.cos(t), math.sin(t)
        x = hw * math.copysign(abs(c) ** e, c)
        pts.append(Vector(x, y, zs + (zt - zs) * abs(sn) ** e))
    pts[0].z = pts[-1].z = zs
    bs = Part.BSplineCurve()
    bs.interpolate(pts)
    return Part.Wire([bs.toShape(), Part.makeLine(pts[-1], pts[0])])


def pod(p, shrink):
    zs = p["skirt_z"] - (0.01 if shrink else 0.0)
    secs = p["sections"]
    wires = []
    for i, (y, hw, zt) in enumerate(secs):
        if shrink:
            if i == 0:
                y -= shrink * 1.3
            if i == len(secs) - 1:
                y += shrink * 1.3
        wires.append(section(y, hw - shrink, zt - shrink, zs, p["roundness"]))
    return Part.makeLoft(wires, True, False)


def ear(p, f, reach, zs):
    """Thin flat tab with a slim web that sweeps up into the wall on a
    concave curve.  The web starts clear of the screw head, so nothing has to
    be notched out for the screwdriver."""
    # built once pointing along +X from the origin, then turned towards the
    # centre and moved to the post: mirrored construction gives inside-out solids
    target, f = f, Vector(0, 0, 0)
    d, n, up = Vector(1, 0, 0), Vector(0, 1, 0), Vector(0, 0, 1)
    ft, w = p["foot_t"], p["ear_w"] / 2.0
    r0 = p["head_clear"] / 2.0 + 0.3
    z1 = zs + p["ear_rise"]
    a, b = reach - r0, z1 - ft
    # web profile: concave quarter-ellipse as a 16-segment polygon (curved
    # faces here make the booleans against the lofted shell fail silently)
    prof = [Vector(r0, -w, 0), Vector(reach, -w, 0)]
    for i in range(17):
        t = math.pi / 2 * (1 - i / 16.0)
        prof.append(Vector(r0 + a * math.sin(t), -w, z1 - b * math.cos(t)))
    web = Part.Face(Part.makePolygon(prof + [prof[0]])).extrude(n * (2 * w))
    # flat tab: round foot blending into a neck as wide as the web
    q = [f - n * w, f + n * w, f + n * w + d * reach, f - n * w + d * reach]
    tab = Part.makeCylinder(p["foot_d"] / 2.0, ft, f).fuse(
        Part.Face(Part.makePolygon(q + [q[0]])).extrude(up * ft))
    e = tab.fuse(web).removeSplitter()
    e.rotate(Vector(0, 0, 0), up, math.degrees(math.atan2(-target.y, -target.x)))
    e.translate(target)
    return e


def build(p):
    a = math.radians(p["tilt"])
    axis = Vector(0, math.cos(a), math.sin(a))
    C = Vector(0, p["lens_y"], p["lens_z"])
    r_in = (p["lens_d"] + p["ring_fit"]) / 2.0
    r_out = r_in + p["ring_wall"]
    L = p["ring_len"]
    R = p["post_pitch"] / math.sqrt(2)
    zs = p["skirt_z"]

    outer = pod(p, 0.0)
    cavity = pod(p, p["wall"])
    # hollow the shell first, then add the trimmed extras: cutting the cavity
    # out of everything at once gives an invalid solid
    body = outer.cut(cavity)

    # antenna boss on the rear slope
    al = math.radians(p["ant_lean"])
    adir = Vector(0, -math.sin(al), math.cos(al))
    ap = Vector(0, p["ant_y"], p["ant_z"])
    adds = [Part.makeCylinder(p["ant_boss_d"] / 2.0, 4.5, ap - adir * 2.0, adir)]

    # ears on the left, right and rear posts: foot + rib into the wall
    hw0 = [s for s in p["sections"] if s[0] == 0.0][0][1]
    y_tail = p["sections"][-1][0]
    feet = [(Vector(-R, 0, 0), R - hw0 + 0.35), (Vector(R, 0, 0), R - hw0 + 0.35)]   # web ends inside the wall
    for f, reach in feet:
        adds.append(ear(p, f, reach, zs))
    for extra in adds:
        body = body.fuse(extra.cut(cavity))

    # rear: the last few mm of the tail stay solid and run down into a flat tab
    rear = Vector(0, -R, 0)
    y_plug = y_tail + p["tail_plug"]
    hw_t = p["sections"][-1][1]
    tip = outer.common(Part.makeBox(40, p["tail_plug"] + 1.0, 40, Vector(-20, y_tail - 1.0, 0)))
    riser = Part.makeBox(2 * hw_t - 0.6, p["tail_plug"], zs + 0.3, Vector(-hw_t + 0.3, y_tail, 0))
    neck = Part.makeBox(2 * hw_t - 0.6, y_plug + R, p["foot_t"], Vector(-hw_t + 0.3, -R, 0))
    body = body.fuse(tip).fuse(riser).fuse(neck).fuse(Part.makeCylinder(p["foot_d"] / 2.0, p["foot_t"], rear))
    feet.append((rear, 0.0))

    # side windows and roof vents
    for tri in p["windows"]:
        v = [Vector(-30, y, zs - 1.0 if z == 0.0 else z) for y, z in tri]
        body = body.cut(Part.Face(Part.makePolygon(v + [v[0]])).extrude(Vector(60, 0, 0)))
    for x0, x1, y0, y1 in p["vents"]:
        for sx in (-1, 1):
            xa, xb = sorted((sx * x0, sx * x1))
            body = body.cut(Part.makeBox(xb - xa, y1 - y0, 20, Vector(xa, y0, 14)))

    # lens ring inside the nose, then the bore out through the front
    body = body.fuse(Part.makeCylinder(r_out, L, C - axis * (L / 2.0), axis).common(outer))
    body = body.cut(Part.makeCylinder(r_in, L + 12, C - axis * (L / 2.0 + 4), axis))
    # antenna bore and screw holes
    body = body.cut(Part.makeCylinder((p["ant_d"] + p["ant_fit"]) / 2.0, 14, ap - adir * 7.0, adir))
    for f, _ in feet:
        body = body.cut(Part.makeCylinder(p["screw_hole"] / 2.0, 4, f - Vector(0, 0, 1)))
    return body.removeSplitter(), dict(C=C, axis=axis, R=R, cavity=cavity, ap=ap, adir=adir)


def build_camera(p, info):
    """Reference C03: 10 mm barrel, 8.5 mm holder, 11 x 14 PCB, 15 mm deep."""
    cam = Part.makeCylinder(p["lens_d"] / 2.0, 6, Vector(0, -6, 0), Vector(0, 1, 0))
    cam = cam.fuse(Part.makeBox(8.5, 7, 8.5, Vector(-4.25, -13, -4.25)))
    cam = cam.fuse(Part.makeBox(11, 2, 14, Vector(-5.5, -15, -7)))
    cam.rotate(Vector(0, 0, 0), Vector(1, 0, 0), p["tilt"])
    cam.translate(info["C"] + info["axis"] * (p["ring_len"] / 2.0 + 1.0))
    return cam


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
    canopy, info = build(p)
    R = info["R"]
    c = add(doc, "Canopy", canopy, (0.85, 0.12, 0.22))
    cam = add(doc, "C03", build_camera(p, info), (0.25, 0.25, 0.28))
    fc = Part.makeBox(p["post_pitch"], p["post_pitch"], 1.0,
                      Vector(-p["post_pitch"] / 2.0, -p["post_pitch"] / 2.0, -1.0))
    fc.rotate(Vector(0, 0, 0), Vector(0, 0, 1), 45)
    add(doc, "FC", fc, (0.1, 0.4, 0.2), 30)
    for i, (x, y) in enumerate(((-R, 0), (R, 0), (0, R), (0, -R))):
        add(doc, "Post%d" % i, Part.makeCylinder(1.5, 4, Vector(x, y, -5)), (0.55, 0.55, 0.55))
    add(doc, "VTX_Antenna", Part.makeCylinder(p["ant_d"] / 2.0, 34, info["ap"] - info["adir"] * 8,
                                              info["adir"]), (0.25, 0.25, 0.28))
    doc.recompute()

    s = c.Shape
    print("Canopy: valid=%s solids=%d vol=%.1f mm3 (PETG %.2f g, PLA %.2f g) bbox=%s" % (
        s.isValid(), len(s.Solids), s.Volume, s.Volume * 1.27e-3, s.Volume * 1.24e-3, s.BoundBox))
    print("overlap with camera: %.3f mm3" % s.common(cam.Shape).Volume)
    slid = cam.Shape.copy()
    slid.translate(info["axis"] * -5.5)
    print("overlap with camera slid 5.5 mm back (insertion): %.3f mm3" % s.common(slid).Volume)
    print("camera outside the cavity+snout: %.3f mm3" % cam.Shape.cut(info["cavity"]).cut(
        Part.makeCylinder(p["lens_d"], 12, info["C"] - info["axis"] * 5, info["axis"])).Volume)
    print("camera lowest point z=%.2f" % cam.Shape.BoundBox.ZMin)

    doc.saveAs(os.path.join(OUT_DIR, DOC_NAME + ".FCStd"))
    import MeshPart
    for sub in ("stl", "step"):
        os.makedirs(os.path.join(OUT_DIR, sub), exist_ok=True)
    MeshPart.meshFromShape(Shape=s, LinearDeflection=0.01, AngularDeflection=0.1,
                           Relative=False).write(os.path.join(OUT_DIR, "stl", "Canopy.stl"))
    s.exportStep(os.path.join(OUT_DIR, "step", "Canopy.step"))
    if App.GuiUp:
        import FreeCADGui as Gui
        Gui.activeDocument().activeView().viewIsometric()
        Gui.SendMsgToActiveView("ViewFit")
    return doc


if __name__ == "__main__" or "__file__" in dir():
    main()
