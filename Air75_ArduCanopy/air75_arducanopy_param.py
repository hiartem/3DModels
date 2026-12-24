# -*- coding: utf-8 -*-
"""Parametric redraw of the ArduCanopy for the BetaFPV Air75 II Champion.

Same layout as ArduCanopy_20.STL (see air75_arducanopy.py for the measured
numbers), drawn from primitives so the camera tilt is a parameter:

  * diamond base ring on the four FC posts (25.5 mm whoop pattern);
  * camera cage: lens tube (C03, 10 mm barrel) - four straps - PCB frame;
  * two blade arms from the left/right posts to the frame sides, a stem from
    the front post to the underside of the cage;
  * a thin arc from the rear post to a small block on top of the PCB frame,
    clearing the camera PCB that sticks out behind the frame;
  * in the middle of that arc a split ring for the BetaFPV 5.8G U.FL dipole
    (listed as 50 mm long, 4.9 mm diameter), leaning back by `ant_tilt` from
    the vertical.  The antenna goes through the arc: the ring carries the
    arc round the bore.  The ring's underside rises forward at 45 deg from
    the arc, so it prints unsupported;
  * at every post a half collar round the screw head with a fin along each
    bar, so the arm / stem / arc roots are not a single thin edge.

Drone coordinates: X right, Y forward, Z up, origin at the centre of the hole
pattern, underside at z = 0.  The cage is built in camera coordinates
(X right, Y along the lens axis, Z camera-up, origin on the lens axis at the
middle of the PCB frame), then tilted about X and moved to `cam_at`.

MEASURE marks values not confirmed by a drawing.
Run with FreeCAD (GUI macro or freecadcmd).
"""

import math
import os

import FreeCAD as App
import MeshPart
import Part
from FreeCAD import Vector

DOC_NAME = "Air75_ArduCanopy_param"
OUT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()

P = dict(
    tilt=5.0,             # camera up-tilt, degrees
    # --- base ring (from the source mesh) -----------------------------------
    post_pitch=25.5,
    base_t=1.4,
    bar_w=2.4,
    pad_r=2.57,
    screw_hole=1.6,       # M1.4 clearance
    head_r=1.45,          # screw head / driver; arms and stem start outside it
    # --- camera cage (from the source mesh unless noted) ----------------------
    cam_at=(0.0, 1.6, 11.8),   # frame centre on the lens axis; source at 20 deg: (0, 1.4, 11.4)
    lens_bore=10.1,       # C03 barrel is 10.0
    lens_od=12.4,
    lens_f0=6.5,          # lens tube, along the axis from the frame centre
    lens_f1=12.6,
    pocket_d=12.4,        # clear bore behind the lens tube (source 11.6; opened up for the
                          # C03 lens holder, whose size is not published - MEASURE)
    strap_wall=0.8,
    strap_w=3.6,          # four straps: top, bottom, left, right
    frame_hw=7.0,         # PCB frame outer half width
    frame_up=8.4,         # frame outer above / below the lens axis
    frame_dn=7.6,
    frame_wall=1.0,
    frame_f0=-1.5,        # frame depth along the axis
    frame_f1=1.5,
    frame_plate=1.0,      # front plate of the frame, with the pocket bore through it
    frame_r=1.2,          # outer corner radius
    # --- arms and stem -----------------------------------------------------------
    arm_t=1.4,
    arm_foot_h=3.0,
    arm_lo=-5.0,          # arm attachment on the frame side, relative to the lens axis
    arm_hi=2.5,
    stem_t=1.6,
    stem_foot_h=3.0,
    # --- joints at the posts: half collar round the screw head + a fin along each bar ----
    joint_ri=1.75,        # collar inner radius (driver clearance; screw head ~2.5 dia)
    joint_h=3.0,          # collar / fin height above the underside
    joint_half_angle=75,  # collar spans +-this about the inward direction
    fin_len=6.5,          # fin end, measured from the post along the bar
    fin_t=1.2,
    # --- arc from the rear post to the top of the frame --------------------------------
    arc_w=2.6,            # across (X)
    arc_t=2.0,            # in the arc plane
    arc_bow=15.0,         # degrees between chord and end tangents; larger = more bowed
    arc_in=0.6,           # arc end (centre line): this far into the frame from its rear face
    arc_rise=1.6,         # and this far above the frame top, so the arc clears the camera PCB
    tower_hw=2.2,         # block on the frame top that takes the arc end: half width
    # --- VTX antenna: BetaFPV 5.8G U.FL dipole -------------------------------------
    ant_d=4.9,            # listed body diameter - MEASURE which part of the antenna it is
    ant_fit=0.1,          # ring bore = ant_d + ant_fit; the slit lets it spring
    ant_wall=0.8,
    ant_slit=1.2,         # on the right side (front and rear carry the arc)
    ant_tilt=30.0,        # antenna leans back by this from the vertical (drone frame), degrees
    ant_h=6.0,            # ring length along its axis; the lower part is cut at 45 deg (prints unsupported)
    ant_up=1.0,           # ring middle: this far up the axis from the middle of the arc
    ant_seat=1.0,         # reference antenna: its rigid end this far below the ring
    # --- reference camera ---------------------------------------------------------------
    lens_d=10.0,
)


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, Vector(x0, y0, z0))


