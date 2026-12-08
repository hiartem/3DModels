"""BetaFPV Air75 II case - copy of the FPV whoop case sold as
"For BETAFPV Case Air65 II / Air75 II / Meteor75 Pro II ... VIFLY WhoopStor 3
HexaCharger" (AliExpress 1005013183744007).

Geometry taken from the listing's seven product photos.  Plan dimensions were
scaled off the quatrefoil drone cradle, whose outer profile is the drone's own
100 x 100 mm footprint: case exterior ~190 x 132 mm.

Shell: rounded blue clamshell, drafted base, two M2 bolt pivots at the back,
a strap latch on two pins at the front centre and a bead-and-groove charger
cable door to its right.
The back joint is two M2 bolt pivots rather than a piano hinge.
No carry handle - the real case has none.

Base:  quatrefoil drone bay - four duct wells sunk into the floor with a
       separate ring fence around them - plus a charger bay with a frame.
Lid:   a "Parts / Tools" compartment closed by a sliding door, and a sprung
       battery clamp.

Drone specs (fpvua.com): 100 x 100 mm footprint, 75 mm motor-to-motor
diagonal, 1.6" Gemfan 1614 props, Air II canopy, 1S BT2.0 LAVA II packs.
Overall drone height is not published; drone_h below is the one number to
re-measure and retype.

Printed parts: Base, Lid, CradleRing, ChargerFrame, PartsCover, BatteryClamp,
Latch, CableDoor.  Hardware: 2 x M2 x 25 bolt + nut for the hinge, two 3 mm latch pins.

Run inside FreeCAD (Macro, or exec from the Python console) to rebuild.
"""

import math
import os

import FreeCAD as App
import Part
from FreeCAD import Vector

DOC_NAME = "BetaFPV_Air75_Case"
OUT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()

# FreeCAD may run sandboxed (flatpak), where the host font paths are invisible;
# the first readable candidate wins.
FONTS = (
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/liberation-fonts/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
)

P = dict(
    # --- drone envelope ---------------------------------------------------
    drone_h=40.0,             # frame + Air II canopy; antenna lies flat
    duct_r=23.5,              # duct outer radius: 26.5 + 23.5 = 50 -> 100 mm
    duct_p=26.5,              # duct centre offset, 75 mm diagonal / 2 / sqrt2
    duct_well=6.0,            # ducts sink into the bay floor, keeping the case low
    well_floor=2.5,           # material under the wells - the outside bottom is solid
    core_r=39.0,              # central lobe of the quatrefoil
    waist_r=8.0,              # concave blend between the lobes

    # --- cradle ring ------------------------------------------------------
    ring_wall=3.0,
    ring_h=14.0,
    ring_tab=6.0,

    # --- shell ------------------------------------------------------------
    wall=3.5,
    floor=3.5,
    corner_r=18.0,
    lid_d=20.0,
    bottom_cham=5.0,
    top_fil=6.0,
    div=4.0,

    # --- bays -------------------------------------------------------------
    bay_x=113.0,
    col_x=62.0,               # VIFLY WhoopStor 3 / HexaCharger bay
    in_y=125.0,

    # --- charger frame ----------------------------------------------------
    # Fills the bay, with a window sized to the charger - a frame smaller than
    # the bay just leaves the floor showing round it.  Sized for the BETAFPV
    # HexaCharger (and Pro), measured: a 106 x 56 x 23 mm body on four
    # 8.8 mm dia legs 2.4 mm tall.  The body rests on four corner pads taller
    # than the legs, which hang in holes through them, so the charger stands
    # with an air gap under it.  Vent channels run up the window walls from
    # that gap to the top.  The window is clear of the body; crush ribs on
    # its walls bite into it, so the fit does not hang on the print's or the
    # charger's tolerance.  Nothing can hold it down from above - its six
    # battery ports face up - so it is the grip of the ribs that keeps it in.
    # The frame has no pegs; it is glued to the bay floor.
    chg_x=56.0,               # HexaCharger body
    chg_y=106.0,
    chg_z=23.0,
    chg_leg_h=2.4,
    chg_leg_d=8.8,
    chg_leg_in=3.0,           # each leg's edge in from both sides of the body
    cf_h=30.0,                # wall height above the floor
    cf_pad_h=5.0,             # the body rests on these; air gap under it
    cf_pad_rim=2.5,           # pad material round the leg hole
    cf_leg_clr=0.2,           # leg hole, a side
    cf_vent_w=6.0,            # vent channels up the window walls
    cf_vent_side=1.0,         # depth into the 2.2 mm long walls
    cf_vent_end=3.0,          # depth into the 8.7 mm end walls
    cf_win_clr=0.3,           # window wall to the body, a side
    cf_win_r=1.0,             # window corner radius - small, the body is square
    cf_rib_r=0.8,             # crush ribs: half-rounds standing off the walls
    cf_rib_bite=0.25,         # how far each rib reaches into the body
    cf_clr=0.5,               # to the bay walls

    # --- back hinge: two M2 bolt pivots -----------------------------------
    # Simpler than a piano hinge - no long rod, just an M2 bolt and nut per
    # station, each in double shear between two base lugs.
    hinge_at=45.0,            # +/- x from the centreline
    lug_r=4.0,                # Ø8 tab around an M2 bolt
    # Wide tabs: the lid's side play at the latch is the running clearance
    # divided by the tab width, so width is what makes the lid sit firmly.
    # Stack = 12 + 2 x 6 + 2 x 0.3 = 24.6, which an M2 x 25 bolt just spans.
    lug_t_base=6.0,
    lug_t_lid=12.0,
    lug_gap=0.3,
    lug_clr=0.4,
    bolt_d=2.2,               # M2 clearance
    nut_af=4.2,               # M2 nut across flats + fit
    nut_t=1.8,
    web=4.0,                   # = lug_r, so the neck is tangent to the tab

    # --- strap latch ------------------------------------------------------
    pin_d=3.2,                # 3 mm pin through the latch ears
    hook_clr=0.25,            # cradle clearance on the pin
    hook_wall=1.6,            # material around the cradle
    hook_mouth=2.6,           # narrower than the 3 mm pin, so it snaps on
    hook_mouth_ang=20.0,      # mouth opens inboard, tilted up off horizontal
    hook_top=1.6,             # material kept above the pin centre; strap tension
                              # bears on the LOWER arc, so the rest is dead weight
    latch_w=28.0,
    latch_t=3.0,
    ear_t=4.5,
    ear_proj=11.0,
    ear_gap=1.0,
    pivot_y=-7.0,
    pivot_dz=8.0,             # pin heights above / below the seam
    strap_bow=5.0,
    # thumb lever: full strap width, a shallow sweep rather than a big hook
    latch_lever=2.25,         # how far the S swings out as it falls
    latch_lever_drop=4.5,     # how far it hangs below the clip
    latch_lever_t_root=2.0,   # tapers root to tip, which reads far better
    latch_lever_t_tip=1.2,
    latch_lever_root=1.2,     # overlap into the strap

    # --- lid: parts compartment -------------------------------------------
    pc_x=48.0,
    pc_y=115.0,
    pc_wall=3.0,
    pc_inset=4.0,
    # The cover is a sliding door.  Its edges are chamfered into a dovetail
    # that runs in matching undercuts in the two end walls; those walls carry
    # on inboard as rail arms, so the door is still fully captured when open.
    # It slides toward the middle of the lid, over the cut-down inboard wall.
    cover_t=3.0,
    cover_clr=0.3,
    # Across the rails the door is fitted to the print, not to the CAD: at
    # 0.3 a side it rattled, so it is 0.8 mm wider overall.  Nominally that
    # is 0.1 mm a side of interference with the slot - door-only, the lid and
    # its rails are unchanged.
    cover_clr_y=-0.1,
    cover_rail=1.4,           # dovetail undercut; leaves 1.6 mm of a 3 mm wall
    cover_lift=0.2,           # play between the door and the wall it rides over
    cover_det_r=1.0,          # detent ridge on that wall, clicks into the door
    cover_det_h=0.6,          # how far the ridge stands proud
    cover_det_len=30.0,
    cover_det_in=4.0,         # open-position groove, in from the leading edge
    engrave="Parts / Tools",
    engrave_h=9.0,
    engrave_z=0.6,

    # --- insert mounting --------------------------------------------------
    # Inserts locate on short pegs dropped into blind holes in the shell: the
    # battery clamp into the lid ceiling, the charger frame into the base floor.
    peg_d=4.0,
    peg_len=1.8,
    peg_depth=2.0,            # leaves 1.5 mm of a 3.5 mm shell behind the hole

    # --- battery clamp ----------------------------------------------------
    # 1S BT2.0 whoop packs measure 6.0-6.5 mm across the faces, so each slot
    # is a sprung jaw rather than a fixed slot: the nominal opening sits under
    # the thinnest pack, and the finger takes up the rest of the range.
    bat_t_min=6.0,
    bat_t_max=6.5,
    bat_len=60.0,             # pack length; it overhangs the jaws to be grabbed
    bat_w=20.0,               # pack width = how deep it sits in the jaws
    bc_n=4,
    bc_gap=5.6,               # between the noses: 0.4 mm preload at 6.0, 0.9 at 6.5
    bc_blade_t=1.8,           # every slot wall is a leaf spring, both sides flex
    bc_nose_r=1.5,            # rolled tip - the pack rides on the round nose, so
                              # the blade works as a true tip-loaded spring and
                              # the roots stay clear of the pack
    bc_blade_w=8.0,
    bc_blade_n=2,             # two narrow pads, not one stiff full-depth plate
    bc_relief=1.6,            # room outboard of each blade to flex into
    bc_root_r=1.0,            # curl at the blade root, as on the moulded holder
    bc_jaw_h=15.0,            # cantilever length
    bc_depth=50.0,
    bc_base=3.0,
    bc_at=(118.0, 90.0),      # x start, y centre - over the charger bay

    # --- charger cable door -----------------------------------------------
    # The door's edges carry a convex half-round bead; the opening carries the
    # matching concave groove.  The bead sits in the groove, so the door cannot
    # move in or out of the wall at all - it can only slide up the side grooves,
    # which the closed lid blocks.  Slides in from the rim, no force needed.
    door_w=38.0,
    door_h_frac=2.0 / 3.0,    # of the base wall height, measured down from the rim
    door_groove_r=1.0,        # groove radius in the wall
    door_clr=0.2,             # bead radius = groove radius - clearance
    # Across its width the door is fitted to the print, not to the CAD: it is
    # 1 mm wider overall than door_clr gives, nominally 0.3 mm a side into the
    # flat (bead tips 0.1 mm a side over the groove) - door-only, the opening
    # in the base is unchanged.
    door_clr_x=-0.3,
    door_off=50.0,            # right of the latch, where the charger bay is

    # --- base/lid register lip --------------------------------------------
    lip_h=2.5,
    lip_t=1.6,
    lip_clr=0.35,
    lip_run=70.0,

    export_stl=True,
    export_step=True,
)


