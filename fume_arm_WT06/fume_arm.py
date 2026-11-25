# -*- coding: utf-8 -*-
"""Рука-витяжка під полицю Holzmann WT06 — припойна вентиляція.

Дві ланки по 400 мм на трубах Ø20, шарніри M8 з баранцями, телескопічна
трубка Ø16 на кінці та розтруб під гофру Ø50.  Кріпиться до нижньої площини
полиці: z = 0 — це низ полиці, уся рука висить нижче.

Документ плоский: один Part::Feature на кожен екземпляр, геометрія запечена
на своєму місці у зібраному вигляді (як у air75_case.py).  Параметри живуть у
P нижче — змінили значення і перезапустили скрипт.

Друковані деталі: Base, Hub (×2), Elbow, EndPiece, Nozzle, Clip (×8).
Куповане: труба Ø20 2×362 мм, трубка Ø16 420 мм, болт M8×70 ×2, баранці M8 ×2,
шайби + пружинні, шайби тертя PTFE/фетр Ø40 ×2, M5 ×4, M4×30 з нейлоками ×8,
гвинт-барашок M5 + гайка, гвинт M3, гофра Ø50 ~2,5 м, стяжки.

Запускати у FreeCAD (Macro -> Macros... -> Execute, або exec з консолі Python),
щоб разом із документом зберігся і стан виду.
"""

import math
import os

import FreeCAD as App
import Part
from FreeCAD import Vector, Rotation, Placement

DOC_NAME = "fume_arm_WT06"
OUT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
STL_DIR = os.path.join(OUT_DIR, "stl")
STEP_DIR = os.path.join(OUT_DIR, "step")

P = dict(
    # --- ланки ------------------------------------------------------------
    link1=400.0,              # ланка 1, між осями шарнірів
    link2=400.0,              # ланка 2, між осями шарнірів
    tube_d=20.0,              # зовн. діаметр труби ланок
    drop_d=16.0,              # зовн. діаметр вертикальної трубки
    drop_len=420.0,           # довжина трубки Ø16 (купується 400-450)

    # --- гофра ------------------------------------------------------------
    hose_od=60.0,             # зовн. діаметр шланга (Avci Flex Ø50: 60 мм)
    hose_id=49.0,             # штуцер розтруба; внутр. Ø шланга 50 -> слизька
                              # посадка 0,5 мм на бік, буртик Ø51 тримає

    # --- кріплення --------------------------------------------------------
    bolt_d=8.0,               # вісь шарнірів M8
    hex_af=13.0,              # голова M8 під ключ
    hex_h=5.5,                # висота голови M8
    plate_screw=5.0,          # гвинти в полицю M5
    clamp_screw=4.0,          # фіксація труби M4
    thumb_screw=5.0,          # фіксатор телескопа M5
    tol=0.35,                 # зазор посадки

    # --- маточина ---------------------------------------------------------
    hub_d=44.0,
    hub_h=30.0,
    sock_len=40.0,            # глибина гнізда труби
    sock_wall=4.5,            # стінка гнізда

    # --- основа -----------------------------------------------------------
    plate_x=130.0,
    plate_y=100.0,
    plate_t=8.0,
    holes_x=110.0,            # крок отворів M5 по X
    holes_y=80.0,             # крок отворів M5 по Y
    boss_h=20.0,              # висота втулки основи

    # --- кінцева деталь / телескоп ----------------------------------------
    sleeve_h=60.0,

    # --- розтруб ----------------------------------------------------------
    mouth_x=110.0,
    mouth_y=40.0,
    noz_h=60.0,
    noz_w=2.2,                # стінка розтруба
    spig_h=25.0,              # штуцер під гофру

    # --- кліпса гофри -----------------------------------------------------
    clip_w=14.0,
    clip_wall=3.0,
    clips_per_tube=4,

    export_stl=True,
    export_step=True,
)