def tube_y(r_out, r_in, y0, y1):
    t = Part.makeCylinder(r_out, y1 - y0, Vector(0, y0, 0), Vector(0, 1, 0))
    return t.cut(Part.makeCylinder(r_in, y1 - y0 + 2, Vector(0, y0 - 1, 0), Vector(0, 1, 0)))


def to_drone(shape, p):
    s = shape.copy()
    s.rotate(Vector(0, 0, 0), Vector(1, 0, 0), p["tilt"])
    s.translate(Vector(*p["cam_at"]))
    return s


def pt_drone(p, x, f, w):
    a = math.radians(p["tilt"])
    c = Vector(*p["cam_at"])
    return Vector(c.x + x, c.y + f * math.cos(a) - w * math.sin(a), c.z + f * math.sin(a) + w * math.cos(a))


def quad_blade(pts, t):
    """Planar quadrilateral in a vertical plane, thickened by t."""
    d = pts[2] - pts[0]
    hz = Vector(d.x, d.y, 0).normalize()
    n = Vector(-hz.y, hz.x, 0)
    q = [v - n * (t / 2.0) for v in pts]
    return Part.Face(Part.makePolygon(q + [q[0]])).extrude(n * t)


def build_cage(p):
    """Camera cage in camera coordinates."""
    hw, up, dn, wl = p["frame_hw"], p["frame_up"], p["frame_dn"], p["frame_wall"]
    f0, f1 = p["frame_f0"], p["frame_f1"]
    rp = p["pocket_d"] / 2.0
    # PCB frame: walls plus a front plate with the pocket bore
    outer = box(-hw, hw, f0, f1, -dn, up)
    outer = outer.makeFillet(p["frame_r"], [e for e in outer.Edges if abs(e.tangentAt(e.FirstParameter).y) > 0.99])
    frame = outer.cut(box(-hw + wl, hw - wl, f0 - 1, f1 - p["frame_plate"], -dn + wl, up - wl))
    frame = frame.cut(Part.makeCylinder(rp, f1 - f0 + 2, Vector(0, f0 - 1, 0), Vector(0, 1, 0)))
    # straps: a thin tube with four diagonal windows
    rs = rp + p["strap_wall"]
    straps = tube_y(rs, rp, f1 - 0.3, p["lens_f0"] + 0.3)
    k = p["strap_w"] / 2.0
    L = p["lens_f0"] - f1
    for sx in (-1, 1):
        for sz in (-1, 1):
            straps = straps.cut(box(min(sx * k, sx * 20), max(sx * k, sx * 20), f1 + 0.01, f1 + L - 0.01,
                                    min(sz * k, sz * 20), max(sz * k, sz * 20)))
    # lens tube with a flange where the straps land
    lens = tube_y(p["lens_od"] / 2.0, p["lens_bore"] / 2.0, p["lens_f0"], p["lens_f1"])
    flange = tube_y(rs, p["lens_bore"] / 2.0, p["lens_f0"], p["lens_f0"] + 1.0)
    return frame.fuse(straps).fuse(lens).fuse(flange)