# ------------------------------------------------------------------ helpers --

def _edges_in_plane(shape, axis, value, tol=1e-6):
    idx = {"x": 0, "y": 1, "z": 2}[axis]
    out = []
    for e in shape.Edges:
        lo = (e.BoundBox.XMin, e.BoundBox.YMin, e.BoundBox.ZMin)[idx]
        hi = (e.BoundBox.XMax, e.BoundBox.YMax, e.BoundBox.ZMax)[idx]
        if abs(lo - value) < tol and abs(hi - value) < tol:
            out.append(e)
    return out


def _vertical_edges(shape):
    out = []
    for e in shape.Edges:
        if len(e.Vertexes) != 2:
            continue
        a, b = e.Vertexes[0].Point, e.Vertexes[1].Point
        if abs(a.x - b.x) < 1e-7 and abs(a.y - b.y) < 1e-7:
            out.append(e)
    return out


def box(sx, sy, sz, px=0.0, py=0.0, pz=0.0):
    s = Part.makeBox(sx, sy, sz)
    s.translate(Vector(px, py, pz))
    return s


def rbox(sx, sy, sz, r, px=0.0, py=0.0, pz=0.0):
    s = Part.makeBox(sx, sy, sz)
    if r > 1e-6:
        s = s.makeFillet(r, _vertical_edges(s))
    s.translate(Vector(px, py, pz))
    return s


def prism_yz(pts, x0, dx):
    vs = [Vector(x0, y, z) for (y, z) in pts]
    vs.append(vs[0])
    return Part.Face(Part.Wire(Part.makePolygon(vs))).extrude(Vector(dx, 0, 0))


def edge_blend(shape, z, size, fillet=False):
    edges = _edges_in_plane(shape, "z", z)
    if not edges:
        return shape
    try:
        out = shape.makeFillet(size, edges) if fillet else shape.makeChamfer(size, edges)
    except Exception:
        return shape
    # OCC can hand back a null or broken shape without raising
    if out.isNull() or not out.isValid() or out.Volume < 1e-6:
        return shape
    return out


def fuse_all(shapes):
    out = shapes[0]
    for s in shapes[1:]:
        out = out.fuse(s)
    return out


def quatrefoil(core_r, lobe_r, p, h, blend, cx, cy, z0):
    """Four-lobed whoop outline: a central disc with a duct disc at each
    corner.  The only vertical edges of the fused solid are the eight concave
    seams, so blending them all gives the waisted clover profile."""
    solids = [Part.makeCylinder(core_r, h, Vector(cx, cy, z0))]
    for sx in (-1, 1):
        for sy in (-1, 1):
            solids.append(Part.makeCylinder(lobe_r, h,
                                            Vector(cx + sx * p, cy + sy * p, z0)))
    shape = fuse_all(solids).removeSplitter()
    if blend > 1e-6:
        try:
            shape = shape.makeFillet(blend, _vertical_edges(shape))
        except Exception:
            pass
    return shape


