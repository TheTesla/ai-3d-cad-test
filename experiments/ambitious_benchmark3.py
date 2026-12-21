"""E16 part 3: Rohrbündel-Wärmetauscher (D8), Flanschkupplung (D9), Lagerbock (D10).

D8 Waermetauscher: 2 Rohrplatten r30 h6 (z0..6, zH-6..H), 1 Zentralrohr + 6 Aussenrohre
   r3 auf Radius 18 (60 deg), 2 Stutzen r5/r3.2 h10 bei (0,+-18) auf der Deckplatte.
D9 Flanschkupplung: 2 Flansche r25 h8 (z0..8, zL-8..L), Nabe r12 ueber z0..L,
   Bohrung r5, Passfeder-Nut 4x7, 4 Schraubenloecher r2.5 auf BC r18 (45+90k).
D10 Lagerbock: Grundplatte 80x26x8, Gehaeuse-Zylinder r18 laengs Y (Laenge 26) bei z=AZ,
   Bohrung r12, 2 Stuetzwangen x=+-8..16, z8..AZ, 2 Montagebohrungen r3.5 bei x=+-28.
Volumes are analytic (trapezoid for the keyway, closed-form integral for rib/housing overlap).
"""
from __future__ import annotations
import json, math, os, shutil, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import complex_benchmark as cb
from oom_guard import run_guarded

TOOLS = cb.TOOLS
RUN_DIR = os.path.join(ROOT, "experiments", "ambitious_runs")
RES = os.path.join(ROOT, "experiments", "results", "ambitious_benchmark3.json")

# ---------------- geometry parameters ----------------
HX = dict(R_PL=30, T_PL=6, H=60, TUBE_R=3, TUBE_RAD=18, NTUBE=6, NOZZ_R=5, NOZZ_IR=3.2,
          NOZZ_H=10, NOZZ_OFF=18)
CP = dict(R_FL=25, T_FL=8, L=20, HUB_R=12, BORE_R=5, KEY_W=4, KEY_EXT=7, BC_R=18,
          BOLT_R=2.5, NB=4)
PB = dict(LX=80, LY=26, BASE_T=8, HOUS_R=18, HOUS_L=26, AXIS_Z=30, BORE_R=12,
          MH_R=3.5, MH_X=28)


def heat_vol(p):
    pi = math.pi
    return (2 * pi * p["R_PL"] ** 2 * p["T_PL"]
            + (1 + p["NTUBE"]) * pi * p["TUBE_R"] ** 2 * (p["H"] - 2 * p["T_PL"])
            + 2 * pi * (p["NOZZ_R"] ** 2 - p["NOZZ_IR"] ** 2) * p["NOZZ_H"]
            - 2 * pi * p["NOZZ_IR"] ** 2 * p["T_PL"])


def _keyway_area(p):
    ys = np.linspace(-p["KEY_W"] / 2, p["KEY_W"] / 2, 4001)
    return float(np.trapezoid(np.maximum(0.0, p["KEY_EXT"] - np.sqrt(np.maximum(0.0, p["BORE_R"] ** 2 - ys ** 2))), ys))


def coup_vol(p):
    pi = math.pi
    return (2 * pi * p["R_FL"] ** 2 * p["T_FL"]
            + pi * p["HUB_R"] ** 2 * (p["L"] - 2 * p["T_FL"])
            - pi * p["BORE_R"] ** 2 * p["L"]
            - _keyway_area(p) * p["L"]
            - p["NB"] * pi * p["BOLT_R"] ** 2 * 2 * p["T_FL"])


def _int_sqrt(a, lo, hi):
    f = lambda x: x / 2 * math.sqrt(a * a - x * x) + a * a / 2 * math.asin(x / a)
    return f(hi) - f(lo)


def pillow_vol(p):
    pi = math.pi
    rib_h = p["AXIS_Z"] - p["BASE_T"]
    rib = 2 * (16 - 8) * p["LY"] * rib_h
    overlap = 2 * p["HOUS_L"] * _int_sqrt(p["HOUS_R"], 8, 16)
    return (p["LX"] * p["LY"] * p["BASE_T"]
            + pi * p["HOUS_R"] ** 2 * p["HOUS_L"]
            - pi * p["BORE_R"] ** 2 * p["HOUS_L"]
            + rib - overlap
            - 2 * pi * p["MH_R"] ** 2 * p["BASE_T"])