def ant_place(shape, p, m):
    """Antenna coordinates (axis = Z, +Y forward, origin at m, the middle of
    the arc) -> drone coordinates."""
    s = shape.copy()
    s.rotate(Vector(0, 0, 0), Vector(1, 0, 0), p["ant_tilt"])
    s.translate(m)
    return s


def build_antenna(p, m, slope):
    """Split ring on the arc, leaning back; drone coordinates.  m is the
    middle of the arc, slope the arc's direction there (radians)."""
    ri = (p["ant_d"] + p["ant_fit"]) / 2.0
    ro = ri + p["ant_wall"]
    s0, s1 = p["ant_up"] - p["ant_h"] / 2.0, p["ant_up"] + p["ant_h"] / 2.0
    ring = ant_place(Part.makeCylinder(ro, s1 - s0, Vector(0, 0, s0)), p, m)
    # underside: 45 deg, rising forward from where the arc enters the rear wall
    sp = max(s0, -ro * math.tan(slope - math.radians(p["ant_tilt"])))
    v = ant_place(Part.Vertex(Vector(0, -ro, sp)), p, m).Point
    tri = [Vector(-ro - 1, v.y - 20, v.z - 20), Vector(-ro - 1, v.y + 20, v.z + 20), Vector(-ro - 1, v.y + 20, v.z - 20)]
    ring = ring.cut(Part.Face(Part.makePolygon(tri + [tri[0]])).extrude(Vector(2 * ro + 2, 0, 0)))
    ring = ring.cut(ant_place(box(0, ro + 1, -p["ant_slit"] / 2.0, p["ant_slit"] / 2.0, s0 - 1, s1 + 1), p, m))
    return ring, dict(ri=ri, ro=ro, s0=s0, s1=s1, m=m)


def ant_bore(p, info):
    return ant_place(Part.makeCylinder(info["ri"], info["s1"] - info["s0"] + 12, Vector(0, 0, info["s0"] - 6)), p, info["m"])


def build_joint(p, q, others):
    """Half collar round the screw head at post q plus a triangular fin along
    each base bar (towards the posts in `others`)."""
    ri, ro, h = p["joint_ri"], p["pad_r"], p["joint_h"]
    u = Vector(-q.x, -q.y, 0).normalize()
    a0 = math.atan2(u.y, u.x)
    ha = math.radians(p["joint_half_angle"])
    n = 24
    angs = [a0 - ha + 2 * ha * i / n for i in range(n + 1)]
    pts = [q + Vector(ro * math.cos(a), ro * math.sin(a), 0) for a in angs]
    pts += [q + Vector(ri * math.cos(a), ri * math.sin(a), 0) for a in reversed(angs)]
    j = Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(Vector(0, 0, h))
    for o in others:
        d = (o - q).normalize()
        s, e = q + d * (ri + 0.3), q + d * p["fin_len"]
        j = j.fuse(quad_blade([s, s + Vector(0, 0, h), e + Vector(0, 0, p["base_t"] + 0.3), e], p["fin_t"]))
    return j


