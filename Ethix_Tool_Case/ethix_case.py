"""Ethix Prop Tool (1.5 mm version) - minimal snap-in holder, no lid.

The tool is a four-way cross: two ratcheting 8 mm prop-nut sockets on one
axis and a 1.5 mm hex driver plus a flathead on the other.  The two arm
diameters are measured; the lengths are scaled off the product photo and are
the numbers to re-measure with calipers if the fit is off (see README).

Holder: one cross-shaped plate with a snap saddle on each arm.  Every saddle
is a C-clip whose lips sit `snap` mm inside the arm diameter, so the tool
clicks in and is held on all four arms; the hub stands clear in the middle
for pulling it out.  The bit arms carry on as deep closed-end channels so the
hex and flathead tips sit shielded from the ends and sides while the tool
still drops in from above.  Two countersunk M3 holes let the plate go on a
wall or bench.  Every edge is rounded.  One printed part, no hardware.

Run inside FreeCAD (Macro, or exec from the Python console), or headless:
    freecadcmd ethix_case.py
"""

import math
import os

import FreeCAD as App
import Part
from FreeCAD import Vector, Rotation, Placement

# Fallback for dimension changes that break the fillets of the native model
# (Ethix_Tool_Case.FCStd). Saves its own document so that one is not overwritten.
DOC_NAME = "Ethix_Tool_Case_script"
OUT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()

P = dict(
    # --- tool --------------------------------------------------------------
    tool_d=12.0,        # socket arm outer diameter (measured)
    grip_d=10.0,        # knurled grip diameter on the bit arms (measured)
    sock_half=23.5,     # centre to socket face: 47 mm end to end (measured)
    grip_half=20.5,     # centre to end of the knurled grip on the bit arms (photo split)
    bit_len=16.5,       # exposed bit beyond the grip; grip + bit = 37, 74 mm tip to tip (measured)
    bit_d=3.2,          # bit shank diameter

    # --- holder ----------------------------------------------------------
    plate=2.4,          # plate thickness
    wall=1.2,           # clip wall; 3 lines of 0.4, keeps snap strain ~1 %
    clear=0.25,         # radial clearance of the saddle around the arm
    snap=0.5,           # how far each lip reaches inside the arm diameter
    clip_len=8.0,       # length of each saddle along the arm
    lift=1.2,           # saddle floor above the plate: room for the mouth and foot fillets
    end_margin=2.5,     # plate beyond the clips and covers, along the arm
    cover_clear=1.5,    # bit cover: gap each side of the shank
    cover_wall=1.4,
    cover_above=2.5,    # cover wall height above the top of the bit
    screw_d=3.4,        # M3 clearance, countersunk
    screw_head=6.0,     # DIN 965 flat head
    screw_gap=0.5,      # countersink edge to the clip foot fillet
    round_r=0.5,        # fillet on every edge; must stay under wall / 2
    plate_r=2.0,        # corner radius of the plate arms, convex and concave
    plate_margin=0.8,   # plate reaches this far beyond the clip sides, keeps fillets apart

    export_stl=True,
    export_step=True,
)