PARTS = {
    "D8_waermetauscher": {
        "title": "D8 Rohrbündel-Wärmetauscher (Thermische Verfahrenstechnik)", "short": "D8 Wärmetauscher",
        "discipline": "Thermische Verfahrenstechnik / Apparatebau",
        "desc": "Rohrbündel-Wärmetauscher: 2 Rohrplatten Ø60×6, 7 Rohre Ø6 (1 zentral, 6 auf Teilkreis Ø36), 2 Stutzen Ø10/Ø6,4×10",
        "base": HX, "variant": dict(HX, H=72),
        "bbox": [60, 60, 70], "bbox_variant": [60, 60, 82],
        "vol": heat_vol(HX), "vol_variant": heat_vol(dict(HX, H=72)),
        "res": 0.5, "vol_tol": 0.05,
        "probes": [
            {"p": [25, 0, 3], "want": "solid", "note": "Boden-Rohrplatte"},
            {"p": [25, 0, 57], "want": "solid", "note": "Deckel-Rohrplatte"},
            {"p": [0, 0, 30], "want": "solid", "note": "Zentralrohr"},
            {"p": [18, 0, 30], "want": "solid", "note": "Außenrohr 0°"},
            {"p": [9, 15.59, 30], "want": "solid", "note": "Außenrohr 60°"},
            {"p": [12, 6, 30], "want": "void", "note": "zwischen Rohren"},
            {"p": [0, 18, 65], "want": "void", "note": "Stutzen-Bohrung"},
            {"p": [0, 22.5, 65], "want": "solid", "note": "Stutzen-Wand"},
            {"p": [35, 0, 30], "want": "void", "note": "außen"},
            {"p": [0, 0, -2], "want": "void", "note": "unten"},
            {"p": [0, 0, 62], "want": "void", "note": "über Deckplatte"},
        ],
    },
    "D9_flanschkupplung": {
        "title": "D9 Flanschkupplung (Maschinenelemente/Antriebstechnik)", "short": "D9 Kupplung",
        "discipline": "Maschinenelemente / Welle-Nabe-Verbindung",
        "desc": "Flanschkupplung: 2 Flansche Ø50×8 (Abstand 4), Nabe Ø24×20, Bohrung Ø10 mit Passfeder-Nut 4×7, 4 Schraubenlöcher Ø5 auf Lochkreis Ø36",
        "base": CP, "variant": dict(CP, L=28),
        "bbox": [50, 50, 20], "bbox_variant": [50, 50, 28],
        "vol": coup_vol(CP), "vol_variant": coup_vol(dict(CP, L=28)),
        "res": 0.5, "vol_tol": 0.05,
        "probes": [
            {"p": [20, 0, 4], "want": "solid", "note": "Flansch 1"},
            {"p": [20, 0, 16], "want": "solid", "note": "Flansch 2"},
            {"p": [8, 0, 10], "want": "solid", "note": "Nabe im Spalt"},
            {"p": [8, 0, 4], "want": "solid", "note": "Nabe/Flansch"},
            {"p": [0, 0, 10], "want": "void", "note": "Bohrung"},
            {"p": [6, 0, 10], "want": "void", "note": "Passfeder-Nut"},
            {"p": [18, 0, 4], "want": "solid", "note": "Flansch zwischen Schraubenlöchern"},
            {"p": [12.73, 12.73, 4], "want": "void", "note": "Schraubenloch 45° Flansch 1"},
            {"p": [12.73, 12.73, 16], "want": "void", "note": "Schraubenloch 45° Flansch 2"},
            {"p": [0, 0, -2], "want": "void", "note": "unten"},
            {"p": [0, 0, 22], "want": "void", "note": "oben"},
            {"p": [30, 0, 10], "want": "void", "note": "außen"},
        ],
    },
    "D10_lagerbock": {
        "title": "D10 Stehlager — Lagerbock (Maschinenelemente/Spanntechnik)", "short": "D10 Lagerbock",
        "discipline": "Maschinenelemente / Lagerungen",
        "desc": "Stehlager: Grundplatte 80×26×8, Gehäusezylinder Ø36×26 (Achse Y, z=30), Bohrung Ø24, 2 Stützwangen 8×26×22, 2 Montagebohrungen Ø7",
        "base": PB, "variant": dict(PB, AXIS_Z=34),
        "bbox": [80, 26, 48], "bbox_variant": [80, 26, 52],
        "vol": pillow_vol(PB), "vol_variant": pillow_vol(dict(PB, AXIS_Z=34)),
        "res": 0.5, "vol_tol": 0.05,
        "probes": [
            {"p": [20, 0, 4], "want": "solid", "note": "Grundplatte"},
            {"p": [0, 0, 45], "want": "solid", "note": "Gehäusedeckel"},
            {"p": [15, 0, 30], "want": "solid", "note": "Gehäusewand"},
            {"p": [0, 0, 30], "want": "void", "note": "Lagerbohrung"},
            {"p": [12, 0, 14], "want": "solid", "note": "Stützwange rechts"},
            {"p": [-12, 0, 14], "want": "solid", "note": "Stützwange links"},
            {"p": [28, 0, 4], "want": "void", "note": "Montagebohrung rechts"},
            {"p": [-28, 0, 4], "want": "void", "note": "Montagebohrung links"},
            {"p": [0, 0, 10], "want": "void", "note": "Freiraum unter Gehäuse"},
            {"p": [0, 20, 4], "want": "void", "note": "neben Grundplatte"},
            {"p": [0, 0, 50], "want": "void", "note": "über Gehäuse"},
            {"p": [0, 0, -2], "want": "void", "note": "unten"},
        ],
    },
}


