"""Ethix Prop Tool holder - parametric PartDesign feature tree.

Builds Ethix_Tool_Case.FCStd as a Body you can edit in FreeCAD: every
dimension lives in the Params spreadsheet (change a cell, recompute), each
sketch is fully constrained and bound to the sheet by expressions, and the
feature tree reads top to bottom: plate pads, clip pads, saddle bores, bit
covers (pad, pocket, mirror), countersunk holes, fillets.

Run once headless to create the file (freecadcmd build_tree.py) or from the
FreeCAD macro menu; afterwards edit the document directly, no script needed.
"""

import math
import os

import FreeCAD as App
import Part
import Sketcher
from FreeCAD import Vector

DOC_NAME = "Ethix_Tool_Case"
OUT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()

# input parameters: (alias, value, comment)
INPUTS = [
    ("tool_d", 12.0, "socket arm diameter (measured)"),
    ("grip_d", 10.0, "knurled grip diameter on the bit arms (measured)"),
    ("sock_half", 23.5, "centre to socket face, 47 mm end to end (measured)"),
    ("grip_half", 20.5, "centre to end of the knurled grip (photo split)"),
    ("bit_len", 16.5, "bare bit beyond the grip, grip + bit = 37 (measured 74 tip to tip)"),
    ("bit_d", 3.2, "bit shank diameter"),
    ("plate", 2.4, "plate thickness"),
    ("wall", 1.2, "clip wall thickness"),
    ("arm_clear", 0.25, "radial clearance of a saddle around the arm"),
    ("snap", 0.5, "how far each lip reaches inside the arm diameter"),
    ("clip_len", 8.0, "clip length along the arm"),
    ("lift", 1.2, "saddle floor above the plate"),
    ("end_margin", 2.5, "plate beyond the clips along the arm"),
    ("plate_margin", 0.8, "plate beyond the clip sides"),
    ("plate_r", 2.0, "plate corner radius"),
    ("cover_clear", 1.5, "bit cover: gap each side of the shank"),
    ("cover_wall", 2.4, "bit cover wall thickness"),
    ("cover_above", "=z_lip_g - zc - bit_d / 2",
     "cover wall height above the top of the bit; this formula keeps the cover top level with the grip clips, type a number to set it freely"),
    ("screw_d", 3.4, "M3 clearance hole"),
    ("screw_head", 6.0, "countersink diameter (DIN 965 flat head)"),
    ("screw_gap", 0.5, "countersink edge to the clip foot"),
    ("round_r", 0.5, "edge fillet; keep under wall / 2"),
    ("cover_top_r", 0.5, "bit cover top-edge radius; 0.5 is the most the kernel blends with the 0.5 corner arcs"),
    ("cover_gap", 5.0, "gap between the grip clip end and the start of the bit cover"),
]
# derived cells: (alias, expression, comment)
DERIVED = [
    ("R", "=tool_d / 2 + arm_clear", "socket saddle radius"),
    ("Rg", "=grip_d / 2 + arm_clear", "grip saddle radius"),
    ("zc", "=plate + max(R; Rg) + lift", "arm axis height"),
    ("half_open", "=tool_d / 2 - snap", "half lip opening, socket clips"),
    ("half_open_g", "=grip_d / 2 - snap", "half lip opening, grip clips"),
    ("z_lip", "=zc + sqrt(R ^ 2 - half_open ^ 2)", "socket clip height"),
    ("z_lip_g", "=zc + sqrt(Rg ^ 2 - half_open_g ^ 2)", "grip clip height"),
    ("clip_w", "=2 * (R + wall)", "socket clip width"),
    ("clip_wg", "=2 * (Rg + wall)", "grip clip width"),
    ("clip_x", "=sock_half - clip_len / 2 - 3", "socket clip centre from hub"),
    ("clip_y", "=grip_half - clip_len / 2 - 1", "grip clip centre from hub"),
    ("plate_wx", "=clip_w + 2 * plate_margin", "plate width, socket arm"),
    ("plate_wy", "=clip_wg + 2 * plate_margin", "plate width, bit arm"),
    ("plate_lx", "=clip_x + clip_len / 2 + end_margin", "plate half length, socket arm"),
    ("cov_in", "=bit_d + 2 * cover_clear", "channel width inside"),
    ("cov_out", "=cov_in + 2 * cover_wall", "channel width outside"),
    ("cov_h", "=zc + bit_d / 2 + cover_above", "channel height"),
    ("cov_y0", "=clip_y + clip_len / 2 + cover_gap + 1", "plate end; cover wall starts 1 mm before it"),
    ("cov_tip", "=grip_half + bit_len + cov_in / 2", "channel inside end"),
    ("cov_end", "=cov_tip + cover_wall", "channel outside end"),
    ("screw_x", "=clip_x - clip_len / 2 - round_r - screw_gap - screw_head / 2", "screw holes on the socket axis"),
]