def derive(p):
    d = dict(p)
    d["R"] = p["tool_d"] / 2.0 + p["clear"]             # socket saddle radius
    d["Rg"] = p["grip_d"] / 2.0 + p["clear"]            # grip saddle radius
    d["zc"] = p["plate"] + max(d["R"], d["Rg"]) + p["lift"]   # arm axis height
    d["half_open"] = p["tool_d"] / 2.0 - p["snap"]
    d["half_open_g"] = p["grip_d"] / 2.0 - p["snap"]
    d["z_lip"] = d["zc"] + math.sqrt(d["R"] ** 2 - d["half_open"] ** 2)
    d["z_lip_g"] = d["zc"] + math.sqrt(d["Rg"] ** 2 - d["half_open_g"] ** 2)
    d["saddle_w"] = 2 * (d["R"] + p["wall"])            # socket clip width
    d["saddle_wg"] = 2 * (d["Rg"] + p["wall"])          # grip clip width
    d["plate_wx"] = d["saddle_w"] + 2 * p["plate_margin"]
    d["plate_wy"] = d["saddle_wg"] + 2 * p["plate_margin"]
    # clip centres: socket arms near the socket face, bit arms on the grip
    d["clip_x"] = p["sock_half"] - p["clip_len"] / 2.0 - 3.0
    d["clip_y"] = p["grip_half"] - p["clip_len"] / 2.0 - 1.0
    d["plate_lx"] = d["clip_x"] + p["clip_len"] / 2.0 + p["end_margin"]
    # screws on the socket axis, heads flush, just inboard of the socket clips
    d["screw_x"] = (d["clip_x"] - p["clip_len"] / 2.0 - p["round_r"]
                    - p["screw_gap"] - p["screw_head"] / 2.0)
    d["cov_in"] = p["bit_d"] + 2 * p["cover_clear"]            # channel width
    d["cov_out"] = d["cov_in"] + 2 * p["cover_wall"]
    d["cov_h"] = d["zc"] + p["bit_d"] / 2.0 + p["cover_above"]
    d["cov_y0"] = p["grip_half"] + p["cover_clear"]                # starts past the grip
    # channel end is a full semicircle centred on the bit tip: arc centres sit
    # exactly tip to tip (74 mm), the inside end is half a channel width past
    d["cov_tip"] = p["grip_half"] + p["bit_len"] + d["cov_in"] / 2.0
    d["cov_end"] = d["cov_tip"] + p["cover_wall"]                  # outside end
    d["plate_ly"] = d["cov_y0"]                                    # plate ends where the cover starts
    d["height"] = max(d["z_lip"], d["cov_h"])
    # cantilever strain at full snap, PLA breaks ~2 %, PETG ~4 %
    L = d["z_lip"] - p["plate"]
    d["strain"] = 1.5 * p["wall"] * p["snap"] / L ** 2
    return d


def cyl(r, h, x=0.0, y=0.0, z=0.0, axis=Vector(0, 0, 1)):
    return Part.makeCylinder(r, h, Vector(x, y, z), axis)


def box(sx, sy, sz, x=0.0, y=0.0, z=0.0):
    return Part.makeBox(sx, sy, sz, Vector(x, y, z))


def slot(w, half, h, along_x, z=0.0):
    """Stadium along X (or Y), total length 2*half, full round ends."""
    r = w / 2.0
    if along_x:
        s = box(2 * (half - r), w, h, -(half - r), -r, z)
        s = s.fuse([cyl(r, h, -(half - r), 0, z), cyl(r, h, half - r, 0, z)])
    else:
        s = box(w, 2 * (half - r), h, -r, -(half - r), z)
        s = s.fuse([cyl(r, h, 0, -(half - r), z), cyl(r, h, 0, half - r, z)])
    return s


def vertical_edges(shape):
    out = []
    for e in shape.Edges:
        t = e.valueAt(e.LastParameter) - e.valueAt(e.FirstParameter)
        if e.Length > 1e-6 and abs(t.z) > 0.999 * t.Length:
            out.append(e)
    return out


def rrect(sx, sy, h, r, z=0.0):
    """Rounded rectangle centred on the origin, vertical corners radius r."""
    b = box(sx, sy, h, -sx / 2.0, -sy / 2.0, z)
    return b.makeFillet(r, vertical_edges(b))


def _mid(e):
    return e.valueAt(e.FirstParameter + 0.5 * (e.LastParameter - e.FirstParameter))


def nontangent_edges(shape, minang=0.05):
    """Edges between two faces that actually meet at an angle."""
    out = []
    for e in shape.Edges:
        fs = shape.ancestorsOfType(e, Part.Face)
        if len(fs) != 2:
            continue
        m = _mid(e)
        n = []
        for f in fs:
            u, v = f.Surface.parameter(m)
            n.append(f.normalAt(u, v))
        if n[0].getAngle(n[1]) > minang:
            out.append(e)
    return out


def _is_convex(shape, e):
    """Step off the edge midpoint along n1 - n2: that leaves the solid at a
    convex edge and enters the material at a concave one (the sum n1 + n2
    leaves the solid in both cases, so it cannot tell them apart)."""
    fs = shape.ancestorsOfType(e, Part.Face)
    m = _mid(e)
    ns = []
    for f in fs:
        u, v = f.Surface.parameter(m)
        ns.append(f.normalAt(u, v))          # already outward, orientation applied
    dv = ns[0] - ns[1]
    if dv.Length < 1e-6:
        return True
    return not shape.isInside(m + dv * (0.05 / dv.Length), 1e-6, True)