# ---------------- D8 Waermetauscher ----------------
def code_heat(tool, p, res):
    R, T, H, TR, RAD, NT = p["R_PL"], p["T_PL"], p["H"], p["TUBE_R"], p["TUBE_RAD"], p["NTUBE"]
    NR, NIR, NH, NOFF = p["NOZZ_R"], p["NOZZ_IR"], p["NOZZ_H"], p["NOZZ_OFF"]
    tube_pos = [(0.0, 0.0)] + [(RAD * math.cos(k * 2 * math.pi / NT), RAD * math.sin(k * 2 * math.pi / NT)) for k in range(NT)]
    if tool == "openscad":
        tubes = "\n".join(f"    translate([{x}, {y}, {T}]) cylinder(h={H-2*T}, r={TR});" for x, y in tube_pos)
        noz = "\n".join(f"    translate([0, {s*NOFF}, {H}]) cylinder(h={NH}, r={NR});" for s in (1, -1))
        cuts = "\n".join(f"  translate([0, {s*NOFF}, {H-T-1}]) cylinder(h={T+NH+2}, r={NIR});" for s in (1, -1))
        return "part.scad", f"""$fn=64;
difference() {{
  union() {{
    cylinder(h={T}, r={R});
    translate([0,0,{H-T}]) cylinder(h={T}, r={R});
{tubes}
{noz}
  }}
{cuts}
}}
"""
    if tool == "cadquery":
        tb = "\n".join(f"part = part.fuse(cq.Solid.makeCylinder({TR},{H-2*T},cq.Vector({x},{y},{T}),cq.Vector(0,0,1)))" for x, y in tube_pos)
        nz = "\n".join(f"part = part.fuse(cq.Solid.makeCylinder({NR},{NH},cq.Vector(0,{s*NOFF},{H}),cq.Vector(0,0,1)))" for s in (1, -1))
        ct = "\n".join(f"part = part.cut(cq.Solid.makeCylinder({NIR},{T+NH+2},cq.Vector(0,{s*NOFF},{H-T-1}),cq.Vector(0,0,1)))" for s in (1, -1))
        return "part.py", f"""import cadquery as cq
part = cq.Solid.makeCylinder({R},{T},cq.Vector(0,0,0),cq.Vector(0,0,1))
part = part.fuse(cq.Solid.makeCylinder({R},{T},cq.Vector(0,0,{H-T}),cq.Vector(0,0,1)))
{tb}
{nz}
{ct}
part = part.clean()
cq.exporters.export(part,"out.stl")
"""
    if tool == "build123d":
        tb = "\n".join(f"part += Pos({x},{y},{T}) * Cylinder({TR},{H-2*T},align=(Align.CENTER,Align.CENTER,Align.MIN))" for x, y in tube_pos)
        nz = "\n".join(f"part += Pos(0,{s*NOFF},{H}) * Cylinder({NR},{NH},align=(Align.CENTER,Align.CENTER,Align.MIN))" for s in (1, -1))
        ct = "\n".join(f"part -= Pos(0,{s*NOFF},{H-T-1}) * Cylinder({NIR},{T+NH+2},align=(Align.CENTER,Align.CENTER,Align.MIN))" for s in (1, -1))
        return "part.py", f"""from build123d import *
part = Cylinder({R},{T},align=(Align.CENTER,Align.CENTER,Align.MIN))
part += Pos(0,0,{H-T}) * Cylinder({R},{T},align=(Align.CENTER,Align.CENTER,Align.MIN))
{tb}
{nz}
{ct}
part = part.clean()
export_stl(part,"out.stl")
"""
    if tool == "freecad":
        tb = "\n".join(f"part = part.fuse(Part.makeCylinder({TR},{H-2*T},App.Vector({x},{y},{T}),App.Vector(0,0,1)))" for x, y in tube_pos)
        nz = "\n".join(f"part = part.fuse(Part.makeCylinder({NR},{NH},App.Vector(0,{s*NOFF},{H}),App.Vector(0,0,1)))" for s in (1, -1))
        ct = "\n".join(f"part = part.cut(Part.makeCylinder({NIR},{T+NH+2},App.Vector(0,{s*NOFF},{H-T-1}),App.Vector(0,0,1)))" for s in (1, -1))
        return "part.py", f"""import FreeCAD as App, Part
part = Part.makeCylinder({R},{T},App.Vector(0,0,0),App.Vector(0,0,1))
part = part.fuse(Part.makeCylinder({R},{T},App.Vector(0,0,{H-T}),App.Vector(0,0,1)))
{tb}
{nz}
{ct}
part = part.removeSplitter()
part.exportStl("out.stl")
"""
    if tool == "solidcraft":
        tb = "\n".join(f"    d.cmd.solid.cylinder(radius={TR}, height={H-2*T}, base=[{x},{y},{T}], axis=\"Z\", operation=\"join\", targets=[\"Part\"])" for x, y in tube_pos)
        nz = "\n".join(f"    d.cmd.solid.cylinder(radius={NR}, height={NH}, base=[0,{s*NOFF},{H}], axis=\"Z\", operation=\"join\", targets=[\"Part\"])" for s in (1, -1))
        ct = "\n".join(f"    d.cmd.solid.cylinder(radius={NIR}, height={T+NH+2}, base=[0,{s*NOFF},{H-T-1}], axis=\"Z\", operation=\"cut\", targets=[\"Part\"])" for s in (1, -1))
        return "part.py", f"""import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.cylinder(radius={R}, height={T}, base=[0,0,0], axis="Z", body_name="Part")
    d.cmd.solid.cylinder(radius={R}, height={T}, base=[0,0,{H-T}], axis="Z", operation="join", targets=["Part"])
{tb}
{nz}
{ct}
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
    if tool in ("xyzcadrs", "xyzcadrs_fuzzyometry"):
        head = "from numba import njit\n" + ("from fuzzyometry import bodies as fzb\n" if tool.endswith("fuzzyometry") else "") + "from xyzcadrs import render_and_save\nimport math\n"
        return "part.py", head + f"""R={R}; T={T}; H={H}; TR={TR}; RAD={RAD}; NT={NT}; NR={NR}; NIR={NIR}; NH={NH}; NOFF={NOFF}