def make_sheet(doc):
    sh = doc.addObject("Spreadsheet::Sheet", "Params")
    sh.set("A1", "Inputs"); sh.set("A2", "name"); sh.set("B2", "value"); sh.set("C2", "note")
    row = 3
    for alias, val, note in INPUTS:
        sh.set("A%d" % row, alias); sh.set("B%d" % row, val if isinstance(val, str) else "=%r" % val); sh.set("C%d" % row, note)
        sh.setAlias("B%d" % row, alias)
        row += 1
    row += 1
    sh.set("A%d" % row, "Derived (do not edit)"); row += 1
    for alias, expr, note in DERIVED:
        sh.set("A%d" % row, alias); sh.set("B%d" % row, expr); sh.set("C%d" % row, note)
        sh.setAlias("B%d" % row, alias)
        row += 1
    return sh


def plane(body, role):
    return [f for f in body.Origin.OriginFeatures if f.Role == role][0]


def new_sketch(body, name, role, turn=0):
    sk = body.newObject("Sketcher::SketchObject", name)
    sk.AttachmentSupport = [(plane(body, role), "")]
    sk.MapMode = "FlatFace"
    if turn:
        sk.AttachmentOffset = App.Placement(Vector(0, 0, 0), App.Rotation(Vector(0, 0, 1), turn))
    return sk


def rect(sk, w_expr, h_expr, cx_expr="0", cy_expr="0", prefix=""):
    """Axis-aligned rectangle, centre (cx, cy), fully constrained by expressions."""
    V = lambda x, y: Vector(x, y, 0)
    i0 = sk.GeometryCount
    sk.addGeometry(Part.LineSegment(V(-5, -5), V(5, -5)), False)
    sk.addGeometry(Part.LineSegment(V(5, -5), V(5, 5)), False)
    sk.addGeometry(Part.LineSegment(V(5, 5), V(-5, 5)), False)
    sk.addGeometry(Part.LineSegment(V(-5, 5), V(-5, -5)), False)
    a, b, c, d = i0, i0 + 1, i0 + 2, i0 + 3
    sk.addConstraint(Sketcher.Constraint("Coincident", a, 2, b, 1))
    sk.addConstraint(Sketcher.Constraint("Coincident", b, 2, c, 1))
    sk.addConstraint(Sketcher.Constraint("Coincident", c, 2, d, 1))
    sk.addConstraint(Sketcher.Constraint("Coincident", d, 2, a, 1))
    sk.addConstraint(Sketcher.Constraint("Horizontal", a))
    sk.addConstraint(Sketcher.Constraint("Horizontal", c))
    sk.addConstraint(Sketcher.Constraint("Vertical", b))
    sk.addConstraint(Sketcher.Constraint("Vertical", d))
    n = sk.addConstraint(Sketcher.Constraint("DistanceX", a, 1, a, 2, 10.0))
    sk.renameConstraint(n, prefix + "width"); sk.setExpression(".Constraints." + prefix + "width", w_expr)
    n = sk.addConstraint(Sketcher.Constraint("DistanceY", b, 1, b, 2, 10.0))
    sk.renameConstraint(n, prefix + "height"); sk.setExpression(".Constraints." + prefix + "height", h_expr)
    # centre: midpoint of the diagonal a1-c1 sits at (cx, cy) via a construction point
    p = sk.addGeometry(Part.Point(V(0, 0)), True)
    sk.addConstraint(Sketcher.Constraint("Symmetric", a, 1, c, 1, p, 1))
    n = sk.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, p, 1, 0.0))
    sk.renameConstraint(n, prefix + "cx"); sk.setExpression(".Constraints." + prefix + "cx", cx_expr)
    n = sk.addConstraint(Sketcher.Constraint("DistanceY", -1, 1, p, 1, 0.0))
    sk.renameConstraint(n, prefix + "cy"); sk.setExpression(".Constraints." + prefix + "cy", cy_expr)