def _try_fillet(shape, edges, radii, label=""):
    for rr in radii:
        print("  fillet %s r%.2f (%d edges)" % (label, rr, len(edges)), flush=True)
        try:
            f = shape.makeFillet(rr, edges)
        except Exception:
            continue
        if f.isValid():
            return f, rr
    return None, None


def round_all(shape, r, plate, screw_x):
    """Fillet every non-tangent edge in stages the kernel accepts: vertical
    corners, then walls and lips, then the underside, then the plate top.
    Each stage is picked from the current shape; a stage that fails is split
    into its convex and concave edges and retried; what still fails is
    skipped and reported."""
    def is_vert(e):
        t = e.valueAt(e.LastParameter) - e.valueAt(e.FirstParameter)
        return e.Length > 1e-6 and abs(t.z) > 0.999 * t.Length

    def is_mouth(e):
        # saddle bore meeting a clip end face: the arcs the tool slides past
        fs = cur.ancestorsOfType(e, Part.Face)
        kinds = sorted(type(f.Surface).__name__ for f in fs)
        if kinds != ["Cylinder", "Plane"] or e.Length < 2 or is_vert(e):
            return False
        pl = [f for f in fs if type(f.Surface).__name__ == "Plane"][0]
        return abs(pl.Surface.Axis.z) < 0.01 and _mid(e).z < plate + 10

    def on_plate_top(e):
        return abs(_mid(e).z - plate) < 0.01

    def at_screw(e):
        return abs(_mid(e).y) < 3.5 and abs(abs(_mid(e).x) - screw_x) < 3.5

    stages = [
        # plate outline first, while the side faces are still plain
        ("perimeter", lambda e: on_plate_top(e) and not at_screw(e) and _is_convex(cur, e)),
        ("mouths", is_mouth),
        ("vertical", is_vert),
        ("walls", lambda e: not is_vert(e) and _mid(e).z > plate + 0.5),
        ("bottom", lambda e: _mid(e).z < 0.01),
        ("countersinks", lambda e: on_plate_top(e) and at_screw(e)),
        # concave feet last: they blend into every fillet above them
        ("feet", lambda e: on_plate_top(e) and not at_screw(e) and not _is_convex(cur, e)),
    ]
    radii = (r, 0.8 * r, 0.6 * r)
    cur = shape
    done, failed = [], []
    for name, pick in stages:
        es = [e for e in nontangent_edges(cur) if pick(e)]
        if not es:
            continue
        f, rr = _try_fillet(cur, es, radii, name)
        if f is not None:
            cur = f
            done.append("%s r%.2f (%d edges)" % (name, rr, len(es)))
            continue
        for sub, flag in (("convex", True), ("concave", False)):
            es = [e for e in nontangent_edges(cur) if pick(e) and _is_convex(cur, e) == flag]
            if not es:
                continue
            f, rr = _try_fillet(cur, es, radii, name + " " + sub)
            if f is not None:
                cur = f
                done.append("%s %s r%.2f (%d edges)" % (name, sub, rr, len(es)))
            else:
                failed.append("%s %s (%d edges)" % (name, sub, len(es)))
    return cur, done, failed


def clip_block(d, length, R, half_open, z_lip):
    """One saddle, arm axis along X through x = 0: plain C-section; corner
    rounding and the lead-in are the edge rounding applied after fusion."""
    p = d
    w = 2 * (R + p["wall"])
    blk = box(length, w, z_lip - p["plate"], -length / 2.0, -w / 2.0, p["plate"])
    bore = cyl(R, length + 2, -length / 2.0 - 1, 0, d["zc"], Vector(1, 0, 0))
    return blk.cut(bore)