def _faces_from_wires(wires):
    """Group a glyph's contours into outer/holes - makeWireString does not
    guarantee outer-first ordering, and some glyphs have two outer contours."""
    wires = sorted(wires, key=lambda w: w.BoundBox.XLength * w.BoundBox.YLength,
                   reverse=True)
    groups = []
    for w in wires:
        wb = w.BoundBox
        for grp in groups:
            ob = grp[0].BoundBox
            if (ob.XMin <= wb.XMin and ob.XMax >= wb.XMax
                    and ob.YMin <= wb.YMin and ob.YMax >= wb.YMax):
                grp.append(w)
                break
        else:
            groups.append([w])
    faces = []
    for grp in groups:
        try:
            faces.append(Part.Face(grp))
        except Exception:
            pass
    return faces


def text_solid(txt, size, depth):
    """Extruded outline of txt as a compound; None if no font is readable."""
    chars = None
    for font in FONTS:   # makeWireString(text, fontdir, fontfile, height, track)
        try:
            chars = Part.makeWireString(txt, os.path.dirname(font) + os.sep,
                                        os.path.basename(font), size, 0)
            break
        except Exception:
            continue
    if chars is None:
        return None
    solids = []
    for ch in chars:
        for face in _faces_from_wires([w for w in ch if w.isClosed()]):
            solids.append(face.extrude(Vector(0, 0, depth)))
    return Part.makeCompound(solids) if solids else None


def derive(p):
    d = dict(p)
    # The wells are deeper than the shell floor, so the bay floor is built up
    # into a plateau and the wells are sunk into that - nothing breaks through.
    d["bay_floor"] = p["well_floor"] + p["duct_well"]
    d["plinth"] = max(d["bay_floor"] - p["floor"], 0.0)
    d["base_d"] = p["well_floor"] + p["drone_h"] + 2.0 - p["floor"]
    d["in_x"] = p["bay_x"] + p["div"] + p["col_x"]
    d["ex_x"] = d["in_x"] + 2 * p["wall"]
    d["ex_y"] = p["in_y"] + 2 * p["wall"]
    d["base_h"] = p["floor"] + d["base_d"]
    d["lid_h"] = p["floor"] + p["lid_d"]
    d["seam"] = d["base_h"]
    d["door_h"] = p["door_h_frac"] * d["base_h"]
    d["cf_win_x"] = p["chg_x"] + 2 * p["cf_win_clr"]
    d["cf_win_y"] = p["chg_y"] + 2 * p["cf_win_clr"]
    assert p["cf_pad_h"] > p["chg_leg_h"], "legs must hang clear in the pads"
    d["cx"] = d["ex_x"] / 2.0
    d["bay_cx"] = p["wall"] + p["bay_x"] / 2.0
    d["bay_cy"] = p["wall"] + p["in_y"] / 2.0
    d["col_x0"] = p["wall"] + p["bay_x"] + p["div"]
    # Sit the axis far enough out that the lug circles never reach the shell's
    # back corners - then no relief cut is needed, and there are no notch end
    # slivers on the rim.
    d["hub_y"] = d["ex_y"] + p["lug_r"] + p["lug_clr"]
    d["pc_x0"] = p["wall"] + p["pc_inset"]
    d["pc_y0"] = p["wall"] + (p["in_y"] - p["pc_y"]) / 2.0
    d["ceil"] = d["seam"] + p["lid_d"]
    # sliding door: outer face flush with the box walls, which the lip
    # clearance cut ends lip_h above the seam
    d["cv_z0"] = d["seam"] + p["lip_h"]
    d["cv_zc"] = d["cv_z0"] + p["cover_t"] + p["cover_lift"]   # top of the sill
    d["cv_x0"] = d["pc_x0"] + p["pc_wall"] - p["cover_rail"] + p["cover_clr"]
    d["cv_x1"] = d["pc_x0"] + p["pc_x"]
    d["cv_det_x"] = d["cv_x1"] - p["pc_wall"] / 2.0            # ridge, mid-sill
    d["cv_det_z"] = d["cv_zc"] + p["cover_det_r"] - p["cover_det_h"]
    d["cv_travel"] = d["cv_det_x"] - (d["cv_x0"] + p["cover_det_in"])
    # nose-to-nose is the working gap, so the blade centres sit further apart
    d["bc_sep"] = p["bc_gap"] + 2 * p["bc_nose_r"]
    d["bc_slot"] = d["bc_sep"] + p["bc_blade_t"]          # outer face to outer face
    d["bc_pitch"] = d["bc_slot"] + p["bc_relief"]
    d["bc_span"] = (p["bc_n"] - 1) * d["bc_pitch"] + d["bc_slot"]
    d["bc_len"] = d["bc_span"] + 6.0
    d["bc_root_gap"] = d["bc_sep"] - p["bc_blade_t"]      # clearance at the roots
    return d


# -------------------------------------------------------------------- hinge --

def hex_prism_x(af, length, cy, cz, x0):
    """Hexagonal pocket for a nut, axis along +x."""
    r = af / math.sqrt(3.0)
    pts = [Vector(x0, cy + r * math.cos(math.radians(60 * i + 30)),
                  cz + r * math.sin(math.radians(60 * i + 30))) for i in range(6)]
    pts.append(pts[0])
    return Part.Face(Part.Wire(Part.makePolygon(pts))).extrude(Vector(length, 0, 0))


def lug_spans(d):
    """(x0, length) of each lug, keyed by which half it belongs to."""
    tl, tb, g = d["lug_t_lid"], d["lug_t_base"], d["lug_gap"]
    out = {"lid": [], "base": []}
    for xc in (d["cx"] - d["hinge_at"], d["cx"] + d["hinge_at"]):
        out["lid"].append((xc - tl / 2.0, tl))
        out["base"].append((xc - tl / 2.0 - g - tb, tb))
        out["base"].append((xc + tl / 2.0 + g, tb))
    return out


def hinge_side(d, which):
    """Lugs plus their webs; webs stay on one side of the seam so the lid can
    swing.  The lugs sit entirely outside the back wall."""
    above = which == "lid"
    z0 = d["seam"] if above else d["seam"] - d["web"]
    y0 = d["ex_y"] - d["wall"]
    solids = []
    for x0, ln in lug_spans(d)[which]:
        solids.append(Part.makeCylinder(d["lug_r"], ln,
                                        Vector(x0, d["hub_y"], d["seam"]), Vector(1, 0, 0)))
        # neck reaches back into the wall for strength but only stands lug_r
        # tall, so outside the wall it is flush with the tab
        solids.append(box(ln, d["hub_y"] - y0, d["web"], x0, y0, z0))
    return edge_blend(fuse_all(solids), z0, 1.5)