def rrect(sk, w_expr, h_expr, cx_expr, cy_expr, r_expr, prefix=""):
    """Axis-aligned rectangle with four rounded corners (radius r_expr),
    centre (cx, cy), fully constrained by expressions."""
    V = lambda x, y: Vector(x, y, 0)
    Z = Vector(0, 0, 1)
    hp = math.pi / 2
    i0 = sk.GeometryCount
    sk.addGeometry(Part.LineSegment(V(-4, -5), V(4, -5)), False)                     # a bottom
    sk.addGeometry(Part.ArcOfCircle(Part.Circle(V(4, -4), Z, 1), -hp, 0), False)      # BR
    sk.addGeometry(Part.LineSegment(V(5, -4), V(5, 4)), False)                       # b right
    sk.addGeometry(Part.ArcOfCircle(Part.Circle(V(4, 4), Z, 1), 0, hp), False)        # TR
    sk.addGeometry(Part.LineSegment(V(4, 5), V(-4, 5)), False)                       # c top
    sk.addGeometry(Part.ArcOfCircle(Part.Circle(V(-4, 4), Z, 1), hp, 2 * hp), False)  # TL
    sk.addGeometry(Part.LineSegment(V(-5, 4), V(-5, -4)), False)                     # d left
    sk.addGeometry(Part.ArcOfCircle(Part.Circle(V(-4, -4), Z, 1), 2 * hp, 3 * hp), False)  # BL
    a, br, b, tr, c, tl, d, bl = range(i0, i0 + 8)
    for g1, g2 in ((a, br), (br, b), (b, tr), (tr, c), (c, tl), (tl, d), (d, bl), (bl, a)):
        sk.addConstraint(Sketcher.Constraint("Tangent", g1, 2, g2, 1))
    sk.addConstraint(Sketcher.Constraint("Horizontal", a))
    sk.addConstraint(Sketcher.Constraint("Horizontal", c))
    sk.addConstraint(Sketcher.Constraint("Vertical", b))
    sk.addConstraint(Sketcher.Constraint("Vertical", d))
    for g in (tr, tl, bl):
        sk.addConstraint(Sketcher.Constraint("Equal", br, g))
    n = sk.addConstraint(Sketcher.Constraint("Radius", br, 1.0))
    sk.renameConstraint(n, prefix + "corner"); sk.setExpression(".Constraints." + prefix + "corner", r_expr)
    n = sk.addConstraint(Sketcher.Constraint("DistanceX", d, 1, b, 1, 10.0))
    sk.renameConstraint(n, prefix + "width"); sk.setExpression(".Constraints." + prefix + "width", w_expr)
    n = sk.addConstraint(Sketcher.Constraint("DistanceY", a, 1, c, 1, 10.0))
    sk.renameConstraint(n, prefix + "height"); sk.setExpression(".Constraints." + prefix + "height", h_expr)
    p = sk.addGeometry(Part.Point(V(0, 0)), True)
    sk.addConstraint(Sketcher.Constraint("Symmetric", bl, 3, tr, 3, p, 1))
    n = sk.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, p, 1, 0.0))
    sk.renameConstraint(n, prefix + "cx"); sk.setExpression(".Constraints." + prefix + "cx", cx_expr)
    n = sk.addConstraint(Sketcher.Constraint("DistanceY", -1, 1, p, 1, 0.0))
    sk.renameConstraint(n, prefix + "cy"); sk.setExpression(".Constraints." + prefix + "cy", cy_expr)