@njit
def field(p):
    x,y,z,par = p
    if x < -R-2 or x > R+2 or y < -R-2 or y > R+2 or z < -2 or z > H+NH+2:
        return 0
    r2 = x*x + y*y
    solid = (r2 <= R*R) and ((0 <= z <= T) or (H-T <= z <= H))
    if (not solid) and (T <= z <= H-T) and (r2 <= RAD*RAD + TR*TR + 2*RAD*TR):
        if r2 <= TR*TR:
            solid = True
        else:
            for k in range(NT):
                a = k * 6.283185307179586 / NT
                dx = x - RAD*math.cos(a); dy = y - RAD*math.sin(a)
                if dx*dx + dy*dy <= TR*TR:
                    solid = True; break
    if (not solid) and (H <= z <= H+NH):
        for k in range(2):
            cy = (1 if k == 0 else -1) * NOFF
            if (x*x + (y-cy)*(y-cy)) <= NR*NR:
                solid = True; break
    if not solid:
        return 0
    if (H-T-1 <= z <= H+NH+1):
        for k in range(2):
            cy = (1 if k == 0 else -1) * NOFF
            if (x*x + (y-cy)*(y-cy)) <= NIR*NIR:
                return 0
    return 1
render_and_save(field, "out.stl", {res})
"""
    raise ValueError(tool)


# ---------------- D9 Flanschkupplung ----------------
def code_coupling(tool, p, res):
    RF, TF, L, HR, BR, KW, KE, BC, BT, NB = (p[k] for k in ("R_FL", "T_FL", "L", "HUB_R", "BORE_R", "KEY_W", "KEY_EXT", "BC_R", "BOLT_R", "NB"))
    bolts = [(BC * math.cos(math.radians(45 + 360.0 / NB * k)), BC * math.sin(math.radians(45 + 360.0 / NB * k))) for k in range(NB)]
    if tool == "openscad":
        bl = "\n".join(f"  translate([{x}, {y}, -1]) cylinder(h={2*TF+2}, r={BT});" for x, y in bolts)
        return "part.scad", f"""$fn=64;