def build_arc(p, A, B):
    """Circular arc strut in the YZ plane from A (rear post) to B (frame
    top), bowed to the rear; polygonal profile, extruded across X.
    Returns the strut, its middle point and its direction there (radians)."""
    dy, dz = B.y - A.y, B.z - A.z
    L = math.hypot(dy, dz)
    dl = math.radians(p["arc_bow"])
    phi = math.atan2(dz, dy) + dl                  # start tangent
    r = L / (2 * math.sin(dl))
    cy, cz = A.y + r * math.sin(phi), A.z - r * math.cos(phi)
    n = 24
    t = p["arc_t"] / 2.0
    w = p["arc_w"]
    angs = [phi + math.pi / 2 - 2 * dl * i / n for i in range(n + 1)]
    pts = [Vector(-w / 2, cy + (r + t) * math.cos(a), cz + (r + t) * math.sin(a)) for a in angs]
    pts += [Vector(-w / 2, cy + (r - t) * math.cos(a), cz + (r - t) * math.sin(a)) for a in reversed(angs)]
    am = phi + math.pi / 2 - dl
    mid = Vector(0, cy + r * math.cos(am), cz + r * math.sin(am))
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(Vector(w, 0, 0)), mid, phi - dl


def build(p):
    R = p["post_pitch"] / math.sqrt(2)
    posts = [Vector(-R, 0, 0), Vector(R, 0, 0), Vector(0, R, 0), Vector(0, -R, 0)]
    bt = p["base_t"]

    # base ring
    base = None
    order = [posts[0], posts[2], posts[1], posts[3]]
    for i in range(4):
        a, b = order[i], order[(i + 1) % 4]
        d = (b - a).normalize()
        n = Vector(-d.y, d.x, 0) * (p["bar_w"] / 2.0)
        q = [a - n, a + n, b + n, b - n]
        bar = Part.Face(Part.makePolygon(q + [q[0]])).extrude(Vector(0, 0, bt))
        bar = bar.fuse(Part.makeCylinder(p["pad_r"], bt, a))
        base = bar if base is None else base.fuse(bar)

    cage = build_cage(p)
    # block on the frame top for the arc end
    f0, up, th = p["frame_f0"], p["frame_up"], p["tower_hw"]
    cage = cage.fuse(box(-th, th, f0, p["frame_f1"], up - p["frame_wall"], up + p["arc_rise"] + p["arc_t"] * 0.65))
    body = base.fuse(to_drone(cage, p))

    # arms: left / right pad to the frame side walls
    x_att = p["frame_hw"] - 0.5
    for sx in (-1, 1):
        lo = pt_drone(p, sx * x_att, 0, p["arm_lo"])
        hi = pt_drone(p, sx * x_att, 0, p["arm_hi"])
        y = (lo.y + hi.y) / 2.0
        lo.y = hi.y = y
        xf = sx * (R - p["joint_ri"] - 0.3)
        body = body.fuse(quad_blade([Vector(xf, 0, 0), Vector(xf, 0, p["arm_foot_h"]), hi, lo], p["arm_t"]))
    # stem: front pad to the underside of the cage
    rs = p["pocket_d"] / 2.0 + p["strap_wall"] * 0.5
    yf = R - p["joint_ri"] - 0.3
    a1 = pt_drone(p, 0, p["lens_f0"] + 1.5, -rs)
    a0 = pt_drone(p, 0, p["frame_f1"] - 0.5, -rs)
    body = body.fuse(quad_blade([Vector(0, yf, 0), Vector(0, yf, p["stem_foot_h"]), a1, a0], p["stem_t"]))

    # joints: left, right, front (arms / stem) and rear (arc)
    for q in posts:
        body = body.fuse(build_joint(p, q, [o for o in posts if abs(o.dot(q)) < 1e-6]))
    # arc from the rear post to the block on the frame top, the antenna ring in its middle
    A = Vector(0, -R + p["joint_ri"] + p["arc_t"] / 2.0, 0)   # inner face on the collar bore
    B = pt_drone(p, 0, f0 + p["arc_in"], up + p["arc_rise"])
    arc, mid, slope = build_arc(p, A, B)
    arc = arc.cut(box(-5, 5, -R - 5, 0, -5, 0))               # square off the foot at z = 0
    ant, ai = build_antenna(p, mid, slope)
    body = body.fuse(arc).fuse(ant)

    # re-open the bores the blades may have closed, then the screw holes
    a = math.radians(p["tilt"])
    body = body.cut(ant_bore(p, ai))
    axis = Vector(0, math.cos(a), math.sin(a))
    c = Vector(*p["cam_at"])
    body = body.cut(Part.makeCylinder(p["pocket_d"] / 2.0, p["lens_f0"] - p["frame_f0"] + 0.5,
                                      c + axis * (p["frame_f0"] - 0.5), axis))
    body = body.cut(Part.makeCylinder(p["lens_bore"] / 2.0, 12, c + axis * (p["lens_f0"] - 1), axis))
    for q in posts:
        body = body.cut(Part.makeCylinder(p["screw_hole"] / 2.0, bt + 2, q - Vector(0, 0, 1)))
    return body.removeSplitter(), dict(posts=posts, ant=ai, arc=arc)