def slot_y(sk, w_expr, y0_expr, y1_expr, r_expr, prefix=""):
    """Channel outline along +Y: flat start at y0 with rounded corners
    (radius r_expr), full semicircle end whose centre is at y1, on x = 0."""
    V = lambda x, y: Vector(x, y, 0)
    Z = Vector(0, 0, 1)
    hp = math.pi / 2
    i0 = sk.GeometryCount
    sk.addGeometry(Part.LineSegment(V(-3, 20), V(3, 20)), False)                      # a start
    sk.addGeometry(Part.ArcOfCircle(Part.Circle(V(3, 21), Z, 1), -hp, 0), False)       # SR
    sk.addGeometry(Part.LineSegment(V(4, 21), V(4, 40)), False)                       # b right
    sk.addGeometry(Part.ArcOfCircle(Part.Circle(V(0, 40), Z, 4), 0, 2 * hp), False)    # end
    sk.addGeometry(Part.LineSegment(V(-4, 40), V(-4, 21)), False)                     # d left
    sk.addGeometry(Part.ArcOfCircle(Part.Circle(V(-3, 21), Z, 1), 2 * hp, 3 * hp), False)  # SL
    a, sr, b, e, d, sl = range(i0, i0 + 6)
    for g1, g2 in ((a, sr), (sr, b), (b, e), (e, d), (d, sl), (sl, a)):
        sk.addConstraint(Sketcher.Constraint("Tangent", g1, 2, g2, 1))
    sk.addConstraint(Sketcher.Constraint("Horizontal", a))
    sk.addConstraint(Sketcher.Constraint("Vertical", b))
    sk.addConstraint(Sketcher.Constraint("Vertical", d))
    sk.addConstraint(Sketcher.Constraint("Equal", sr, sl))
    sk.addConstraint(Sketcher.Constraint("PointOnObject", e, 3, -2))    # end arc centre on the Y axis
    n = sk.addConstraint(Sketcher.Constraint("Radius", sr, 1.0))
    sk.renameConstraint(n, prefix + "corner"); sk.setExpression(".Constraints." + prefix + "corner", r_expr)
    n = sk.addConstraint(Sketcher.Constraint("DistanceX", d, 1, b, 1, 8.0))
    sk.renameConstraint(n, prefix + "width"); sk.setExpression(".Constraints." + prefix + "width", w_expr)
    n = sk.addConstraint(Sketcher.Constraint("DistanceY", -1, 1, a, 1, 20.0))
    sk.renameConstraint(n, prefix + "y0"); sk.setExpression(".Constraints." + prefix + "y0", y0_expr)
    n = sk.addConstraint(Sketcher.Constraint("DistanceY", -1, 1, e, 3, 40.0))
    sk.renameConstraint(n, prefix + "y1"); sk.setExpression(".Constraints." + prefix + "y1", y1_expr)


def circle(sk, r_expr, cx_expr, cy_expr, prefix=""):
    i = sk.addGeometry(Part.Circle(Vector(0, 5, 0), Vector(0, 0, 1), 5), False)
    n = sk.addConstraint(Sketcher.Constraint("Radius", i, 5.0))
    sk.renameConstraint(n, prefix + "radius"); sk.setExpression(".Constraints." + prefix + "radius", r_expr)
    n = sk.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, i, 3, 0.0))
    sk.renameConstraint(n, prefix + "cx"); sk.setExpression(".Constraints." + prefix + "cx", cx_expr)
    n = sk.addConstraint(Sketcher.Constraint("DistanceY", -1, 1, i, 3, 5.0))
    sk.renameConstraint(n, prefix + "cy"); sk.setExpression(".Constraints." + prefix + "cy", cy_expr)