difference() {{
  union() {{
    cylinder(h={TF}, r={RF});
    translate([0,0,{L-TF}]) cylinder(h={TF}, r={RF});
    cylinder(h={L}, r={HR});
  }}
  translate([0,0,-1]) cylinder(h={L}+2, r={BR});
  translate([0,-{KW}/2,-1]) cube([{KE}, {KW}, {L}+2]);
{bl}
}}
"""
    if tool == "cadquery":
        bl = "\n".join(f"part = part.cut(cq.Solid.makeCylinder({BT},{2*TF+2},cq.Vector({x},{y},-1),cq.Vector(0,0,1)))" for x, y in bolts)
        return "part.py", f"""import cadquery as cq
part = cq.Solid.makeCylinder({RF},{TF},cq.Vector(0,0,0),cq.Vector(0,0,1))
part = part.fuse(cq.Solid.makeCylinder({RF},{TF},cq.Vector(0,0,{L-TF}),cq.Vector(0,0,1)))
part = part.fuse(cq.Solid.makeCylinder({HR},{L},cq.Vector(0,0,0),cq.Vector(0,0,1)))
part = part.cut(cq.Solid.makeCylinder({BR},{L}+2,cq.Vector(0,0,-1),cq.Vector(0,0,1)))
part = part.cut(cq.Solid.makeBox({KE},{KW},{L}+2,cq.Vector(0,-{KW}/2,-1)))
{bl}
part = part.clean()
cq.exporters.export(part,"out.stl")
"""
    if tool == "build123d":
        bl = "\n".join(f"part -= Pos({x},{y},-1) * Cylinder({BT},{2*TF+2},align=(Align.CENTER,Align.CENTER,Align.MIN))" for x, y in bolts)
        return "part.py", f"""from build123d import *
part = Cylinder({RF},{TF},align=(Align.CENTER,Align.CENTER,Align.MIN))
part += Pos(0,0,{L-TF}) * Cylinder({RF},{TF},align=(Align.CENTER,Align.CENTER,Align.MIN))
part += Cylinder({HR},{L},align=(Align.CENTER,Align.CENTER,Align.MIN))
part -= Pos(0,0,-1) * Cylinder({BR},{L}+2,align=(Align.CENTER,Align.CENTER,Align.MIN))
part -= Pos(0,-{KW}/2,-1) * Box({KE},{KW},{L}+2,align=(Align.MIN,Align.MIN,Align.MIN))
{bl}
part = part.clean()
export_stl(part,"out.stl")
"""
    if tool == "freecad":
        bl = "\n".join(f"part = part.cut(Part.makeCylinder({BT},{2*TF+2},App.Vector({x},{y},-1),App.Vector(0,0,1)))" for x, y in bolts)
        return "part.py", f"""import FreeCAD as App, Part