def hinge_stack(d):
    return d["lug_t_lid"] + 2 * d["lug_gap"] + 2 * d["lug_t_base"]


def bolt_holes(d):
    stack = hinge_stack(d)
    cuts = []
    for xc in (d["cx"] - d["hinge_at"], d["cx"] + d["hinge_at"]):
        cuts.append(Part.makeCylinder(d["bolt_d"] / 2.0, stack + 4.0,
                                      Vector(xc - stack / 2.0 - 2.0, d["hub_y"], d["seam"]),
                                      Vector(1, 0, 0)))
    return fuse_all(cuts)


def nut_pockets(d):
    """Hex pocket in the outboard face of one base lug per station."""
    tl, tb, g = d["lug_t_lid"], d["lug_t_base"], d["lug_gap"]
    cuts = []
    for xc in (d["cx"] - d["hinge_at"], d["cx"] + d["hinge_at"]):
        x0 = xc + tl / 2.0 + g + tb - d["nut_t"]
        cuts.append(hex_prism_x(d["nut_af"], d["nut_t"] + 0.5, d["hub_y"], d["seam"], x0))
    return fuse_all(cuts)


# -------------------------------------------------------------- strap latch --

def latch_ears(d, above):
    """Two ears carrying the strap pin; on the lid above the seam, on the base
    below it."""
    s, w, t, pr = d["seam"], d["latch_w"], d["ear_t"], d["ear_proj"]
    h = d["pivot_dz"] + 5.0
    z0 = s if above else s - h
    out = []
    for sign in (-1, 1):
        x0 = d["cx"] + w / 2.0 + d["ear_gap"] if sign > 0 \
            else d["cx"] - w / 2.0 - d["ear_gap"] - t
        ear = rbox(t, pr, h, 0.0, x0, -pr, z0)
        ear = ear.fuse(Part.makeCylinder(5.0, t, Vector(x0, d["pivot_y"], latch_pin_z(d, above)),
                                         Vector(1, 0, 0)))
        out.append(ear)
    return out


def latch_pin_z(d, above):
    return d["seam"] + (d["pivot_dz"] if above else -d["pivot_dz"])


def ear_holes(d):
    w, t = d["latch_w"], d["ear_t"]
    holes = []
    for above in (True, False):
        holes.append(Part.makeCylinder(
            d["pin_d"] / 2.0, w + 2 * t + 2 * d["ear_gap"] + 4.0,
            Vector(d["cx"] - w / 2.0 - t - d["ear_gap"] - 2.0, d["pivot_y"],
                   latch_pin_z(d, above)), Vector(1, 0, 0)))
    return fuse_all(holes)


def _ogee_face(p0, p3, t0, t1, x0, n=26, axis="y"):
    """Closed S-curve profile in the plane x = x0.

    A cubic Bezier whose end tangents are parallel gives a true ogee - curvature
    reverses once - and offsetting it by a thickness tapering from t0 to t1
    keeps the section slender at the tip.  axis picks which way those tangents
    run: "y" sweeps outward, "z" hangs downward."""
    if axis == "z":
        a = abs(p3[1] - p0[1]) * 0.62
        p1 = (p0[0], p0[1] - a)
        p2 = (p3[0], p3[1] + a)
    else:
        a = abs(p3[0] - p0[0]) * 0.62
        p1 = (p0[0] - a, p0[1])
        p2 = (p3[0] + a, p3[1])
    outer, inner = [], []
    for i in range(n + 1):
        u = i / float(n)
        v = 1.0 - u
        y = v**3 * p0[0] + 3*v*v*u * p1[0] + 3*v*u*u * p2[0] + u**3 * p3[0]
        z = v**3 * p0[1] + 3*v*v*u * p1[1] + 3*v*u*u * p2[1] + u**3 * p3[1]
        dy = 3*v*v*(p1[0]-p0[0]) + 6*v*u*(p2[0]-p1[0]) + 3*u*u*(p3[0]-p2[0])
        dz = 3*v*v*(p1[1]-p0[1]) + 6*v*u*(p2[1]-p1[1]) + 3*u*u*(p3[1]-p2[1])
        m = math.hypot(dy, dz) or 1.0
        nx, nz = -dz / m, dy / m
        h = (t0 + (t1 - t0) * u) / 2.0
        outer.append(Vector(x0, y + nx * h, z + nz * h))
        inner.append(Vector(x0, y - nx * h, z - nz * h))
    c_out = Part.BSplineCurve(); c_out.interpolate(outer)
    c_in = Part.BSplineCurve(); c_in.interpolate(list(reversed(inner)))
    wire = Part.Wire([c_out.toShape(),
                      Part.LineSegment(outer[-1], inner[-1]).toShape(),
                      c_in.toShape(),
                      Part.LineSegment(inner[0], outer[0]).toShape()])
    return Part.Face(wire)


def build_latch(d):
    """Springy strap: an eye on the lid pin, bowed out, and a C-cradle at the
    bottom that snaps over the pin embedded in the base ears.

    The cradle wraps the pin's outer side and its mouth opens inboard, so strap
    tension seats the pin against closed material while pushing the lever
    outward swings the mouth off it."""
    w, t = d["latch_w"] - 0.8, d["latch_t"]
    x0 = d["cx"] - w / 2.0
    zt, zb = latch_pin_z(d, True), latch_pin_z(d, False)
    y0 = d["pivot_y"] - d["strap_bow"]
    r_cr = (d["pin_d"] - 0.2) / 2.0 + d["hook_clr"]
    r_out = r_cr + d["hook_wall"]
    z_arm = zb - r_out

    # bowed band from the pivot eye down to the hook
    pts = [(d["pivot_y"] - 4.6, zt + 4.6), (y0 - t, zt), (y0 - t, z_arm),
           (y0, z_arm), (y0, zt), (d["pivot_y"] - 4.6 + t, zt + 4.6)]
    body = prism_yz(pts, x0, w)
    body = body.fuse(Part.makeCylinder(4.6, w, Vector(x0, d["pivot_y"], zt),
                                       Vector(1, 0, 0)))
    # arm running in under the pin, and the ring that becomes the cradle
    body = body.fuse(box(w, (d["pivot_y"] + 2.0) - y0, d["hook_wall"] + 1.0,
                         x0, y0, z_arm))
    body = body.fuse(Part.makeCylinder(r_out, w, Vector(x0, d["pivot_y"], zb),
                                       Vector(1, 0, 0)))

    # open the mouth, then bore the cradle - order matters, the bore clears
    # whatever the arm left inside the pin circle
    ang = math.radians(d["hook_mouth_ang"])
    uy, uz = math.cos(ang), math.sin(ang)
    py, pz = -uz, uy
    half, reach = d["hook_mouth"] / 2.0, r_out + 2.0
    pc = (d["pivot_y"], zb)
    body = body.cut(prism_yz([(pc[0] + py * half, pc[1] + pz * half),
                              (pc[0] + py * half + uy * reach,
                               pc[1] + pz * half + uz * reach),
                              (pc[0] - py * half + uy * reach,
                               pc[1] - pz * half + uz * reach),
                              (pc[0] - py * half, pc[1] - pz * half)], x0, w))
    body = body.cut(Part.makeCylinder(r_cr, w + 2.0,
                                      Vector(x0 - 1.0, pc[0], pc[1]), Vector(1, 0, 0)))
    # lose the tall arc over the pin - it carries no load, it only retained the
    # pin when slack, which the snap mouth already does
    body = body.cut(box(w, r_out + 12.0, r_out + 2.0,
                        x0, d["pivot_y"] - r_out - 0.5, zb + d["hook_top"]))
    body = body.cut(Part.makeCylinder(d["pin_d"] / 2.0 + 0.2, w + 2.0,
                                      Vector(x0 - 1.0, d["pivot_y"], zt), Vector(1, 0, 0)))

    # hangs off the bottom face of the clip and runs downward, spanning the
    # full width of the strap
    root = (y0, z_arm + d["latch_lever_root"])
    tip = (y0 - d["latch_lever"], z_arm - d["latch_lever_drop"])
    lever = _ogee_face(root, tip, d["latch_lever_t_root"], d["latch_lever_t_tip"],
                       x0, axis="z").extrude(Vector(w, 0, 0))
    return body.fuse(lever).removeSplitter()