def derive(p):
    d = dict(p)
    d["sock_r"] = p["tube_d"] / 2.0 + p["sock_wall"]
    d["sock_x0"] = p["hub_d"] / 2.0 - 6.0          # гніздо починається в тілі маточини
    d["bore_x0"] = p["hub_d"] / 2.0 - 3.0          # труба заходить на 3 мм у маточину
    d["bolt_r"] = (p["bolt_d"] + 0.4) / 2.0
    d["sl_r"] = (p["drop_d"] + 12.0) / 2.0         # радіус гільзи телескопа
    d["noz_ly"] = p["mouth_y"] / 2.0 + p["drop_d"] / 2.0 + 3.0   # вісь гільзи розтруба
    d["noz_bore_z"] = p["noz_h"] - 20.0            # де починається отвір під трубку
    d["clip_ring_r"] = (p["hose_od"] + 1.0) / 2.0
    d["nut5_af"] = 8.0 + 0.3                       # гайка М5 DIN934 під ключ + посадка
    d["nut5_slot"] = d["nut5_af"] + 0.2            # проріз, щоб гайка зайшла в пастку
    d["clip_ty"] = d["clip_ring_r"] + p["clip_wall"] + p["tube_d"] / 2.0 + 1.0
    d["tube_len"] = p["link1"] - 2 * d["bore_x0"]  # довжина труби на відріз
    # кліпси мають лягати на вільну трубу, не на гніздо маточини
    d["sock_end"] = d["sock_x0"] + p["sock_len"] + 6.0
    d["clip_inset"] = d["sock_end"] + 8.0 + p["clip_w"] / 2.0

    # --- зібрані положення, z = 0 це низ полиці ---------------------------
    d["z_base"] = -(p["boss_h"] + p["plate_t"])                    # -28
    d["z_hub1"] = d["z_base"] - p["hub_h"] - 0.5                   # -58.5
    d["z_hub2"] = d["z_base"] - 2 * p["hub_h"] - 1.0               # -89
    d["z_tube1"] = d["z_base"] - p["hub_h"] / 2.0 - 0.5            # -43.5
    d["z_tube2"] = d["z_base"] - 1.5 * p["hub_h"] - 1.0            # -74
    d["x_elbow"] = p["link1"]
    d["x_end"] = p["link1"] + p["link2"]
    # гільза телескопа закінчується тут; трубка Ø16 висить із неї вниз
    d["drop_top"] = d["z_hub2"] + (p["sleeve_h"] - (p["sleeve_h"] - p["hub_h"]) / 2.0)
    d["drop_bot"] = d["drop_top"] - p["drop_len"]
    d["z_noz"] = d["drop_bot"] - d["noz_bore_z"]
    return d


# ------------------------------------------------------------------ helpers --

ROT_X = Rotation(Vector(0, 1, 0), 90)    # вісь Z -> +X
ROT_Y = Rotation(Vector(1, 0, 0), -90)   # вісь Z -> +Y


def _put(s, px, py, pz, rot):
    """Спершу поворот навколо початку координат, потім зсув — як у Placement."""
    s.Placement = Placement(Vector(px, py, pz), rot if rot is not None else Rotation())
    return s


def box(sx, sy, sz, px=0.0, py=0.0, pz=0.0, rot=None):
    return _put(Part.makeBox(sx, sy, sz), px, py, pz, rot)


def cyl(r, h, px=0.0, py=0.0, pz=0.0, rot=None):
    return _put(Part.makeCylinder(r, h), px, py, pz, rot)


def cone(r1, r2, h, px=0.0, py=0.0, pz=0.0, rot=None):
    return _put(Part.makeCone(r1, r2, h), px, py, pz, rot)


def hexprism(af, h, px=0.0, py=0.0, pz=0.0, rot=None):
    """Шестигранник під ключ af (між гранями)."""
    rc = af / 2.0 / math.cos(math.radians(30.0))
    pts = [Vector(rc * math.cos(math.radians(60.0 * i)),
                  rc * math.sin(math.radians(60.0 * i)), 0.0) for i in range(6)]
    pts.append(pts[0])
    s = Part.Face(Part.Wire(Part.makePolygon(pts))).extrude(Vector(0, 0, h))
    return _put(s, px, py, pz, rot)


def loft_rect_round(rect_lx, rect_ly, rect_z, circ_r, circ_z, n=64):
    """Прямокутник -> коло.  n-кутник замість кола: лофт стабільніший."""
    rect = Part.makePlane(rect_lx, rect_ly, Vector(-rect_lx / 2.0, -rect_ly / 2.0, rect_z))
    pts = [Vector(circ_r * math.cos(2 * math.pi * i / n),
                  circ_r * math.sin(2 * math.pi * i / n), circ_z) for i in range(n)]
    pts.append(pts[0])
    return Part.makeLoft([rect.OuterWire, Part.Wire(Part.makePolygon(pts))], True, True)