part = Part.makeCylinder({RF},{TF},App.Vector(0,0,0),App.Vector(0,0,1))
part = part.fuse(Part.makeCylinder({RF},{TF},App.Vector(0,0,{L-TF}),App.Vector(0,0,1)))
part = part.fuse(Part.makeCylinder({HR},{L},App.Vector(0,0,0),App.Vector(0,0,1)))
part = part.cut(Part.makeCylinder({BR},{L}+2,App.Vector(0,0,-1),App.Vector(0,0,1)))
part = part.cut(Part.makeBox({KE},{KW},{L}+2,App.Vector(0,-{KW}/2,-1)))
{bl}
part = part.removeSplitter()
part.exportStl("out.stl")
"""
    if tool == "solidcraft":
        bl = "\n".join(f"    d.cmd.solid.cylinder(radius={BT}, height={2*TF+2}, base=[{x},{y},-1], axis=\"Z\", operation=\"cut\", targets=[\"Part\"])" for x, y in bolts)
        return "part.py", f"""import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.cylinder(radius={RF}, height={TF}, base=[0,0,0], axis="Z", body_name="Part")
    d.cmd.solid.cylinder(radius={RF}, height={TF}, base=[0,0,{L-TF}], axis="Z", operation="join", targets=["Part"])
    d.cmd.solid.cylinder(radius={HR}, height={L}, base=[0,0,0], axis="Z", operation="join", targets=["Part"])
    d.cmd.solid.cylinder(radius={BR}, height={L}+2, base=[0,0,-1], axis="Z", operation="cut", targets=["Part"])
    d.cmd.solid.box(length={KE}, width={KW}, height={L}+2, corner=[0,-{KW}/2,-1], operation="cut", targets=["Part"])
{bl}
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
    if tool in ("xyzcadrs", "xyzcadrs_fuzzyometry"):
        head = "from numba import njit\n" + ("from fuzzyometry import bodies as fzb\n" if tool.endswith("fuzzyometry") else "") + "from xyzcadrs import render_and_save\nimport math\n"
        return "part.py", head + f"""RF={RF}; TF={TF}; L={L}; HR={HR}; BR={BR}; KW={KW}; KE={KE}; BC={BC}; BT={BT}; NB={NB}
@njit
def field(p):
    x,y,z,par = p
    if x < -RF-2 or x > RF+2 or y < -RF-2 or y > RF+2 or z < -2 or z > L+2:
        return 0
    r2 = x*x + y*y
    solid = ((r2 <= RF*RF) and ((0 <= z <= TF) or (L-TF <= z <= L))) or ((r2 <= HR*HR) and (0 <= z <= L))
    if not solid:
        return 0
    if (r2 <= BR*BR) and (-1 <= z <= L+1):
        return 0
    if (0 <= x <= KE) and (abs(y) <= KW/2) and (-1 <= z <= L+1):
        return 0
    for k in range(NB):
        a = (45.0 + k*360.0/NB) * 0.017453292519943295
        cx = BC*math.cos(a); cy = BC*math.sin(a)
        if ((x-cx)*(x-cx)+(y-cy)*(y-cy) <= BT*BT) and ((-1 <= z <= TF+1) or (L-TF-1 <= z <= L+1)):
            return 0
    return 1
render_and_save(field, "out.stl", {res})
"""
    raise ValueError(tool)