# -------------------------------------------------------------- base insert --

def bay_plateau(d):
    """Raised bay floor that the duct wells are sunk into.

    Trimmed to the shell's rounded inner corners - a square-cornered pad spikes
    through the R14.5 corner wall and leaves a sharp triangular sliver there.
    """
    rounded = rbox(d["in_x"], d["in_y"], d["plinth"], d["corner_r"] - d["wall"],
                   d["wall"], d["wall"], d["floor"])
    return rounded.common(box(d["bay_x"], d["in_y"], d["plinth"],
                              d["wall"], d["wall"], d["floor"]))


def duct_wells(d):
    return quatrefoil(d["core_r"], d["duct_r"] + 1.0, d["duct_p"], d["duct_well"] + 1.0,
                      d["waist_r"], d["bay_cx"], d["bay_cy"], d["well_floor"])


def cradle_pegs(d):
    """Peg positions - one under each of the ring's four waist tabs.  All four
    sit on the plateau outside the duct wells, so there is full material under
    them."""
    waist = d["core_r"] + d["ring_wall"]
    return [(d["bay_cx"] + dx * waist, d["bay_cy"] + dy * waist)
            for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))]


def cradle_peg_holes(d):
    return fuse_all([Part.makeCylinder(d["peg_d"] / 2.0 + 0.15, d["peg_depth"],
                                       Vector(pxx, pyy, d["bay_floor"] - d["peg_depth"]))
                     for pxx, pyy in cradle_pegs(d)])


def build_cradle_ring(d):
    """Fence continuing the duct-well walls upward, with four locating tabs."""
    z0 = d["bay_floor"]
    inner = quatrefoil(d["core_r"], d["duct_r"] + 1.0, d["duct_p"], d["ring_h"] + 2.0,
                       d["waist_r"], d["bay_cx"], d["bay_cy"], z0 - 1.0)
    outer = quatrefoil(d["core_r"] + d["ring_wall"], d["duct_r"] + 1.0 + d["ring_wall"],
                       d["duct_p"], d["ring_h"], d["waist_r"] + d["ring_wall"],
                       d["bay_cx"], d["bay_cy"], z0)
    ring = outer.cut(inner)
    waist = d["core_r"] + d["ring_wall"]
    tabs = []
    for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        sx = 10.0 if dx == 0 else d["ring_tab"] * 2
        sy = d["ring_tab"] * 2 if dx == 0 else 10.0
        tabs.append(rbox(sx, sy, 4.0, 2.0,
                         d["bay_cx"] + dx * waist - sx / 2.0,
                         d["bay_cy"] + dy * waist - sy / 2.0, z0))
    shape = fuse_all([ring] + tabs)
    for pxx, pyy in cradle_pegs(d):              # locating pegs into the plateau
        shape = shape.fuse(Part.makeCylinder(d["peg_d"] / 2.0, d["peg_len"],
                                             Vector(pxx, pyy, z0 - d["peg_len"])))
    return shape.removeSplitter()


def _cf_geom(d):
    c = d["cf_clr"]
    w = d["col_x"] - 2 * c
    hy = d["in_y"] - 2 * c
    return (d["col_x0"] + c, d["wall"] + c, w, hy)