def bit_cover(d):
    """Closed-end U channel along +Y for one bit with its own floor, starting
    just past the end of the knurled grip; mirrored for the other bit."""
    p = d
    ro, ri = d["cov_out"] / 2.0, d["cov_in"] / 2.0
    y0 = d["cov_y0"] - 1.0                              # overlap into the plate
    outer = box(d["cov_out"], d["cov_end"] - ro - y0, d["cov_h"], -ro, y0, 0)
    outer = outer.fuse(cyl(ro, d["cov_h"], 0, d["cov_end"] - ro, 0))
    inner = box(d["cov_in"], d["cov_tip"] - ri - y0 + 1, d["cov_h"], -ri, y0 - 1, p["plate"])
    inner = inner.fuse(cyl(ri, d["cov_h"], 0, d["cov_tip"] - ri, p["plate"]))
    return outer.cut(inner)


def build_holder(d):
    p = d
    plate = rrect(2 * d["plate_lx"], d["plate_wx"], p["plate"], p["plate_r"]).fuse(
        rrect(d["plate_wy"], 2 * d["plate_ly"], p["plate"], p["plate_r"]))
    # concave corner fills so the cross outline has no sharp inside corners
    r, ax, ay = p["plate_r"], d["plate_wy"] / 2.0, d["plate_wx"] / 2.0
    fills = []
    for sx in (1, -1):
        for sy in (1, -1):
            bx = box(r, r, p["plate"], min(sx * ax, sx * (ax + r)), min(sy * ay, sy * (ay + r)), 0)
            fills.append(bx.cut(cyl(r, p["plate"], sx * (ax + r), sy * (ay + r), 0)))
    plate = plate.fuse(fills).removeSplitter()
    parts = [plate]
    clip = clip_block(d, p["clip_len"], d["R"], d["half_open"], d["z_lip"])
    for sx in (1, -1):
        c = clip.copy()
        c.translate(Vector(sx * d["clip_x"], 0, 0))
        parts.append(c)
    clip = clip_block(d, p["clip_len"], d["Rg"], d["half_open_g"], d["z_lip_g"])
    for sy in (1, -1):
        c = clip.copy()
        c.rotate(Vector(0, 0, 0), Vector(0, 0, 1), 90)
        c.translate(Vector(0, sy * d["clip_y"], 0))
        parts.append(c)
    cover = bit_cover(d)
    for sy in (1, -1):
        c = cover.copy()
        if sy < 0:
            c.rotate(Vector(0, 0, 0), Vector(0, 0, 1), 180)
        parts.append(c)
    body = parts[0].fuse(parts[1:])
    # countersunk M3 holes on the socket axis, under the arms
    for sx in (1, -1):
        x = sx * d["screw_x"]
        body = body.cut(cyl(p["screw_d"] / 2.0, p["plate"] + 2, x, 0, -1))
        cone = Part.makeCone(p["screw_d"] / 2.0, p["screw_head"] / 2.0,
                             (p["screw_head"] - p["screw_d"]) / 2.0,
                             Vector(x, 0, p["plate"] - (p["screw_head"] - p["screw_d"]) / 2.0))
        body = body.cut(cone)
    body = body.removeSplitter()
    if p["round_r"] > 0:
        body, done, failed = round_all(body, p["round_r"], p["plate"], d["screw_x"])
        print("fillets done: " + ", ".join(done))
        if failed:
            print("fillets FAILED: " + ", ".join(failed))
    return body


def build_tool(d):
    """Reference body of the tool for the assembly view (not exported)."""
    r = d["tool_d"] / 2.0
    zc = d["zc"]
    g, b = d["grip_half"], d["bit_len"]
    t = cyl(r, 2 * d["sock_half"], -d["sock_half"], 0, zc, Vector(1, 0, 0))
    t = t.fuse(cyl(d["grip_d"] / 2.0, 2 * g, 0, -g, zc, Vector(0, 1, 0)))
    rb = d["bit_d"] / 2.0
    t = t.fuse([cyl(rb, b, 0, g, zc, Vector(0, 1, 0)),
                cyl(rb, b, 0, -g - b, zc, Vector(0, 1, 0))])
    t = t.cut([cyl(4.6, 9.0, d["sock_half"] - 9.0, 0, zc, Vector(1, 0, 0)),
               cyl(4.6, 9.0, -d["sock_half"], 0, zc, Vector(1, 0, 0))])
    return t


