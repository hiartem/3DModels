# Case for a Raspberry Pi Zero 2 W (GPIO header soldered, pins up) sitting on
# a Waveshare PoE Ethernet / USB HUB HAT (SKU 19635). FreeCAD Python, run
# with freecadcmd.
#
# Writes pi_case_stl/pi_case_base.stl and pi_case_stl/pi_case_lid.stl, and
# cad/pi_case.FCStd with both parts and a block model of the board stack.
#
# The stack, bottom to top: PoE board (RJ45), 16 mm studs, USB hub board
# (3 x USB-A, micro-USB), studs, Pi Zero with the header pins pointing up.
# It stands on its own brass feet on the case floor, is dropped in from
# above and is held down by four posts on the lid. The lid is fixed with
# four M2.5 x 8 screws that cut their thread in the corner blocks.
#
# Board frame: x along the 65 mm side, x = 0 at the SD card end of the Pi;
# y across, y = 0 at the edge with the Pi's HDMI / USB sockets (the RJ45
# looks the same way); z = 0 is the case floor.
#
# HAT dimensions are taken from Waveshare's STEP model of the HAT
# (poe-eth-usb_hub_hat_asm.stp). That model has neither the Pi nor the studs
# under it, so the values marked MEASURE are estimates: check them with
# calipers before printing.
import math
import os

import FreeCAD
import MeshPart
import Part
from FreeCAD import Vector as V

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "pi_case_stl")

# ---- board stack --------------------------------------------------------------
PCB_L, PCB_W = 65.0, 30.0   # Pi Zero
HAT_W = 30.3           # both HAT boards; the extra 0.3 is on the y = 30 side
PCB_T = 1.6
HOLES = [(3.5, 3.5), (61.5, 3.5), (3.5, 26.5), (61.5, 26.5)]
FOOT_H = 4.0           # M2.5 x 4 feet: floor to the underside of the PoE board
GAP_POE_HUB = 16.0     # studs between the PoE board and the hub board
GAP_HUB_PI = 9.4       # MEASURE: hub board top to the underside of the Pi
                       # (pogo pins end 9.6 and 10.6 above the hub board)
SCREW_HEAD_H = 1.8     # MEASURE: screw heads on top of the Pi

POE_TOP = FOOT_H + PCB_T
HUB_TOP = POE_TOP + GAP_POE_HUB + PCB_T
PI_TOP = HUB_TOP + GAP_HUB_PI + PCB_T

# Sockets: (from, to) along the wall they look out of.
# The RJ45 and the USB-A sockets end flush with the board edge.
RJ45_X = (6.7, 22.8)        # on the PoE board, 13.5 high
HUB_MICRO_X = (6.9, 14.1)   # MEASURE (read off a photo)
HUB_USB2_X = (24.4, 37.8)
HUB_USB_END_Y = (8.4, 21.9)  # USB1 (x = 65 end), USB3 (x = 0 end)
USB_A_Z = (-1.8, 6.4)       # sunk into the hub board; from the board top
PLUG = (17.0, 8.5)          # window for the moulded grip of a USB-A plug
PI_HDMI_X = 12.4            # socket centres, Pi Zero mechanical drawing
PI_USB_X = 41.4
PI_PWR_X = 54.0
SD_Y = (11.4, 22.4)
HEADER_X = (8.4, 56.6)      # 2 x 20 header, rows at y = 25.2 and 27.8
HEADER_Y = (24.0, 29.0)
# Copper heatsink glued on the processor, 5 mm thick; the lid has a window
# over it to let the heat out. MEASURE: position read off a photo.
SINK_X = (18.0, 31.5)
SINK_Y = (9.0, 22.5)
SINK_Z = (1.2, 6.2)         # above the Pi board: chip, then 5 mm of copper

# ---- case ----------------------------------------------------------------------
WALL = 2.0
FLOOR = 2.0
LID_T = 2.0
END_CLR = 3.5      # room past each short edge: SD card, corner blocks
FRONT_CLR = 1.2    # room past the y = 0 edge: micro-USB sockets stick out
BACK_CLR = 0.5
PCB_FIT = 0.4      # play between the board edge and its guides
LID_ROOM = 7.0     # Pi top to the lid: leaves a closed frame of wall over the
                   # HDMI, USB and SD windows. The header pins end 0.5 mm
                   # under the lid top; jumper housings go into the slot.