def build_charger_frame(d):
    """Walled bay insert: the charger stands on four corner pads, its legs
    dropped into holes through them, held at the sides by crush ribs, with
    vent channels from the air gap underneath up to the top."""
    px, py, w, hy = _cf_geom(d)
    z0, h, ph = d["floor"], d["cf_h"], d["cf_pad_h"]
    # follow the shell's rounded inner corners on the outboard side, straight
    # against the divider
    rounded = rbox(d["in_x"] - 2 * d["cf_clr"], hy, h,
                   d["corner_r"] - d["wall"] - d["cf_clr"],
                   d["wall"] + d["cf_clr"], py, z0)
    frame = rounded.common(box(w, hy + 2.0, h + 2.0, px, py - 1.0, z0 - 1.0))

    wx, wy = d["cf_win_x"], d["cf_win_y"]
    ox, oy = px + (w - wx) / 2.0, py + (hy - wy) / 2.0
    cx, cy = ox + wx / 2.0, oy + wy / 2.0
    frame = frame.cut(rbox(wx, wy, h + 2.0, d["cf_win_r"], ox, oy, z0 - 1.0))

    # corner pads the body rests on, each with a through hole for the leg
    lc = d["cf_win_clr"] + d["chg_leg_in"] + d["chg_leg_d"] / 2.0
    pad = lc + d["chg_leg_d"] / 2.0 + d["cf_pad_rim"]
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0 = ox if sx < 0 else ox + wx - pad
            y0 = oy if sy < 0 else oy + wy - pad
            frame = frame.fuse(box(pad, pad, ph, x0, y0, z0))
            frame = frame.cut(Part.makeCylinder(
                d["chg_leg_d"] / 2.0 + d["cf_leg_clr"], ph + 2.0,
                Vector(cx + sx * (wx / 2.0 - lc), cy + sy * (wy / 2.0 - lc), z0 - 1.0)))

    # cable notch in the front wall, in line with the cable door, down to the
    # pad tops so the USB-C lead can leave at any height on the body
    nx = d["cx"] + d["door_off"] - d["door_w"] / 2.0
    notch = box(d["door_w"], oy - py + 2.0, h, nx, py - 1.0, z0 + ph)

    # crush ribs: vertical half-rounds proud of the window walls by
    # cf_win_clr + cf_rib_bite, with a cone on top as a lead-in
    r = d["cf_rib_r"]
    reach = d["cf_win_clr"] + d["cf_rib_bite"]
    ribs = []
    for yy in (cy - 35.0, cy, cy + 35.0):              # long walls
        ribs += [(ox + reach - r, yy), (ox + wx - reach + r, yy)]
    for xx in (cx - 15.0, cx + 15.0):                  # end walls
        ribs += [(xx, oy + reach - r), (xx, oy + wy - reach + r)]
    for rx, ry in ribs:
        lead = 1.2
        frame = frame.fuse(Part.makeCylinder(r, h - lead, Vector(rx, ry, z0)))
        frame = frame.fuse(Part.makeCone(r, r - reach, lead,
                                         Vector(rx, ry, z0 + h - lead)))

    # vent channels: grooves up the window walls between the ribs, from the
    # floor (the gap under the body) to the top
    vw, vs, ve = d["cf_vent_w"], d["cf_vent_side"], d["cf_vent_end"]
    vents = []
    for yy in (cy - 17.5, cy + 17.5):                  # long walls
        vents += [box(vs + 1.0, vw, h + 2.0, ox - vs, yy - vw / 2.0, z0 - 1.0),
                  box(vs + 1.0, vw, h + 2.0, ox + wx - 1.0, yy - vw / 2.0, z0 - 1.0)]
    for yy0 in (oy - ve, oy + wy - 1.0):               # end walls
        vents.append(box(vw, ve + 1.0, h + 2.0, cx - vw / 2.0, yy0, z0 - 1.0))
    frame = frame.cut(fuse_all(vents + [notch]))

    return frame.removeSplitter()


# --------------------------------------------------------------- lid insert --

def _round_end_plate(sx, sy, sz, r, px, py, pz):
    """Plate with only its -x corners rounded - the end that tucks into the
    closed end of the parts box."""
    s = Part.makeBox(sx, sy, sz)
    s = s.makeFillet(r, [e for e in _vertical_edges(s) if e.BoundBox.XMax < 1e-6])
    s.translate(Vector(px, py, pz))
    return s


def _dovetail(shape, z, size):
    """Chamfer the outline in plane z - and fail loudly, because a door that
    silently loses its dovetail simply falls out of the rails."""
    out = edge_blend(shape, z, size)
    if out.isSame(shape) or abs(out.Volume - shape.Volume) < 1e-6:
        raise RuntimeError("dovetail chamfer failed")
    return out


def cover_slot(d):
    """Envelope the door sweeps: its closed position plus the run out along
    the rail arms, with the dovetail chamfer narrowing it toward the rim."""
    pw, u = d["pc_wall"], d["cover_rail"]
    x0 = d["pc_x0"] + pw - u
    y0 = d["pc_y0"] + pw - u
    slot = _round_end_plate(d["cv_x1"] + d["cv_travel"] + 10.0 - x0,
                            d["pc_y"] - 2 * pw + 2 * u,
                            d["cv_zc"] - d["cv_z0"], 4.0 + u, x0, y0, d["cv_z0"])
    return _dovetail(slot, d["cv_z0"], u)


def parts_box(d):
    """Walled compartment in the lid, with the rails its sliding door runs in.

    The two end walls are undercut into a dovetail and carry on inboard as
    rail arms; the inboard wall is cut down into a sill the door passes over,
    with a detent ridge along it."""
    s, pw = d["seam"], d["pc_wall"]
    outer = rbox(d["pc_x"], d["pc_y"], d["lid_d"], 7.0, d["pc_x0"], d["pc_y0"], s)
    inner = rbox(d["pc_x"] - 2 * pw, d["pc_y"] - 2 * pw, d["lid_d"] + 2.0, 4.0,
                 d["pc_x0"] + pw, d["pc_y0"] + pw, s - 1.0)
    walls = outer.cut(inner)
    arms = [box(d["cv_travel"] + 7.0, pw, d["lid_d"], d["cv_x1"] - 7.0, y, s)
            for y in (d["pc_y0"], d["pc_y0"] + d["pc_y"] - pw)]
    body = fuse_all([walls] + arms).cut(cover_slot(d))
    yc = d["pc_y0"] + d["pc_y"] / 2.0
    ridge = Part.makeCylinder(d["cover_det_r"], d["cover_det_len"],
                              Vector(d["cv_det_x"], yc - d["cover_det_len"] / 2.0,
                                     d["cv_det_z"]), Vector(0, 1, 0))
    return body.fuse(ridge)


def build_cover(d):
    """Sliding door: dovetailed on three edges, square on the inboard one."""
    c, t, pw, u = d["cover_clr"], d["cover_t"], d["pc_wall"], d["cover_rail"]
    z0 = d["cv_z0"]
    cy = d["cover_clr_y"]
    px, py = d["cv_x0"], d["pc_y0"] + pw - u + cy
    w = d["cv_x1"] - px
    h = d["pc_y"] - 2 * pw + 2 * u - 2 * cy
    plate = _dovetail(_round_end_plate(w, h, t, 4.0 + u - c, px, py, z0), z0, u)
    # finger pull across the slide direction, along the inboard edge
    plate = plate.cut(rbox(6.0, h - 36.0, 1.5, 1.2, px + w - 10.0, py + 18.0, z0 - 0.001))
    # detent grooves in the inside face: one over the sill ridge when shut,
    # one that reaches it at full travel
    gl = d["cover_det_len"] + 2.0
    for gx in (d["cv_det_x"], px + d["cover_det_in"]):
        plate = plate.cut(Part.makeCylinder(d["cover_det_r"] + 0.2, gl,
                                            Vector(gx, py + h / 2.0 - gl / 2.0,
                                                   d["cv_det_z"]), Vector(0, 1, 0)))
    txt = text_solid(d["engrave"], d["engrave_h"], d["engrave_z"] + 0.4)
    if txt is not None:
        txt.rotate(Vector(0, 0, 0), Vector(0, 0, 1), -90)
        # the engraved face looks down out of the lid, so the text is mirrored
        # to read correctly from that side
        txt = txt.mirror(Vector(0, 0, 0), Vector(1, 0, 0))
        bb = txt.BoundBox
        txt.translate(Vector(px + w / 2.0 - bb.XLength / 2.0 - bb.XMin - 3.0,
                             py + h / 2.0 - bb.YLength / 2.0 - bb.YMin,
                             z0 - 0.2 - bb.ZMin))
        plate = plate.cut(txt)
    return plate.removeSplitter()