def socket(d, z0):
    """Гніздо труби Ø20 збоку маточини: (що додати, що відняти)."""
    add = [cyl(d["sock_r"], d["sock_len"] + 6.0, d["sock_x0"], 0, z0, ROT_X)]
    rem = [cyl((d["tube_d"] + d["tol"]) / 2.0, d["sock_len"] + 10.0,
               d["bore_x0"], 0, z0, ROT_X)]
    for xe in (d["hub_d"] / 2.0 + 10.0, d["hub_d"] / 2.0 + d["sock_len"] - 10.0):
        rem.append(cyl((d["clamp_screw"] + 0.4) / 2.0, 2 * d["sock_r"] + 4.0,
                       xe, 0, z0 - d["sock_r"] - 2.0))
    return add, rem


def _solid(add, rem):
    s = add[0]
    for a in add[1:]:
        s = s.fuse(a)
    for r in rem:
        s = s.cut(r)
    return s.removeSplitter()


# ------------------------------------------------------------------- parts --

def build_base(d):
    """Пластина в полицю + втулка нижнього шарніра, голова M8 втоплена зверху."""
    add = [box(d["plate_x"], d["plate_y"], d["plate_t"],
               -d["plate_x"] / 2.0 + 20.0, -d["plate_y"] / 2.0, d["boss_h"]),
           cyl(d["hub_d"] / 2.0, d["boss_h"] + 1.0)]
    # чотири ребра від втулки до пластини
    for i, ang in enumerate((0, 90, 180, 270)):
        px = (0.0, 1.0, 0.0, -1.0)[i] * 2.5
        py = (-1.0, 0.0, 1.0, 0.0)[i] * 2.5
        add.append(box(d["hub_d"] / 2.0 + 18.0, 5.0, 9.0, px, py, d["boss_h"] - 8.0,
                       Rotation(Vector(0, 0, 1), ang)))
    rem = [cyl(d["bolt_r"], d["boss_h"] + d["plate_t"] + 20.0, 0, 0, -10.0),
           hexprism(d["hex_af"] + 2 * d["tol"], d["hex_h"] + 0.5, 0, 0,
                    d["boss_h"] + d["plate_t"] - d["hex_h"])]
    for sx in (-1, 1):
        for sy in (-1, 1):
            rem.append(cyl((d["plate_screw"] + 0.4) / 2.0,
                           d["boss_h"] + d["plate_t"] + 10.0,
                           20.0 + sx * d["holes_x"] / 2.0, sy * d["holes_y"] / 2.0, -5.0))
    return _solid(add, rem)


def build_hub(d):
    """Маточина шарніра з гніздом труби; знизу виїмка під шайбу тертя."""
    add = [cyl(d["hub_d"] / 2.0, d["hub_h"])]
    rem = []
    sa, sr = socket(d, d["hub_h"] / 2.0)
    add += sa
    rem += sr
    rem.append(cyl(d["bolt_r"], d["hub_h"] + 20.0, 0, 0, -10.0))
    rem.append(cyl(12.5, 4.0, 0, 0, -1.0))
    return _solid(add, rem)


def build_elbow(d):
    """Лікоть: та сама маточина, але з гніздом під голову M8 зверху."""
    add = [cyl(d["hub_d"] / 2.0, d["hub_h"])]
    rem = []
    sa, sr = socket(d, d["hub_h"] / 2.0)
    add += sa
    rem += sr
    rem.append(cyl(d["bolt_r"], d["hub_h"] + 20.0, 0, 0, -10.0))
    rem.append(hexprism(d["hex_af"] + 2 * d["tol"], d["hex_h"] + 0.5, 0, 0,
                        d["hub_h"] - d["hex_h"]))
    return _solid(add, rem)


def build_end_piece(d):
    """Кінець ланки 2: гільза телескопа Ø16 з баранцем M5 і гайкою в пастці."""
    add = [cyl(d["sl_r"], d["sleeve_h"], 0, 0, -(d["sleeve_h"] - d["hub_h"]) / 2.0),
           cyl(d["hub_d"] * 0.4, d["hub_h"])]
    rem = []
    sa, sr = socket(d, d["hub_h"] / 2.0)
    add += sa
    rem += sr
    add.append(cyl(7.0, 10.0, -d["sl_r"] - 6.0, 0, d["hub_h"] / 2.0, ROT_X))
    rem.append(cyl((d["drop_d"] + 0.5) / 2.0, 300.0, 0, 0, -150.0))
    rem.append(cyl((d["thumb_screw"] + 0.4) / 2.0, 20.0,
                   -d["sl_r"] - 10.0, 0, d["hub_h"] / 2.0, ROT_X))
    rem.append(hexprism(d["nut5_af"], 4.2, -d["sl_r"] - 4.6, 0, d["hub_h"] / 2.0, ROT_X))
    rem.append(box(4.2, d["nut5_slot"] / math.cos(math.radians(30.0)), 30.0,
                   -d["sl_r"] - 4.6, -(d["nut5_slot"] / 2.0) / math.cos(math.radians(30.0)),
                   d["hub_h"] / 2.0))
    return _solid(add, rem)