def pad(body, sketch, name, length_expr, reversed_=False):
    sketch.Document.recompute()
    print("  %-14s dof=%s %s" % (sketch.Name, sketch.solve(), sketch.getStatusString()), flush=True)
    p = body.newObject("PartDesign::Pad", name)
    p.Refine = True
    p.Profile = sketch
    p.setExpression("Length", length_expr)
    p.Reversed = reversed_
    sketch.Visibility = False
    _check(p)
    return p


def _check(o):
    o.Document.recompute()
    st = o.getStatusString()
    bad = (not o.isValid()) or st not in ("Valid", "Touched", "")
    if hasattr(o, "Shape"):
        bad = bad or o.Shape.isNull() or not o.Shape.isValid()
    print("  %-14s %s  vol=%s" % (o.Name, st, ("%.0f" % o.Shape.Volume) if hasattr(o, "Shape") and not o.Shape.isNull() else "-"), flush=True)
    if bad:
        for sub in getattr(o, "Profile", [None])[:1] if isinstance(getattr(o, "Profile", None), tuple) else []:
            pass
        raise RuntimeError("feature %s failed: %s" % (o.Name, st))


def pocket(body, sketch, name, length_expr=None, midplane=False, through=False, reversed_=False):
    sketch.Document.recompute()
    print("  %-14s dof=%s %s" % (sketch.Name, sketch.solve(), sketch.getStatusString()), flush=True)
    p = body.newObject("PartDesign::Pocket", name)
    p.Refine = True
    p.Profile = sketch
    if through:
        p.Type = "ThroughAll"
    else:
        p.setExpression("Length", length_expr)
    if midplane:
        p.SideType = "Symmetric"
    p.Reversed = reversed_
    sketch.Visibility = False
    _check(p)
    return p


# ---------------------------------------------------------------- fillets ---
def _mid(e):
    return e.valueAt(e.FirstParameter + 0.5 * (e.LastParameter - e.FirstParameter))


def nontangent(shape, minang=0.05):
    out = []
    for i, e in enumerate(shape.Edges):
        fs = shape.ancestorsOfType(e, Part.Face)
        if len(fs) != 2:
            continue
        m = _mid(e)
        n = []
        for f in fs:
            u, v = f.Surface.parameter(m)
            n.append(f.normalAt(u, v))
        if n[0].getAngle(n[1]) > minang:
            out.append((i, e))
    return out


def is_convex(shape, e):
    fs = shape.ancestorsOfType(e, Part.Face)
    m = _mid(e)
    n = []
    for f in fs:
        u, v = f.Surface.parameter(m)
        n.append(f.normalAt(u, v))
    dv = n[0] - n[1]
    if dv.Length < 1e-6:
        return True
    return not shape.isInside(m + dv * (0.05 / dv.Length), 1e-6, True)


def is_vert(e):
    t = e.valueAt(e.LastParameter) - e.valueAt(e.FirstParameter)
    return e.Length > 1e-6 and abs(t.z) > 0.999 * t.Length