FRAME = 1.3        # least wall left between two windows, and above one
X0, X1 = -END_CLR, PCB_L + END_CLR          # inner faces
Y0, Y1 = -FRONT_CLR, HAT_W + BACK_CLR
WALL_H = PI_TOP + LID_ROOM                  # inner height
PILOT_D = 2.1      # M2.5 screw cuts its thread
PILOT_DEPTH = 10.0
SCREW_CLEAR_D = 2.9
BLOCK_Y = 6.0      # corner block size along the short walls
SCREW_X = (X0 + (-PCB_FIT - X0) / 2 - 0.15, X1 - (X1 - PCB_L - PCB_FIT) / 2 + 0.15)
SCREW_Y = (Y0 + BLOCK_Y / 2, Y1 - BLOCK_Y / 2)
EAR_L, EAR_W, EAR_HOLE_D = 11.0, 14.0, 4.3


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, h, x, y, z):
    return Part.makeCylinder(r, h, V(x, y, z))


def rounded(x0, x1, y0, y1, z0, z1, r):
    """Box with the four vertical edges rounded."""
    b = box(x0, x1, y0, y1, z0, z1)
    edges = [e for e in b.Edges
             if abs(e.BoundBox.ZLength - (z1 - z0)) < 1e-6]
    return b.makeFillet(r, edges)


def front_window(x0, x1, z0, z1):
    return box(x0, x1, Y0 - WALL - 1, Y0 + 0.01, z0, min(z1, WALL_H + 1))


def end_window(at_x0, y0, y1, z0, z1):
    xa, xb = (X0 - WALL - 1, X0 + 0.01) if at_x0 else (X1 - 0.01, X1 + WALL + 1)
    return box(xa, xb, y0, y1, z0, min(z1, WALL_H + 1))


def check_frames(windows):
    """Windows of one wall: none open at the top, none too close together."""
    for i, (a0, a1, z0, z1) in enumerate(windows):
        assert z1 <= WALL_H - FRAME + 1e-6, ("open top", i)
        for b0, b1, y0, y1 in windows[i + 1:]:
            gap = max(b0 - a1, a0 - b1, y0 - z1, z0 - y1)
            assert gap >= FRAME - 1e-6, ("thin frame", i, round(gap, 2))


def ear(sign):
    """Mounting ear on a short wall, flat on the bed."""
    xw = X0 - WALL if sign < 0 else X1 + WALL
    yc = (Y0 + Y1) / 2
    xa, xb = sorted((xw - sign * 1.0, xw + sign * EAR_L))
    e = rounded(xa, xb, yc - EAR_W / 2, yc + EAR_W / 2, -FLOOR, 0, 3.0)
    return e.cut(cyl(EAR_HOLE_D / 2, FLOOR + 2,
                     xw + sign * (EAR_L - 5.0), yc, -FLOOR - 1))