# ---------------- D10 Lagerbock ----------------
def code_pillow(tool, p, res):
    LX, LY, BT, HR, HL, AZ, BR, MHR, MHX = (p[k] for k in ("LX", "LY", "BASE_T", "HOUS_R", "HOUS_L", "AXIS_Z", "BORE_R", "MH_R", "MH_X"))
    if tool == "openscad":
        return "part.scad", f"""$fn=64;
difference() {{
  union() {{
    translate([-{LX/2}, -{LY/2}, 0]) cube([{LX}, {LY}, {BT}]);
    translate([0, 0, {AZ}]) rotate([90,0,0]) cylinder(h={HL}, r={HR}, center=true);
    translate([8, -{LY/2}, {BT}]) cube([8, {LY}, {AZ-BT}]);
    translate([-16, -{LY/2}, {BT}]) cube([8, {LY}, {AZ-BT}]);
  }}
  translate([0, 0, {AZ}]) rotate([90,0,0]) cylinder(h={HL}+4, r={BR}, center=true);
  translate([{MHX}, 0, -1]) cylinder(h={BT}+2, r={MHR});
  translate([-{MHX}, 0, -1]) cylinder(h={BT}+2, r={MHR});
}}
"""
    if tool == "cadquery":
        return "part.py", f"""import cadquery as cq
part = cq.Solid.makeBox({LX},{LY},{BT},cq.Vector(-{LX/2},-{LY/2},0))
part = part.fuse(cq.Solid.makeCylinder({HR},{HL},cq.Vector(0,-{HL/2},{AZ}),cq.Vector(0,1,0)))
part = part.fuse(cq.Solid.makeBox(8,{LY},{AZ-BT},cq.Vector(8,-{LY/2},{BT})))
part = part.fuse(cq.Solid.makeBox(8,{LY},{AZ-BT},cq.Vector(-16,-{LY/2},{BT})))
part = part.cut(cq.Solid.makeCylinder({BR},{HL}+4,cq.Vector(0,-{HL/2}-2,{AZ}),cq.Vector(0,1,0)))
part = part.cut(cq.Solid.makeCylinder({MHR},{BT}+2,cq.Vector({MHX},0,-1),cq.Vector(0,0,1)))
part = part.cut(cq.Solid.makeCylinder({MHR},{BT}+2,cq.Vector(-{MHX},0,-1),cq.Vector(0,0,1)))
part = part.clean()
cq.exporters.export(part,"out.stl")
"""
    if tool == "build123d":
        return "part.py", f"""from build123d import *
part = Pos(0,0,0) * Box({LX},{LY},{BT},align=(Align.CENTER,Align.CENTER,Align.MIN))
part += Pos(0,0,{AZ}) * Rot(90,0,0) * Cylinder({HR},{HL})
part += Pos(8+4,0,{BT}) * Box(8,{LY},{AZ-BT},align=(Align.CENTER,Align.CENTER,Align.MIN))
part += Pos(-12,0,{BT}) * Box(8,{LY},{AZ-BT},align=(Align.CENTER,Align.CENTER,Align.MIN))
part -= Pos(0,0,{AZ}) * Rot(90,0,0) * Cylinder({BR},{HL}+4)
part -= Pos({MHX},0,-1) * Cylinder({MHR},{BT}+2,align=(Align.CENTER,Align.CENTER,Align.MIN))
part -= Pos(-{MHX},0,-1) * Cylinder({MHR},{BT}+2,align=(Align.CENTER,Align.CENTER,Align.MIN))
part = part.clean()
export_stl(part,"out.stl")
"""
    if tool == "freecad":
        return "part.py", f"""import FreeCAD as App, Part
part = Part.makeBox({LX},{LY},{BT},App.Vector(-{LX/2},-{LY/2},0))
part = part.fuse(Part.makeCylinder({HR},{HL},App.Vector(0,-{HL/2},{AZ}),App.Vector(0,1,0)))
part = part.fuse(Part.makeBox(8,{LY},{AZ-BT},App.Vector(8,-{LY/2},{BT})))
part = part.fuse(Part.makeBox(8,{LY},{AZ-BT},App.Vector(-16,-{LY/2},{BT})))
part = part.cut(Part.makeCylinder({BR},{HL}+4,App.Vector(0,-{HL/2}-2,{AZ}),App.Vector(0,1,0)))
part = part.cut(Part.makeCylinder({MHR},{BT}+2,App.Vector({MHX},0,-1),App.Vector(0,0,1)))
part = part.cut(Part.makeCylinder({MHR},{BT}+2,App.Vector(-{MHX},0,-1),App.Vector(0,0,1)))
part = part.removeSplitter()
part.exportStl("out.stl")
"""
    if tool == "solidcraft":
        return "part.py", f"""import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.box(length={LX}, width={LY}, height={BT}, corner=[-{LX/2},-{LY/2},0], body_name="Part")
    d.cmd.solid.cylinder(radius={HR}, height={HL}, base=[0,-{HL/2},{AZ}], axis="Y", operation="join", targets=["Part"])
    d.cmd.solid.box(length=8, width={LY}, height={AZ-BT}, corner=[8,-{LY/2},{BT}], operation="join", targets=["Part"])
    d.cmd.solid.box(length=8, width={LY}, height={AZ-BT}, corner=[-16,-{LY/2},{BT}], operation="join", targets=["Part"])
    d.cmd.solid.cylinder(radius={BR}, height={HL}+4, base=[0,-{HL/2}-2,{AZ}], axis="Y", operation="cut", targets=["Part"])
    d.cmd.solid.cylinder(radius={MHR}, height={BT}+2, base=[{MHX},0,-1], axis="Z", operation="cut", targets=["Part"])
    d.cmd.solid.cylinder(radius={MHR}, height={BT}+2, base=[-{MHX},0,-1], axis="Z", operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
    if tool in ("xyzcadrs", "xyzcadrs_fuzzyometry"):
        head = "from numba import njit\n" + ("from fuzzyometry import bodies as fzb\n" if tool.endswith("fuzzyometry") else "") + "from xyzcadrs import render_and_save\nimport math\n"
        return "part.py", head + f"""LX={LX}; LY={LY}; BT={BT}; HR={HR}; HL={HL}; AZ={AZ}; BR={BR}; MHR={MHR}; MHX={MHX}