def build_camera(p):
    """Reference C03: 10 mm barrel, 8.5 mm holder, 11 x 14 PCB, 15 mm deep,
    lens front flush with the lens tube."""
    cam = Part.makeCylinder(p["lens_d"] / 2.0, 6, Vector(0, -6, 0), Vector(0, 1, 0))
    cam = cam.fuse(box(-4.25, 4.25, -13, -6, -4.25, 4.25))
    cam = cam.fuse(box(-5.5, 5.5, -15, -13, -7, 7))
    cam.translate(Vector(0, p["lens_f1"], 0))
    return to_drone(cam, p)


def build_antenna_ref(p, info):
    """Reference antenna, 50 mm."""
    return ant_place(Part.makeCylinder(p["ant_d"] / 2.0, 50, Vector(0, 0, info["s0"] - p["ant_seat"])), p, info["m"])


def main():
    p = P
    if DOC_NAME in App.listDocuments():
        App.closeDocument(DOC_NAME)
    doc = App.newDocument(DOC_NAME)
    body, info = build(p)
    cam = build_camera(p)
    ant = build_antenna_ref(p, info["ant"])
    for name, shp in (("Canopy", body), ("C03", cam), ("VTX_Antenna", ant)):
        o = doc.addObject("Part::Feature", name)
        o.Shape = shp
    doc.recompute()

    print("canopy: valid=%s solids=%d vol=%.1f mm3 (PETG %.2f g, PLA %.2f g) bbox=%s" % (
        body.isValid(), len(body.Solids), body.Volume, body.Volume * 1.27e-3, body.Volume * 1.24e-3, body.BoundBox))
    print("camera vs canopy: %.3f mm3; camera lowest z=%.2f (base top %.1f)" % (
        body.common(cam).Volume, cam.BoundBox.ZMin, p["base_t"]))
    print("antenna vs canopy: %.3f mm3; antenna vs camera: %.3f mm3; antenna top z=%.1f" % (
        body.common(ant).Volume, ant.common(cam).Volume, ant.BoundBox.ZMax))
    print("arc to camera: %.2f mm; antenna to camera: %.2f mm; antenna lowest z=%.2f; ring middle %s" % (
        info["arc"].distToShape(cam)[0], ant.distToShape(cam)[0], ant.BoundBox.ZMin, info["ant"]["m"]))
    print("driver columns: %s" % [round(body.common(Part.makeCylinder(p["head_r"], 40, q + Vector(0, 0, p["base_t"]))).Volume, 3)
                                  for q in info["posts"]])
    tag = "%gdeg" % p["tilt"]
    for sub in ("stl", "step"):
        os.makedirs(os.path.join(OUT_DIR, sub), exist_ok=True)
    m = MeshPart.meshFromShape(Shape=body, LinearDeflection=0.01, AngularDeflection=0.1, Relative=False)
    print("mesh: solid=%s components=%d non-manifold=%s" % (m.isSolid(), len(m.getSeparateComponents()), m.hasNonManifolds()))
    m.write(os.path.join(OUT_DIR, "stl", "Canopy_param_%s.stl" % tag))
    body.exportStep(os.path.join(OUT_DIR, "step", "Canopy_param_%s.step" % tag))
    doc.saveAs(os.path.join(OUT_DIR, DOC_NAME + ".FCStd"))
    return doc


if __name__ == "__main__" or "__file__" in dir():
    main()