def build_nozzle(d):
    """Розтруб 110x40 -> штуцер Ø49 під гофру, збоку гільза на трубку Ø16."""
    ly = d["noz_ly"]
    add = [loft_rect_round(d["mouth_x"] + 2 * d["noz_w"], d["mouth_y"] + 2 * d["noz_w"],
                           0.0, d["hose_id"] / 2.0 + 0.3, d["noz_h"] + 0.5),
           cyl(d["hose_id"] / 2.0, d["spig_h"], 0, 0, d["noz_h"]),
           cone(d["hose_id"] / 2.0, d["hose_id"] / 2.0 + 1.0, 4.0, 0, 0,
                d["noz_h"] + d["spig_h"] - 6.0),
           cyl((d["drop_d"] + 7.0) / 2.0, 30.0 + d["spig_h"], 0, ly, d["noz_h"] - 30.0),
           box(12.0, d["drop_d"] / 2.0 + 6.0, 30.0 + d["spig_h"],
               -6.0, d["mouth_y"] / 2.0 - 2.0, d["noz_h"] - 30.0)]
    rem = [loft_rect_round(d["mouth_x"], d["mouth_y"], -0.1,
                           d["hose_id"] / 2.0 - d["noz_w"] - 0.3, d["noz_h"] + 0.5),
           cyl(d["hose_id"] / 2.0 - d["noz_w"], d["spig_h"] + 10.0, 0, 0, d["noz_h"] - 1.0),
           cyl((d["drop_d"] + 0.5) / 2.0, 100.0, 0, ly, d["noz_bore_z"]),
           cyl(1.6, 30.0, 0, ly, d["noz_h"] + d["spig_h"] - 10.0, ROT_X)]
    return _solid(add, rem)


def build_clip(d):
    """Кліпса: кільце на гофру Ø52, защіпка на трубу Ø20, вушка під стяжку."""
    rr = d["clip_ring_r"]
    ty = d["clip_ty"]
    add = [cyl(rr + d["clip_wall"], d["clip_w"]),
           cyl(d["tube_d"] / 2.0 + d["clip_wall"], d["clip_w"], 0, ty, 0),
           box(12.0, d["tube_d"] / 2.0 + d["clip_wall"] + 2.0, d["clip_w"], -6.0, rr, 0)]
    for xe in (-10.0, 2.0):
        add.append(box(8.0, 7.0, d["clip_w"], xe, -rr - d["clip_wall"] - 6.0, 0))
    rem = [cyl(rr, d["clip_w"] + 2.0, 0, 0, -1.0),
           cyl((d["tube_d"] + d["tol"]) / 2.0, d["clip_w"] + 2.0, 0, ty, -1.0),
           box(d["tube_d"] * 0.76, 30.0, d["clip_w"] + 2.0, -d["tube_d"] * 0.38, ty, -1.0),
           box(4.0, d["clip_wall"] + 8.0, d["clip_w"] + 2.0,
               -2.0, -rr - d["clip_wall"] - 7.0, -1.0),
           cyl(1.7, 30.0, -15.0, -rr - d["clip_wall"] - 2.5, d["clip_w"] / 2.0, ROT_X)]
    return _solid(add, rem)


# ------------------------------------------------------------------- output --

# деталь: (колір, поворот навколо X для друку)
LAYOUT = {
    "Base": ((0.16, 0.29, 0.51), 180),      # пластиною на стіл
    "Hub": ((0.16, 0.29, 0.51), 0),         # підтримки лише в гнізді труби
    "Elbow": ((0.16, 0.29, 0.51), 0),
    "EndPiece": ((0.16, 0.29, 0.51), 0),
    "Nozzle": ((0.95, 0.42, 0.11), 0),      # розтрубом на стіл
    "Clip": ((0.95, 0.42, 0.11), 0),        # плоско
}
BOUGHT = (0.45, 0.45, 0.48)                 # труби — куповане, сірим