@njit
def field(p):
    x,y,z,par = p
    if x < -LX/2-2 or x > LX/2+2 or y < -LY/2-2 or y > LY/2+2 or z < -2 or z > AZ+HR+2:
        return 0
    solid = (abs(x) <= LX/2) and (abs(y) <= LY/2) and (0 <= z <= BT)
    if (not solid) and (abs(y) <= HL/2) and ((x*x + (z-AZ)*(z-AZ)) <= HR*HR):
        solid = True
    if (not solid) and (abs(y) <= LY/2) and (8 <= abs(x) <= 16) and (BT <= z <= AZ):
        solid = True
    if not solid:
        return 0
    if (abs(y) <= HL/2+1) and ((x*x + (z-AZ)*(z-AZ)) <= BR*BR):
        return 0
    if ((-1 <= z <= BT+1)) and ((abs(x-MHX) <= MHR) or (abs(x+MHX) <= MHR)):
        if ((x-MHX)*(x-MHX) + y*y <= MHR*MHR) or ((x+MHX)*(x+MHX) + y*y <= MHR*MHR):
            return 0
    return 1
render_and_save(field, "out.stl", {res})
"""
    raise ValueError(tool)


CODE_FUN = {"D8_waermetauscher": code_heat, "D9_flanschkupplung": code_coupling, "D10_lagerbock": code_pillow}
ENV_EXTRA = {"freecad": {"QT_QPA_PLATFORM": "offscreen"}}


def cmd_for(tool, fn):
    if tool == "openscad":
        return ["tools/squashfs-root/AppRun", "-o", "out.stl", fn]
    if tool == "freecad":
        return ["tools/conda-cad/bin/freecadcmd", fn]
    return [".venv/bin/python", fn]


def run_one(part_id, tool, variant, tag, timeout=300):
    spec = PARTS[part_id]
    p = spec["variant"] if variant else spec["base"]
    fn, code = CODE_FUN[part_id](tool, p, spec["res"])
    wdir = os.path.join(RUN_DIR, part_id, tool, tag)
    if os.path.exists(wdir):
        shutil.rmtree(wdir)
    os.makedirs(wdir, exist_ok=True)
    open(os.path.join(wdir, fn), "w").write(code)
    cmd = cmd_for(tool, fn)
    cmd = [os.path.join(ROOT, cmd[0]) if os.path.exists(os.path.join(ROOT, cmd[0])) else cmd[0]] + cmd[1:]
    env = os.environ.copy(); env.update(ENV_EXTRA.get(tool, {}))
    r = run_guarded(cmd, cwd=wdir, env=env, timeout_s=timeout, max_rss_mb=3200)
    stl = os.path.join(wdir, "out.stl")
    val = cb.validate(stl, spec, variant)
    return {"part": part_id, "tool": tool, "variant": variant, "tag": tag,
            "exit_code": r.get("exit_code"), "time_s": r.get("time_s"),
            "peak_rss_mb": r.get("peak_rss_mb"), "guard": r.get("guard"),
            "loc": len([l for l in code.splitlines() if l.strip()]), "val": val}


def main(argv):
    only_parts = [a for a in argv if a in PARTS] or list(PARTS)
    only_tools = [a for a in argv if a in TOOLS] or TOOLS
    prev = {}
    if os.path.exists(RES):
        try:
            for rec in json.load(open(RES))["records"]:
                prev[(rec["part"], rec["tool"])] = rec
        except Exception:
            prev = {}
    for part_id in only_parts:
        for tool in only_tools:
            print(f"=== {part_id} / {tool}", flush=True)
            recs = [run_one(part_id, tool, False, f"base_{i}") for i in range(2)]
            rv = run_one(part_id, tool, True, "variant")
            for i, r in enumerate(recs):
                v = r["val"]
                print(f"  base_{i}: exit={r['exit_code']} t={r['time_s']} rss={r['peak_rss_mb']} wt={v.get('watertight')} "
                      f"comp={v.get('components')} probe={v.get('probe_acc')} vol={v.get('volume_err_rel')} bbox={v.get('bbox_err_mm')}", flush=True)
            print(f"  variant: exit={rv['exit_code']} wt={rv['val'].get('watertight')} bbox={rv['val'].get('bbox_err_mm')} vol={rv['val'].get('volume_err_rel')}", flush=True)
            prev[(part_id, tool)] = {"part": part_id, "tool": tool, "base": recs, "variant": rv}
    results = [prev[k] for k in sorted(prev)]
    json.dump({"generated": __import__("datetime").datetime.now().isoformat(timespec="seconds"), "records": results},
              open(RES, "w"), indent=2, ensure_ascii=False)
    print("saved", RES)


if __name__ == "__main__":
    main(sys.argv[1:])