def base():
    outer = rounded(X0 - WALL, X1 + WALL, Y0 - WALL, Y1 + WALL,
                    -FLOOR, WALL_H, 3.0)
    s = outer.cut(box(X0, X1, Y0, Y1, 0, WALL_H + 1))

    # Corner blocks: guide the board ends and take the lid screws.
    # Each one runs 0.5 mm into the walls and the floor it grows out of.
    for x0, x1 in ((X0 - 0.5, -PCB_FIT), (PCB_L + PCB_FIT, X1 + 0.5)):
        for y0, y1 in ((Y0 - 0.5, Y0 + BLOCK_Y), (Y1 - BLOCK_Y, Y1 + 0.5)):
            s = s.fuse(box(x0, x1, y0, y1, -0.5, WALL_H))
    # Low stops under the y = 0 edge of the PoE board (below the RJ45).
    for x0 in (3.0, PCB_L - 5.5):
        s = s.fuse(box(x0, x0 + 2.5, Y0 - 0.5, -PCB_FIT, -0.5, POE_TOP - 0.3))
    s = s.fuse(ear(-1)).fuse(ear(1))
    s = s.removeSplitter()

    for x in SCREW_X:
        for y in SCREW_Y:
            s = s.cut(cyl(PILOT_D / 2, PILOT_DEPTH + 1, x, y,
                          WALL_H - PILOT_DEPTH))

    # Every opening is its own window, closed on all four sides, with at
    # least FRAME of wall between two neighbours and under the wall top.
    usb_mid = HUB_TOP + sum(USB_A_Z) / 2
    usb_z = (usb_mid - PLUG[1] / 2, usb_mid + PLUG[1] / 2)
    top = WALL_H - FRAME
    # (x or y from, to, z from, to)
    front = [
        (RJ45_X[0] - 0.5, RJ45_X[1] + 0.5, POE_TOP - 0.5, POE_TOP + 13.8),
        (sum(HUB_MICRO_X) / 2 - 6.0, sum(HUB_MICRO_X) / 2 + 6.0,
         HUB_TOP - 2.45, HUB_TOP + 5.05),
        (sum(HUB_USB2_X) / 2 - PLUG[0] / 2, sum(HUB_USB2_X) / 2 + PLUG[0] / 2)
        + usb_z,
        (PI_HDMI_X - 9.5, PI_HDMI_X + 9.5, PI_TOP - 2.9, top),
        (PI_USB_X - 5.5, PI_USB_X + 5.5, PI_TOP - 2.45, PI_TOP + 5.05),
        (PI_PWR_X - 5.5, PI_PWR_X + 5.5, PI_TOP - 2.45, PI_TOP + 5.05),
    ]
    uy0 = sum(HUB_USB_END_Y) / 2 - PLUG[0] / 2
    sd_end = [    # x = 0 wall: hub USB3, and the SD card above it
        (uy0, uy0 + PLUG[0]) + usb_z,
        (SD_Y[0] - 1.5, SD_Y[1] + 1.5, PI_TOP - 2.0, PI_TOP + 4.5),
    ]
    far_end = [(uy0, uy0 + PLUG[0]) + usb_z]    # x = 65 wall: hub USB1
    for wall in (front, sd_end, far_end):
        check_frames(wall)
    cuts = [front_window(*w) for w in front]
    cuts += [end_window(True, *w) for w in sd_end]
    cuts += [end_window(False, *w) for w in far_end]
    # y = 30 wall: vent slots next to the PoE converter.
    for i in range(7):
        x = 11.5 + 7.0 * i
        cuts.append(box(x - 1.5, x + 1.5, Y1 - 0.01, Y1 + WALL + 1,
                        POE_TOP + 1.0, POE_TOP + 13.0))
    for c in cuts:
        s = s.cut(c)
    return s.removeSplitter()


def lid():
    """Modelled in place: underside at z = WALL_H."""
    z = WALL_H
    s = rounded(X0 - WALL, X1 + WALL, Y0 - WALL, Y1 + WALL, z, z + LID_T, 3.0)
    # Hold-down posts over the four screws of the Pi.
    post = LID_ROOM - SCREW_HEAD_H - 0.5
    for x, y in HOLES:
        s = s.fuse(cyl(2.5, post + 0.5, x, y, z - post))
    s = s.removeSplitter()
    for x in SCREW_X:
        for y in SCREW_Y:
            s = s.cut(cyl(SCREW_CLEAR_D / 2, LID_T + 2, x, y, z - 1))
    # Slot for the header pins and the jumper-wire housings.
    s = s.cut(box(HEADER_X[0] - 1.4, HEADER_X[1] + 1.4,
                  HEADER_Y[0] - 0.7, HEADER_Y[1] + 0.7, z - 1, z + LID_T + 1))
    # Window over the heatsink, 1.5 mm of air around it; it runs into the
    # header slot, the heatsink ends that close to the pins.
    s = s.cut(box(SINK_X[0] - 1.5, SINK_X[1] + 1.5, SINK_Y[0] - 1.5,
                  HEADER_Y[0], z - 1, z + LID_T + 1))
    # Vents over the wireless module.
    for i in range(3):
        x = 38.0 + 5.0 * i
        s = s.cut(box(x - 1.0, x + 1.0, 6.0, 20.0, z - 1, z + LID_T + 1))
    return s


