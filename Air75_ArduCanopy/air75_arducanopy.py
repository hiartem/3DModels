# -*- coding: utf-8 -*-
"""ArduCanopy_20 adapted to the BetaFPV Air75 II Champion.

The source mesh (ArduCanopy_20.STL, 20 deg camera tilt) already matches the
Air75 where it matters - measured off the mesh:

  * four holes on the 25.5 mm whoop pattern (18.03 mm from the centre)
  * lens tube bore 10.1 mm, 6 mm long  -> BetaFPV C03 (10 mm barrel)
  * PCB frame 14 x 16 mm outside, about 14 mm behind the lens front

So the mesh is kept as is and only three things change:

  1. screw holes 2.0 -> 1.6 mm, for the Air75's M1.4 self-tapping screws
     (an M1.4 head barely covers a 2.0 hole) - done by moving the hole-wall
     vertices inward, no boolean;
  2. a tiny slotted tube for the VTX whip on the right side of the camera's
     PCB frame, leaning back with the camera;
  3. the part is turned into the drone frame: X right, Y forward, Z up,
     origin at the centre of the hole pattern, underside at z = 0.

Everything stays a mesh: converting the STL to a B-rep solid gives an invalid
shape and broken booleans.  Run with FreeCAD (GUI macro or freecadcmd).  The
source STL is not part of this repo; point SRC at it.
"""

import math
import os

import FreeCAD as App
import Mesh
import MeshPart
import Part
from FreeCAD import Vector

DOC_NAME = "Air75_ArduCanopy"
OUT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
SRC = os.path.expanduser("~/Downloads/ArduCanopy_20.STL")

P = dict(
    src_centre=20.6,      # hole-pattern centre in the STL (x and z)
    src_tilt=20.0,        # camera tilt of the source mesh
    post_pitch=25.5,
    src_hole=2.0,         # hole diameter in the source (measured)
    screw_hole=1.6,       # M1.4 clearance
    # camera cage, measured off the mesh in camera coordinates
    axis_w0=10.154,       # lens axis above the origin, along the camera's "up"
    lens_front=18.1,      # lens-tube front, ahead of the origin along the axis
    frame_x=7.0,          # PCB frame outer half width
    frame_f=5.5,          # PCB frame mid depth, ahead of the origin along the axis
    # tiny VTX antenna tube on the right side of the PCB frame
    antenna=True,
    ant_d=2.0,            # MEASURE: VTX whip over its sleeve
    ant_fit=0.3,
    ant_wall=0.8,
    ant_slot=1.4,         # outward slot, lets the 1.13 mm coax in
    ant_h=7.0,            # along the frame side; the outer side is shorter (45 deg underside)
    ant_w=0.5,            # tube bottom relative to the lens axis, along the camera's "up"
    ant_bite=0.35,        # overlap into the frame wall
    lens_d=10.0,          # reference camera only
)


def to_drone(shape, p):
    """Camera coordinates (X right, Y along the lens axis, Z camera-up) -> drone."""
    shape.rotate(Vector(0, 0, 0), Vector(1, 0, 0), p["src_tilt"])
    return shape


def load_source(p):
    """Source mesh in drone coordinates, screw holes narrowed."""
    m = Mesh.Mesh(SRC)
    c = p["src_centre"]
    mat = App.Matrix()
    mat.move(Vector(-c, 0, -c))
    m.transform(mat)
    rot = App.Matrix()
    rot.rotateX(math.radians(90))            # STL (x, y up, z back) -> (x, y fwd, z up)
    m.transform(rot)
    R = p["post_pitch"] / math.sqrt(2)
    k = p["screw_hole"] / p["src_hole"]
    lim = p["src_hole"] / 2.0 + 0.08
    moved = 0
    for q in ((-R, 0), (R, 0), (0, R), (0, -R)):
        for pt in m.Points:
            dx, dy = pt.x - q[0], pt.y - q[1]
            if dx * dx + dy * dy < lim * lim:
                m.setPoint(pt.Index, Vector(q[0] + dx * k, q[1] + dy * k, pt.z))
                moved += 1
    return m, moved