def fillet_stages(shape, plate, screw_x, cov_half_in=0.0, cov_y0=0.0):
    """Same staging as the baked script, as (name, [edge names]) lists."""
    def channel_end(e):
        m = _mid(e)
        return (is_vert(e) and abs(abs(m.x) - cov_half_in) < 0.2
                and abs(abs(m.y) - (cov_y0 - 1.0)) < 0.2 and is_convex(shape, e))

    def on_top(e):
        return abs(_mid(e).z - plate) < 0.01

    def at_screw(e):
        return abs(_mid(e).y) < 3.5 and abs(abs(_mid(e).x) - screw_x) < 3.5

    def is_mouth(e):
        fs = shape.ancestorsOfType(e, Part.Face)
        kinds = sorted(type(f.Surface).__name__ for f in fs)
        if kinds != ["Cylinder", "Plane"] or e.Length < 2 or is_vert(e):
            return False
        pl = [f for f in fs if type(f.Surface).__name__ == "Plane"][0]
        return abs(pl.Surface.Axis.z) < 0.01 and _mid(e).z < plate + 10

    def cover_top(e):
        return not is_vert(e) and _mid(e).z > plate + 0.5 and abs(_mid(e).y) > cov_y0 - 1.2

    return [
        ("Perimeter", lambda e: on_top(e) and not at_screw(e) and is_convex(shape, e)),
        ("Mouths", is_mouth),
        ("ChannelEnds", channel_end),    # other vertical corners are rounded in the sketches
        ("WallTops", lambda e: not is_vert(e) and _mid(e).z > plate + 0.5 and not cover_top(e)),
        ("Underside", lambda e: _mid(e).z < 0.01),
        ("Countersinks", lambda e: on_top(e) and at_screw(e)),
        ("Feet", lambda e: on_top(e) and not at_screw(e) and not is_convex(shape, e)),
        ("CoverTops", cover_top),       # own radius, cover_top_r
    ]


def _try_fillet_feature(doc, body, name, names, r, radii, param="round_r"):
    tip = body.Tip
    for rr in radii:
        f = body.newObject("PartDesign::Fillet", "Fillet" + name)
        f.Base = (tip, names)
        f.Radius = rr
        doc.recompute()
        if f.isValid() and not f.Shape.isNull() and f.Shape.isValid():
            f.setExpression("Radius", "Params.%s" % param if rr == r
                            else "Params.%s * %.1f" % (param, rr / r))
            return rr
        body.removeObject(f)
        doc.removeObject(f.Name)
        body.Tip = tip
        doc.recompute()
    return None


def add_fillets(doc, body, plate, screw_x, r, cov_half_in, cov_y0, cover_top_r):
    """One PartDesign Fillet feature per stage; a stage the kernel refuses is
    split into its convex and concave edges and tried again."""
    done, skipped = [], []
    stage_names = [s[0] for s in fillet_stages(body.Shape, plate, screw_x)]
    for k, name in enumerate(stage_names):
        r0, param = (cover_top_r, "cover_top_r") if name == "CoverTops" else (r, "round_r")
        radii = (r0, 0.8 * r0, 0.6 * r0)
        shape = body.Tip.Shape
        pick = fillet_stages(shape, plate, screw_x, cov_half_in, cov_y0)[k][1]
        edges = [(i, e) for i, e in nontangent(shape) if pick(e)]
        if not edges:
            continue
        names = ["Edge%d" % (i + 1) for i, e in edges]
        rr = _try_fillet_feature(doc, body, name, names, r0, radii, param)
        if rr is not None:
            done.append("%s r%.2f (%d edges)" % (name, rr, len(names)))
            continue
        for sub, flag in (("Convex", True), ("Concave", False)):
            shape = body.Tip.Shape
            pick = fillet_stages(shape, plate, screw_x, cov_half_in, cov_y0)[k][1]
            sub_names = ["Edge%d" % (i + 1) for i, e in nontangent(shape)
                         if pick(e) and is_convex(shape, e) == flag]
            if not sub_names:
                continue
            rr = _try_fillet_feature(doc, body, name + sub, sub_names, r0, radii, param)
            if rr is not None:
                done.append("%s%s r%.2f (%d edges)" % (name, sub, rr, len(sub_names)))
            else:
                skipped.append("%s%s (%d edges)" % (name, sub, len(sub_names)))
    return done, skipped