def battery_clamp_pegs(d):
    x0, yc = d["bc_at"]
    y0 = yc + d["wall"] - d["bc_depth"] / 2.0
    return [(x0 - 3.0 + 3.0, y0 + d["bc_depth"] / 2.0),
            (x0 - 3.0 + d["bc_len"] - 3.0, y0 + d["bc_depth"] / 2.0)]


def build_battery_clamp(d):
    """Row of leaf springs: both walls of every slot are thin blades that bow
    outward into a relief, so the pair takes up the pack-thickness spread.

    Hangs off the lid ceiling with the mouths facing the rim; a pack is pushed
    straight in and the blades spread to suit it."""
    x0, yc = d["bc_at"]
    y0 = yc + d["wall"] - d["bc_depth"] / 2.0
    z_top = d["ceil"]
    z_base = z_top - d["bc_base"]
    z_jaw = z_base - d["bc_jaw_h"]

    parts = [rbox(d["bc_len"], d["bc_depth"], d["bc_base"], 2.0,
                  x0 - 3.0, y0, z_base)]
    span = d["bc_depth"] - 2 * 6.0 - d["bc_blade_w"]
    z_nose = z_jaw + d["bc_nose_r"]
    for i in range(d["bc_n"]):
        u = x0 + i * d["bc_pitch"]
        for bc in (u + d["bc_blade_t"] / 2.0,
                   u + d["bc_blade_t"] / 2.0 + d["bc_sep"]):
            for k in range(d["bc_blade_n"]):
                bv = y0 + 6.0 + (span * k / (d["bc_blade_n"] - 1.0)
                                 if d["bc_blade_n"] > 1 else span / 2.0)
                parts.append(box(d["bc_blade_t"], d["bc_blade_w"],
                                 z_base - z_nose,
                                 bc - d["bc_blade_t"] / 2.0, bv, z_nose))
                parts.append(Part.makeCylinder(d["bc_nose_r"], d["bc_blade_w"],
                                               Vector(bc, bv, z_nose),
                                               Vector(0, 1, 0)))

    shape = fuse_all(parts)
    shape = edge_blend(shape, z_base, d["bc_root_r"], fillet=True)  # root curl
    for pxx, pyy in battery_clamp_pegs(d):
        shape = shape.fuse(Part.makeCylinder(d["peg_d"] / 2.0, d["peg_len"],
                                             Vector(pxx, pyy, z_top)))
    return shape.removeSplitter()


def clamp_peg_holes(d):
    return fuse_all([Part.makeCylinder(d["peg_d"] / 2.0 + 0.15, d["peg_depth"],
                                       Vector(pxx, pyy, d["ceil"]))
                     for pxx, pyy in battery_clamp_pegs(d)])


# --------------------------------------------------------------- cable door --

def _door_geom(d):
    cx = d["cx"] + d["door_off"]
    return cx, d["door_w"], d["door_h"], d["seam"], d["wall"], d["wall"] / 2.0


def door_opening(d):
    """Through-opening, plus the rounded groove that captures the door's bead.

    The groove is simply a cylinder run along each edge of the opening at
    mid-wall: half of it falls inside the opening, half undercuts the wall."""
    cx, w, h, s, wl, ymid = _door_geom(d)
    rg = d["door_groove_r"]
    z_b = s - h
    cuts = [box(w, wl + 2.0, h + 2.0, cx - w / 2.0, -1.0, z_b)]
    for sx in (-1, 1):       # side grooves, rim down to the sill
        cuts.append(Part.makeCylinder(rg, h + 2.0,
                                      Vector(cx + sx * w / 2.0, ymid, z_b),
                                      Vector(0, 0, 1)))
    cuts.append(Part.makeCylinder(rg, w + 2 * rg + 2.0,      # sill groove
                                  Vector(cx - w / 2.0 - rg - 1.0, ymid, z_b),
                                  Vector(1, 0, 0)))
    return fuse_all(cuts)


def build_cable_door(d):
    """Flush panel with a bead round three edges; slides down into the groove
    from the rim and is then trapped front-to-back."""
    cx, w, h, s, wl, ymid = _door_geom(d)
    clr = d["door_clr"]
    rb = d["door_groove_r"] - clr
    fw = w - 2 * d["door_clr_x"]          # flat body, across the opening
    fh = h - 2 * clr                      # top sits just below the rim
    z0 = s - h                            # body bottom level with the sill
    parts = [box(fw, wl, fh, cx - fw / 2.0, 0.0, z0)]
    for sx in (-1, 1):
        parts.append(Part.makeCylinder(rb, fh, Vector(cx + sx * fw / 2.0, ymid, z0),
                                       Vector(0, 0, 1)))
    # sill bead modelled where it actually settles - seated in the bottom of
    # the groove - so the door rests on something instead of floating
    parts.append(Part.makeCylinder(rb, fw, Vector(cx - fw / 2.0, ymid, z0 - clr),
                                   Vector(1, 0, 0)))
    return fuse_all(parts).removeSplitter()


# ---------------------------------------------------------------------- lip --

def lip(d):
    t, c, h = d["lip_t"], d["lip_clr"], d["lip_h"]
    w, s = d["wall"], d["seam"]
    x0, y0 = w + c, w + c
    r_out = d["corner_r"] - w - c
    ring = rbox(d["in_x"] - 2 * c, d["in_y"] - 2 * c, h, r_out, x0, y0, s)
    ring = ring.cut(rbox(d["in_x"] - 2 * c - 2 * t, d["in_y"] - 2 * c - 2 * t, h + 2.0,
                         max(r_out - t, 0.0), x0 + t, y0 + t, s - 1.0))
    ring = ring.common(box(d["in_x"], d["lip_run"], h + 2.0, x0, y0 - 1.0, s - 1.0))
    return edge_blend(ring, s + h, 0.6)


# -------------------------------------------------------------------- parts --

def build_base(d):
    w, fl, bd = d["wall"], d["floor"], d["base_d"]
    shell = rbox(d["ex_x"], d["ex_y"], d["base_h"], d["corner_r"])
    shell = edge_blend(shell, 0.0, d["bottom_cham"])
    shell = shell.cut(rbox(d["in_x"], d["in_y"], bd + 1.0, d["corner_r"] - w, w, w, fl))

    shell = fuse_all([shell,
                      box(d["div"], d["in_y"], bd, w + d["bay_x"], w, fl),
                      bay_plateau(d),
                      lip(d)] + latch_ears(d, above=False))

    shell = shell.cut(duct_wells(d))
    shell = shell.fuse(hinge_side(d, "base"))
    shell = shell.cut(bolt_holes(d))
    shell = shell.cut(nut_pockets(d))
    shell = shell.cut(ear_holes(d))
    shell = shell.cut(cradle_peg_holes(d))
    shell = shell.cut(door_opening(d))
    return shell.removeSplitter()