def build_antenna(p):
    """Slotted tube hugging the right side of the PCB frame, 45 deg underside
    so it prints without support."""
    ab = (p["ant_d"] + p["ant_fit"]) / 2.0
    ao = ab + p["ant_wall"]
    x0 = p["frame_x"] - p["ant_bite"]                 # inner tangent of the tube
    xc = x0 + ao
    f = p["frame_f"]
    w1 = p["axis_w0"] + p["ant_w"]
    h = p["ant_h"]
    tube = Part.makeCylinder(ao, h, Vector(xc, f, w1))
    tube = tube.fuse(Part.makeBox(ao, 2 * ao, h, Vector(x0, f - ao, w1)))   # flat back against the frame
    tube = tube.cut(Part.makeCylinder(ab, h + 2, Vector(xc, f, w1 - 1)))
    tube = tube.cut(Part.makeBox(ao + 1, p["ant_slot"], h + 2, Vector(xc, f - p["ant_slot"] / 2.0, w1 - 1)))
    # 45 deg underside: remove everything below the plane rising outward from the frame
    wedge = [Vector(x0 - 0.01, 0, w1 - 0.01), Vector(x0 + 2 * ao + 1, 0, w1 - 0.01),
             Vector(x0 + 2 * ao + 1, 0, w1 + 2 * ao + 1)]
    wedge = [v + Vector(0, f - ao - 1, 0) for v in wedge]
    cutter = Part.Face(Part.makePolygon(wedge + [wedge[0]])).extrude(Vector(0, 2 * ao + 2, 0))
    tube = tube.cut(cutter).removeSplitter()
    return to_drone(tube, p), (xc, f, w1)


def build(p):
    m, moved = load_source(p)
    info = dict(moved=moved, src_solid=m.isSolid(), src_vol=m.Volume, src_nm=m.hasNonManifolds(),
                src_si=m.hasSelfIntersections(), src_comp=len(m.getSeparateComponents()))
    if p["antenna"]:
        ant, pos = build_antenna(p)
        am = MeshPart.meshFromShape(Shape=ant, LinearDeflection=0.01, AngularDeflection=0.1, Relative=False)
        info.update(ant=ant, ant_vol=ant.Volume, ant_valid=ant.isValid(), overlap=m.intersect(am).Volume)
        # appended as an overlapping shell, not booleaned: the source mesh is not
        # a clean solid, and unite() on it silently drops geometry.  Slicers
        # merge overlapping shells.
        m.addMesh(am)
    return m, info


def build_camera(p):
    """Reference C03 in the source's lens tube: 10 mm barrel, 8.5 mm holder,
    11 x 14 PCB, 15 mm deep, lens front flush with the tube."""
    cam = Part.makeCylinder(p["lens_d"] / 2.0, 6, Vector(0, -6, 0), Vector(0, 1, 0))
    cam = cam.fuse(Part.makeBox(8.5, 7, 8.5, Vector(-4.25, -13, -4.25)))
    cam = cam.fuse(Part.makeBox(11, 2, 14, Vector(-5.5, -15, -7)))
    cam.translate(Vector(0, p["lens_front"], p["axis_w0"]))
    return to_drone(cam, p)


def main():
    p = P
    if DOC_NAME in App.listDocuments():
        App.closeDocument(DOC_NAME)
    doc = App.newDocument(DOC_NAME)
    m, info = build(p)
    cam = build_camera(p)
    o = doc.addObject("Mesh::Feature", "Canopy")
    o.Mesh = m
    c = doc.addObject("Part::Feature", "C03")
    c.Shape = cam
    doc.recompute()

    cm = MeshPart.meshFromShape(Shape=cam, LinearDeflection=0.02, AngularDeflection=0.2, Relative=False)
    print("source: solid=%s components=%d non-manifold=%s self-intersections=%s vol=%.1f mm3, hole vertices moved=%d" % (
        info["src_solid"], info["src_comp"], info["src_nm"], info["src_si"], info["src_vol"], info["moved"]))
    if "ant" in info:
        print("antenna tube: valid=%s vol=%.1f mm3, overlap with canopy=%.2f mm3, bbox=%s" % (
            info["ant_valid"], info["ant_vol"], info["overlap"], info["ant"].BoundBox))
        print("antenna tube vs camera: %.3f mm3" % info["ant"].common(cam).Volume)
    print("canopy: shells=%d vol=%.1f mm3 (PETG %.2f g) bbox=%s" % (
        len(m.getSeparateComponents()), m.Volume, m.Volume * 1.27e-3, m.BoundBox))
    print("camera vs canopy: %.2f mm3; camera lowest z=%.2f, rearmost y=%.2f" % (
        m.intersect(cm).Volume, cam.BoundBox.ZMin, cam.BoundBox.YMin))

    os.makedirs(os.path.join(OUT_DIR, "stl"), exist_ok=True)
    m.write(os.path.join(OUT_DIR, "stl", "Canopy.stl"))
    doc.saveAs(os.path.join(OUT_DIR, DOC_NAME + ".FCStd"))
    return doc


if __name__ == "__main__" or "__file__" in dir():
    main()