def build_tool(doc, sh):
    """Reference tool, a plain Part feature bound to the sheet by expressions."""
    t = doc.addObject("Part::Feature", "ToolRef")
    v = {a: float(sh.get(a)) for a in ("tool_d", "grip_d", "sock_half", "grip_half",
                                        "bit_len", "bit_d", "zc")}
    r, zc = v["tool_d"] / 2.0, v["zc"]
    g, b, rb = v["grip_half"], v["bit_len"], v["bit_d"] / 2.0
    s = Part.makeCylinder(r, 2 * v["sock_half"], Vector(-v["sock_half"], 0, zc), Vector(1, 0, 0))
    s = s.fuse(Part.makeCylinder(v["grip_d"] / 2.0, 2 * g, Vector(0, -g, zc), Vector(0, 1, 0)))
    s = s.fuse([Part.makeCylinder(rb, b, Vector(0, g, zc), Vector(0, 1, 0)),
                Part.makeCylinder(rb, b, Vector(0, -g - b, zc), Vector(0, 1, 0))])
    s = s.cut([Part.makeCylinder(4.6, 9.0, Vector(v["sock_half"] - 9.0, 0, zc), Vector(1, 0, 0)),
               Part.makeCylinder(4.6, 9.0, Vector(-v["sock_half"], 0, zc), Vector(1, 0, 0))])
    t.Shape = s
    return t


def main():
    import traceback
    try:
        _main()
    except Exception:
        traceback.print_exc()
        raise