def stack():
    """Block model of the boards, for checking the openings."""
    parts = {}
    for name, top, w in (("PoeBoard", POE_TOP, HAT_W),
                         ("HubBoard", HUB_TOP, HAT_W),
                         ("PiZero2W", PI_TOP, PCB_W)):
        parts[name] = rounded(0, PCB_L, 0, w, top - PCB_T, top, 3.0)
    studs = [cyl(2.5, PI_TOP + SCREW_HEAD_H, x, y, 0) for x, y in HOLES]
    parts["Studs"] = studs[0].fuse(studs[1:])
    parts["RJ45"] = box(RJ45_X[0], RJ45_X[1], -0.2, 21.3,
                        POE_TOP, POE_TOP + 13.5)
    ua, ub = HUB_TOP + USB_A_Z[0], HUB_TOP + USB_A_Z[1]
    hub = [
        box(HUB_USB2_X[0], HUB_USB2_X[1], 0.0, 12.2, ua, ub),
        box(HUB_MICRO_X[0], HUB_MICRO_X[1], -0.7, 4.5, HUB_TOP, HUB_TOP + 2.6),
        box(0.0, 12.2, HUB_USB_END_Y[0], HUB_USB_END_Y[1], ua, ub),
        box(PCB_L - 12.2, PCB_L, HUB_USB_END_Y[0], HUB_USB_END_Y[1], ua, ub),
    ]
    parts["HubSockets"] = hub[0].fuse(hub[1:])
    pi = [
        box(PI_HDMI_X - 5.6, PI_HDMI_X + 5.6, -0.5, 7.0, PI_TOP, PI_TOP + 3.2),
        box(PI_USB_X - 3.75, PI_USB_X + 3.75, -1.0, 4.5, PI_TOP, PI_TOP + 2.6),
        box(PI_PWR_X - 3.75, PI_PWR_X + 3.75, -1.0, 4.5, PI_TOP, PI_TOP + 2.6),
        box(-2.3, 12.7, SD_Y[0], SD_Y[1], PI_TOP, PI_TOP + 1.4),
        box(HEADER_X[0], HEADER_X[1], HEADER_Y[0], HEADER_Y[1],
            PI_TOP, PI_TOP + 2.5),
        box(HEADER_X[0] + 0.9, HEADER_X[1] - 0.9, HEADER_Y[0] + 0.9,
            HEADER_Y[1] - 0.9, PI_TOP + 2.5, PI_TOP + 8.5),
        box(SINK_X[0], SINK_X[1], SINK_Y[0], SINK_Y[1],
            PI_TOP, PI_TOP + SINK_Z[1]),
    ]
    parts["PiSockets"] = pi[0].fuse(pi[1:])
    return parts


def make_project(path, base_s, lid_s, boards):
    doc = FreeCAD.newDocument("pi_case")
    case = doc.addObject("App::Part", "Case")
    for name, shape in (("CaseBase", base_s), ("CaseLid", lid_s)):
        o = doc.addObject("Part::Feature", name)
        o.Shape = shape
        case.addObject(o)
    grp = doc.addObject("App::Part", "BoardStack")
    for name, shape in boards.items():
        o = doc.addObject("Part::Feature", name)
        o.Shape = shape
        grp.addObject(o)
    doc.recompute()
    doc.saveAs(path)
    print("saved", path, "-", len(doc.Objects), "objects")


def flipped(shape):
    """Turn the part over so its top face lies on the bed."""
    s = shape.copy()
    s.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    s.translate(V(0, 0, -s.BoundBox.ZMin))
    return s


def export(shape, name):
    assert shape.isValid() and len(shape.Solids) == 1, name
    mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.02,
                                  AngularDeflection=math.radians(4))
    path = os.path.join(OUT, name + ".stl")
    mesh.write(path)
    bb = shape.BoundBox
    print("%-16s %5.1f x %5.1f x %5.1f mm  %5.1f cm3  %d facets" % (
        name, bb.XLength, bb.YLength, bb.ZLength, shape.Volume / 1000,
        mesh.CountFacets))


def check(base_s, lid_s, boards):
    """The boards must not touch the case anywhere."""
    for name, shape in boards.items():
        for part, case in (("base", base_s), ("lid", lid_s)):
            if name == "Studs" and part == "lid":
                continue    # the lid posts rest on the screw heads
            v = case.common(shape).Volume
            print("  %-10s vs %-4s overlap %.3f mm3%s" % (
                name, part, v, "  <-- COLLISION" if v > 1e-3 else ""))


os.makedirs(OUT, exist_ok=True)
base_s, lid_s, boards = base(), lid(), stack()
print("levels: PoE top %.1f, hub top %.1f, Pi top %.1f, wall %.1f" % (
    POE_TOP, HUB_TOP, PI_TOP, WALL_H))
export(base_s, "pi_case_base")
export(flipped(lid_s), "pi_case_lid")
check(base_s, lid_s, boards)
make_project(os.path.join(ROOT, "cad", "pi_case.FCStd"), base_s, lid_s, boards)