def build_lid(d):
    w, s = d["wall"], d["seam"]
    shell = rbox(d["ex_x"], d["ex_y"], d["lid_h"], d["corner_r"], 0, 0, s)
    shell = edge_blend(shell, s + d["lid_h"], d["top_fil"], fillet=True)
    shell = shell.cut(rbox(d["in_x"], d["in_y"], d["lid_d"] + 1.0,
                           d["corner_r"] - w, w, w, s - 1.0))

    shell = fuse_all([shell, parts_box(d)] + latch_ears(d, above=True))
    shell = shell.cut(ear_holes(d))
    shell = shell.cut(clamp_peg_holes(d))

    shell = shell.fuse(hinge_side(d, "lid"))
    shell = shell.cut(bolt_holes(d))
    shell = shell.cut(rbox(d["in_x"], d["in_y"], d["lip_h"], d["corner_r"] - w, w, w, s))
    return shell.removeSplitter()


# ------------------------------------------------------------------- output --

LAYOUT = {                      # name: (colour, export rotation about X)
    "Base": ((0.16, 0.29, 0.51), 0),
    "Lid": ((0.18, 0.33, 0.56), 180),
    "CradleRing": ((0.95, 0.42, 0.11), 0),
    "ChargerFrame": ((0.95, 0.42, 0.11), 0),
    "PartsCover": ((0.95, 0.42, 0.11), 180),
    "BatteryClamp": ((0.95, 0.42, 0.11), 180),
    "Latch": ((0.95, 0.42, 0.11), -90),
    "CableDoor": ((0.95, 0.42, 0.11), -90),
}


def export(doc, shape, name):
    obj = doc.getObject(name)
    if P["export_step"] and obj is not None:
        Part.export([obj], os.path.join(OUT_DIR, name + ".step"))
    if not P["export_stl"]:
        return
    try:
        import MeshPart
    except ImportError:
        return
    pr = shape.copy()
    ang = LAYOUT[name][1]
    if ang:
        pr.rotate(Vector(0, 0, 0), Vector(1, 0, 0), ang)
    bb = pr.BoundBox
    pr.translate(Vector(-bb.XMin, -bb.YMin, -bb.ZMin))
    mesh = MeshPart.meshFromShape(Shape=pr, LinearDeflection=0.08,
                                  AngularDeflection=0.35, Relative=False)
    mesh.write(os.path.join(OUT_DIR, name + ".stl"))


def main():
    d = derive(P)
    doc = App.getDocument(DOC_NAME) if DOC_NAME in App.listDocuments() \
        else App.newDocument(DOC_NAME)
    for obj in list(doc.Objects):
        doc.removeObject(obj.Name)

    shapes = {
        "Base": build_base(d),
        "Lid": build_lid(d),
        "CradleRing": build_cradle_ring(d),
        "ChargerFrame": build_charger_frame(d),
        "PartsCover": build_cover(d),
        "BatteryClamp": build_battery_clamp(d),
        "Latch": build_latch(d),
        "CableDoor": build_cable_door(d),
    }
    for name, shape in shapes.items():
        doc.addObject("Part::Feature", name).Shape = shape
    doc.recompute()

    if App.GuiUp:
        import FreeCADGui
        for name in shapes:
            doc.getObject(name).ViewObject.ShapeColor = LAYOUT[name][0]
        FreeCADGui.ActiveDocument.ActiveView.viewIsometric()
        FreeCADGui.SendMsgToActiveView("ViewFit")

    App.setActiveDocument(DOC_NAME)
    doc.saveAs(os.path.join(OUT_DIR, DOC_NAME + ".FCStd"))
    for name, shape in shapes.items():
        export(doc, shape, name)

    print("closed        %.1f x %.1f x %.1f mm  (photo scale: ~190 x 132)"
          % (d["ex_x"], d["ex_y"], d["base_h"] + d["lid_h"]))
    print("drone bay     %.1f x %.1f, ducts sunk %.1f mm into a %.1f mm plateau,"
          " fence %.1f mm tall"
          % (d["bay_x"], d["in_y"], d["duct_well"], d["plinth"], d["ring_h"]))
    print("bottom        solid: %.1f mm of floor under the duct wells"
          % d["well_floor"])
    print("cradle span   %.1f mm over the ducts (drone footprint 100 mm)"
          % (2 * (d["duct_p"] + d["duct_r"] + 1.0 + d["ring_wall"])))
    print("charger bay   %.1f x %.1f x %.1f mm, window %.1f x %.1f x %.1f for a"
          " %.0f x %.0f charger on %.1f mm pads, ribs %.2f mm into it a side"
          % (d["col_x"], d["in_y"], d["base_d"], d["cf_win_x"], d["cf_win_y"],
             d["cf_h"], d["chg_x"], d["chg_y"], d["cf_pad_h"], d["cf_rib_bite"]))
    print("parts box     %.1f x %.1f x %.1f behind the sliding door,"
          " %.1f mm travel"
          % (d["pc_x"] - 2 * d["pc_wall"], d["pc_y"] - 2 * d["pc_wall"],
             d["ceil"] - d["cv_zc"], d["cv_travel"]))
    print("battery clamp %d slots, %.1f mm nose-to-nose for %.1f-%.1f mm packs"
          " (roots open to %.1f)"
          % (d["bc_n"], d["bc_gap"], d["bat_t_min"], d["bat_t_max"], d["bc_root_gap"]))
    print("latch         C-cradle snaps on the %.1f mm pin (%.2f mm bore, %.1f mm mouth),"
          " S-lever %.1f mm below"
          % (d["pin_d"] - 0.2, 2 * ((d["pin_d"] - 0.2) / 2.0 + d["hook_clr"]),
             d["hook_mouth"], d["latch_lever_drop"]))
    print("              cradle trimmed to %.1f mm above the pin centre" % d["hook_top"])
    print("inserts       %.1f mm dia pegs x %.1f into %.1f deep holes"
          " (clamp -> lid, cradle -> base; frame glued)"
          % (d["peg_d"], d["peg_len"], d["peg_depth"]))
    print("cable door    %.0f x %.1f mm panel (%.0f%% of the %.1f mm wall),"
          " R%.1f bead in an R%.1f groove"
          % (d["door_w"], d["door_h"], 100 * d["door_h_frac"], d["base_h"],
             d["door_groove_r"] - d["door_clr"], d["door_groove_r"]))
    print("hinge         2 M2 bolt pivots %.0f mm apart, double shear, hex nut pocket,"
          " %.1f mm stack (%.0f mm lid tab)"
          % (2 * d["hinge_at"], hinge_stack(d), d["lug_t_lid"]))
    for name, shape in shapes.items():
        print("%-13s %5.1f cm3  %d solid(s)"
              % (name, shape.Volume / 1000.0, len(shape.Solids)))


main()