def _main():
    if DOC_NAME in App.listDocuments():
        App.closeDocument(DOC_NAME)
    doc = App.newDocument(DOC_NAME)
    sh = make_sheet(doc)
    doc.recompute()

    body = doc.addObject("PartDesign::Body", "Holder")

    # --- plate: two rounded-corner rectangles crossing at the hub ---------
    sk = new_sketch(body, "PlateXSketch", "XY_Plane")
    rect(sk, "Params.plate_lx * 2", "Params.plate_wx")
    pad(body, sk, "PlateX", "Params.plate")
    sk = new_sketch(body, "PlateYSketch", "XY_Plane")
    rect(sk, "Params.plate_wy", "Params.cov_y0 * 2")
    plate_y = pad(body, sk, "PlateY", "Params.plate")
    names = ["Edge%d" % (i + 1) for i, e in enumerate(plate_y.Shape.Edges) if is_vert(e)]
    f = body.newObject("PartDesign::Fillet", "PlateCorners")
    f.Base = (plate_y, names)
    f.setExpression("Radius", "Params.plate_r")
    _check(f)

    # --- clip blocks ------------------------------------------------------
    sk = new_sketch(body, "SocketClipsSketch", "XY_Plane")
    rrect(sk, "Params.clip_len", "Params.clip_w", "Params.clip_x", "0", "Params.round_r", "a_")
    rrect(sk, "Params.clip_len", "Params.clip_w", "-Params.clip_x", "0", "Params.round_r", "b_")
    pad(body, sk, "SocketClips", "Params.z_lip")
    sk = new_sketch(body, "GripClipsSketch", "XY_Plane")
    rrect(sk, "Params.clip_wg", "Params.clip_len", "0", "Params.clip_y", "Params.round_r", "a_")
    rrect(sk, "Params.clip_wg", "Params.clip_len", "0", "-Params.clip_y", "Params.round_r", "b_")
    pad(body, sk, "GripClips", "Params.z_lip_g")

    # --- saddle bores: the lips open where the pad height meets the circle --
    sk = new_sketch(body, "SocketBoreSketch", "YZ_Plane")
    circle(sk, "Params.R", "0", "Params.zc")
    pocket(body, sk, "SocketBore", "2 * (Params.clip_x + Params.clip_len / 2 + 1)", midplane=True)
    sk = new_sketch(body, "GripBoreSketch", "XZ_Plane")
    circle(sk, "Params.Rg", "0", "Params.zc")
    pocket(body, sk, "GripBore", "2 * (Params.clip_y + Params.clip_len / 2 + 1)", midplane=True)

    # --- bit covers: one sketch per side, the -Y side is the same sketch
    #     turned 180 degrees about Z; pad the outline, pocket the channel ---
    for side, turn in (("", 0), ("Neg", 180)):
        sk = new_sketch(body, "Cover%sSketch" % side, "XY_Plane", turn)
        slot_y(sk, "Params.cov_out", "Params.cov_y0 - 1", "Params.cov_end - Params.cov_out / 2",
               "Params.round_r")
        pad(body, sk, "Cover" + side, "Params.cov_h")
        sk = new_sketch(body, "Channel%sSketch" % side, "XY_Plane", turn)
        slot_y(sk, "Params.cov_in", "Params.cov_y0 - 2", "Params.cov_tip - Params.cov_in / 2",
               "Params.round_r")
        sk.setExpression("AttachmentOffset.Base.z", "Params.cov_h")
        pocket(body, sk, "Channel" + side, "Params.cov_h - Params.plate")

    # --- countersunk M3 holes ---------------------------------------------
    sk = new_sketch(body, "ScrewSketch", "XY_Plane")
    sk.setExpression("AttachmentOffset.Base.z", "Params.plate")
    circle(sk, "Params.screw_d / 2", "Params.screw_x", "0", "a_")
    circle(sk, "Params.screw_d / 2", "-Params.screw_x", "0", "b_")
    hole = body.newObject("PartDesign::Hole", "Screws")
    hole.Refine = True
    hole.Profile = sk
    hole.DepthType = "ThroughAll"
    hole.Threaded = False
    hole.setExpression("Diameter", "Params.screw_d")
    hole.HoleCutType = "Countersink"
    hole.setExpression("HoleCutDiameter", "Params.screw_head")
    hole.HoleCutCountersinkAngle = 90.0
    sk.Visibility = False
    _check(hole)

    for o in body.Group:
        if not o.isValid():
            print("INVALID:", o.Name, o.getStatusString())
    tool = build_tool(doc, sh)
    doc.recompute()
    print("tree built: %d features, body valid=%s, vol=%.0f mm3"
          % (len(body.Group), body.Shape.isValid(), body.Shape.Volume))
    bb = body.Shape.BoundBox
    print("size %.1f x %.1f x %.1f mm" % (bb.XLength, bb.YLength, bb.ZLength))
    print("holder/tool interference %.3f mm3" % body.Shape.common(tool.Shape).Volume)

    done, skipped = add_fillets(doc, body, float(sh.get("plate")), float(sh.get("screw_x")),
                                float(sh.get("round_r")), float(sh.get("cov_in")) / 2.0,
                                float(sh.get("cov_y0")), float(sh.get("cover_top_r")))
    print("fillets: " + ", ".join(done))
    if skipped:
        print("fillets skipped: " + ", ".join(skipped))
    doc.recompute()
    print("final valid=%s vol=%.0f mm3, tip=%s" % (body.Shape.isValid(), body.Shape.Volume, body.Tip.Name))

    for o in doc.Objects:
        if o.TypeId.startswith("Sketcher") or o.TypeId == "Spreadsheet::Sheet":
            o.Visibility = False
    body.Visibility = True
    tool.Visibility = True
    doc.saveAs(os.path.join(OUT_DIR, DOC_NAME + ".FCStd"))

    # exports from the body
    tmp = doc.addObject("Part::Feature", "_export")
    s = body.Shape.copy()
    bb = s.BoundBox
    s.translate(Vector(-bb.XMin, -bb.YMin, -bb.ZMin))
    tmp.Shape = s
    doc.recompute()
    Part.export([tmp], os.path.join(OUT_DIR, "Holder.step"))
    import MeshPart
    MeshPart.meshFromShape(Shape=s, LinearDeflection=0.05, AngularDeflection=0.3,
                           Relative=False).write(os.path.join(OUT_DIR, "Holder.stl"))
    doc.removeObject(tmp.Name)
    doc.recompute()
    doc.save()


main()