def assembly(d, parts):
    """[(ім'я, форма, Placement)] — кожен екземпляр на своєму місці."""
    R180 = Rotation(Vector(0, 0, 1), 180)
    out = [
        ("Base", parts["Base"], Placement(Vector(0, 0, d["z_base"]), Rotation())),
        ("Hub1", parts["Hub"], Placement(Vector(0, 0, d["z_hub1"]), Rotation())),
        ("Elbow", parts["Elbow"], Placement(Vector(d["x_elbow"], 0, d["z_hub1"]), R180)),
        ("Hub2", parts["Hub"], Placement(Vector(d["x_elbow"], 0, d["z_hub2"]), Rotation())),
        ("EndPiece", parts["EndPiece"], Placement(Vector(d["x_end"], 0, d["z_hub2"]), R180)),
        ("Nozzle", parts["Nozzle"],
         Placement(Vector(d["x_end"], -d["noz_ly"], d["z_noz"]), Rotation())),
    ]
    # куповані труби ланок і вертикальна трубка телескопа
    out.append(("Tube1", cyl(d["tube_d"] / 2.0, d["tube_len"],
                             d["bore_x0"], 0, d["z_tube1"], ROT_X), Placement()))
    out.append(("Tube2", cyl(d["tube_d"] / 2.0, d["tube_len"],
                             d["x_elbow"] + d["bore_x0"], 0, d["z_tube2"], ROT_X), Placement()))
    out.append(("DropTube", cyl(d["drop_d"] / 2.0, d["drop_len"],
                                d["x_end"], 0, d["drop_bot"]), Placement()))
    # кліпси: гофра йде збоку від труби, вісь кліпси вздовж труби
    n = d["clips_per_tube"]
    k = 1
    for xa, xb, zt in ((0.0, d["x_elbow"], d["z_tube1"]),
                       (d["x_elbow"], d["x_end"], d["z_tube2"])):
        a, b = xa + d["clip_inset"], xb - d["clip_inset"]
        for i in range(n):
            xc = a if n == 1 else a + (b - a) * i / (n - 1.0)
            out.append(("Clip%d" % k, parts["Clip"],
                        Placement(Vector(xc - d["clip_w"] / 2.0, -d["clip_ty"], zt), ROT_X)))
            k += 1
    return out


def main():
    d = derive(P)
    doc = App.getDocument(DOC_NAME) if DOC_NAME in App.listDocuments() \
        else App.newDocument(DOC_NAME)
    for obj in list(doc.Objects):
        doc.removeObject(obj.Name)

    parts = {
        "Base": build_base(d),
        "Hub": build_hub(d),
        "Elbow": build_elbow(d),
        "EndPiece": build_end_piece(d),
        "Nozzle": build_nozzle(d),
        "Clip": build_clip(d),
    }

    for name, shape, pl in assembly(d, parts):
        o = doc.addObject("Part::Feature", name)
        s = shape.copy()
        if not pl.isNull():
            s.Placement = pl.multiply(s.Placement)
        o.Shape = s
    doc.recompute()

    if App.GuiUp:
        import FreeCADGui
        for o in doc.Objects:
            key = o.Name.rstrip("0123456789") or o.Name
            key = {"Hub": "Hub", "Clip": "Clip"}.get(key, key)
            col = LAYOUT[key][0] if key in LAYOUT else BOUGHT
            o.ViewObject.ShapeColor = col
            o.Visibility = True
        FreeCADGui.ActiveDocument.ActiveView.viewIsometric()
        FreeCADGui.SendMsgToActiveView("ViewFit")

    App.setActiveDocument(DOC_NAME)
    doc.saveAs(os.path.join(OUT_DIR, DOC_NAME + ".FCStd"))

    # --- експорт друкованих деталей ---------------------------------------
    for sub in (STL_DIR, STEP_DIR):
        if not os.path.isdir(sub):
            os.makedirs(sub)
    for name, shape in parts.items():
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
            Part.export([tmp], os.path.join(STEP_DIR, name + ".step"))
            doc.removeObject(tmp.Name)
        if P["export_stl"]:
            try:
                import MeshPart
            except ImportError:
                continue
            mesh = MeshPart.meshFromShape(Shape=pr, LinearDeflection=0.08,
                                          AngularDeflection=0.35, Relative=False)
            mesh.write(os.path.join(STL_DIR, name + ".stl"))
    doc.recompute()
    doc.save()

    print("ланки        %.0f + %.0f мм між осями, труби на відріз 2 x %.0f мм"
          % (P["link1"], P["link2"], d["tube_len"]))
    print("виліт        %.0f мм від осі основи до осі телескопа" % d["x_end"])
    print("трубка Ø%.0f  %.0f мм, розтруб висить z %.0f..%.0f (0 = низ полиці)"
          % (P["drop_d"], P["drop_len"], d["z_noz"], d["z_noz"] + P["noz_h"] + P["spig_h"]))
    print("кліпси       %d шт. на дві труби" % (2 * P["clips_per_tube"]))


main()