LAYOUT = {                      # name: (colour, export rotation about X)
    "Holder": ((0.20, 0.20, 0.22), 0),
}


def export(doc, shape, name):
    pr = shape.copy()
    ang = LAYOUT[name][1]
    if ang:
        pr.rotate(Vector(0, 0, 0), Vector(1, 0, 0), ang)
    bb = pr.BoundBox
    pr.translate(Vector(-bb.XMin, -bb.YMin, -bb.ZMin))
    if P["export_step"]:
        tmp = doc.addObject("Part::Feature", "_x_" + name)
        tmp.Shape = pr
        doc.recompute()
        Part.export([tmp], os.path.join(OUT_DIR, name + ".step"))
        doc.removeObject(tmp.Name)
    if P["export_stl"]:
        try:
            import MeshPart
        except ImportError:
            return
        mesh = MeshPart.meshFromShape(Shape=pr, LinearDeflection=0.05,
                                      AngularDeflection=0.3, Relative=False)
        mesh.write(os.path.join(OUT_DIR, name + ".stl"))


def main():
    d = derive(P)
    doc = App.getDocument(DOC_NAME) if DOC_NAME in App.listDocuments() \
        else App.newDocument(DOC_NAME)
    for obj in list(doc.Objects):
        doc.removeObject(obj.Name)

    parts = {"Holder": build_holder(d)}
    for name, shape in parts.items():
        o = doc.addObject("Part::Feature", name)
        o.Shape = shape
        o.Visibility = True          # headless saves default to hidden otherwise
    tool = doc.addObject("Part::Feature", "ToolRef")
    tool.Shape = build_tool(d)
    tool.Visibility = True
    doc.recompute()

    if App.GuiUp:
        import FreeCADGui
        for name, (col, _) in LAYOUT.items():
            doc.getObject(name).ViewObject.ShapeColor = col
        tool.ViewObject.ShapeColor = (0.75, 0.75, 0.78)
        tool.ViewObject.Transparency = 50
        FreeCADGui.ActiveDocument.ActiveView.viewIsometric()
        FreeCADGui.SendMsgToActiveView("ViewFit")

    App.setActiveDocument(DOC_NAME)
    doc.saveAs(os.path.join(OUT_DIR, DOC_NAME + ".FCStd"))
    for name, shape in parts.items():
        export(doc, shape, name)
    doc.recompute()
    doc.save()

    h = parts["Holder"]
    bb = h.BoundBox
    print("Holder %.1f x %.1f x %.1f mm  valid=%s  vol=%.0f mm3"
          % (bb.XLength, bb.YLength, bb.ZLength, h.isValid(), h.Volume))
    print("socket saddle R %.2f, opening %.1f (arm %.1f), lips at z %.1f"
          % (d["R"], 2 * d["half_open"], P["tool_d"], d["z_lip"]))
    print("grip saddle   R %.2f, opening %.1f (arm %.1f), lips at z %.1f"
          % (d["Rg"], 2 * d["half_open_g"], P["grip_d"], d["z_lip_g"]))
    tip = P["grip_half"] + P["bit_len"]
    print("bit cover %.1f wide inside, %.1f tall; end arc centres %.1f apart (tip to tip %.1f), "
          "inside end at +-%.1f, outside +-%.1f"
          % (d["cov_in"], d["cov_h"], 2 * (d["cov_tip"] - d["cov_in"] / 2.0), 2 * tip,
             d["cov_tip"], d["cov_end"]))
    print("clips: socket arms at x +-%.1f..%.1f, grip arms at y +-%.1f..%.1f, screws at x +-%.1f"
          % (d["clip_x"] - P["clip_len"] / 2, d["clip_x"] + P["clip_len"] / 2,
             d["clip_y"] - P["clip_len"] / 2, d["clip_y"] + P["clip_len"] / 2, d["screw_x"]))
    print("clip strain at full snap %.2f %% (PLA ok < ~1.5, PETG < ~3)" % (100 * d["strain"]))
    inter = h.common(tool.Shape)
    print("holder/tool interference %.3f mm3 (expect 0)" % inter.Volume)


main()
