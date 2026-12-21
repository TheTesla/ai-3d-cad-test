"""E20 — Kompletter Schraubstock (E17-A1, 13 Teile, voller Detailgrad) in allen 7 CAD-Tools.

Alle 13 Teile des Schraubstocks aus experiments/asm_vise.py (CadQuery-B-Rep-Referenz) werden
in den 7 Tools idiomatisch nachgebaut:
  P01 grundkoerper, P02 bewegliche_backe, P03 mutter, P04 spindel, P05 handgriff,
  P06/P07 fuehrungsstangen, P08/P09 Spannbacken (V-Nuten, Senkbohrungen), P10-P13 Schrauben.
Je Teil: Build (Exit-Code, Zeit, Peak-RSS, LOC), Validierung (wasserdicht, 1 Körper, Punktproben,
Volumen, Bbox) gegen die B-Rep-Referenz aus experiments/results/asm_vise.json.
Zusätzlich wird die komplette Baugruppe je Tool im Zustand geschlossen/30 mm/60 mm mit denselben
Posen wie asm_vise montiert und dasselbe exakte Boolesche Interferenzverfahren (manifold3d)
angewandt. Ergebnisse: experiments/results/e20_vise_all_tools.json.
CLI: python experiments/e20_vise_all_tools.py [PARTS...] [TOOLS...] [assembly] [--force]
"""
from __future__ import annotations
import json, os, shutil, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import complex_benchmark as cb
import e18_e17_tool_matrix as e18
from oom_guard import run_guarded

TOOLS = cb.TOOLS
RUN_DIR = os.path.join(ROOT, "experiments", "e20_runs")
RES = os.path.join(ROOT, "experiments", "results", "e20_vise_all_tools.json")
ENV_EXTRA = {"freecad": {"QT_QPA_PLATFORM": "offscreen"}}

_REF = json.load(open(os.path.join(ROOT, "experiments", "results", "asm_vise.json")))


def _ref(name):
    p = _REF["parts"][name]
    return p["volume_mm3"], p["bbox"]


def _spec(name, short, desc, kind, probes, tol, res):
    vol, bbox = _ref(name)
    return dict(short=short, desc=desc, kind=kind, probes=probes, vol=vol, bbox=bbox,
                vol_tol=tol, res=res)


# ------------------------------------------------------------------ part specs (13 parts)
PROBES = {
    "koerper": e18.PARTS["E1_schraubstock_koerper"]["probes"],
    "backe_beweglich": [
        {"p": [13, 0, 60], "want": "solid", "note": "bewegliche Backe oben"},
        {"p": [13, 42, 30], "want": "solid", "note": "Backe seitlich"},
        {"p": [13, -38, 30], "want": "solid", "note": "Backe seitlich"},
        {"p": [13, 15, 60], "want": "solid", "note": "Backe oben seitlich"},
        {"p": [13, 32, 7.8], "want": "void", "note": "Führungsbohrung"},
        {"p": [13, -32, 7.8], "want": "void", "note": "Führungsbohrung"},
        {"p": [13, 0, 32.8], "want": "void", "note": "Spindelbohrung"},
        {"p": [13, 30, 39.8], "want": "void", "note": "Gewindebohrung M6"},
        {"p": [13, 0, 75], "want": "void", "note": "über Backe"},
        {"p": [13, 49, 10], "want": "void", "note": "seitlich außen"},
        {"p": [-2, 0, 10], "want": "void", "note": "vor Backe"},
    ],
    "mutter": [
        {"p": [8, 11, 0], "want": "solid", "note": "Mutterwand"},
        {"p": [8, -11, 0], "want": "solid", "note": "Mutterwand"},
        {"p": [8, 0, 11], "want": "solid", "note": "Mutterwand"},
        {"p": [8, 9, -9], "want": "solid", "note": "Mutterwand diagonal"},
        {"p": [8, 0, 0], "want": "void", "note": "Kernbohrung"},
        {"p": [8, 5, 5], "want": "void", "note": "Kernbohrung"},
        {"p": [8, 16, 0], "want": "void", "note": "seitlich außen"},
        {"p": [-1, 10, 0], "want": "void", "note": "vor Mutter"},
        {"p": [8, 0, 16], "want": "void", "note": "über Mutter"},
    ],
    "spindel": [
        {"p": [-50, 0, 0], "want": "solid", "note": "Schaft"},
        {"p": [30, 0, 12], "want": "solid", "note": "Bund"},
        {"p": [40, 0, 6], "want": "solid", "note": "Schaft neben Bohrung"},
        {"p": [-90, 3, 0], "want": "solid", "note": "Schaftende"},
        {"p": [40, 0, 0], "want": "void", "note": "Handgriffbohrung"},
        {"p": [40, -5, 4], "want": "void", "note": "Handgriffbohrung"},
        {"p": [30, 0, 14], "want": "void", "note": "außerhalb Bund"},
        {"p": [-96, 0, 0], "want": "void", "note": "vor Spindel"},
        {"p": [46, 0, 0], "want": "void", "note": "hinter Spindel"},
        {"p": [0, 10, 0], "want": "void", "note": "über Schaft"},
    ],
    "handgriff": [
        {"p": [0, 0, 0], "want": "solid", "note": "Griffmitte"},
        {"p": [0, 70, 0], "want": "solid", "note": "Endknauf oben"},
        {"p": [0, -70, 0], "want": "solid", "note": "Endknauf unten"},
        {"p": [0, 72, 6], "want": "solid", "note": "Endknauf Rand"},
        {"p": [4, 50, 0], "want": "solid", "note": "Griffschaft"},
        {"p": [0, 50, 6], "want": "void", "note": "über Schaft"},
        {"p": [0, 72, 8.5], "want": "void", "note": "außerhalb Knauf"},
        {"p": [0, 80, 0], "want": "void", "note": "über Griff"},
        {"p": [8, 70, 0], "want": "void", "note": "außerhalb Knauf"},
    ],
    "stange": [
        {"p": [70, 0, 0], "want": "solid", "note": "Stange Mitte"},
        {"p": [10, 3, 0], "want": "solid", "note": "Stange"},
        {"p": [135, 0, 5], "want": "solid", "note": "Stange Ende"},
        {"p": [70, 0, 7.5], "want": "void", "note": "über Stange"},
        {"p": [70, 8, 0], "want": "void", "note": "seitlich außen"},
        {"p": [70, 7, 7], "want": "void", "note": "diagonal außen"},
        {"p": [142, 0, 0], "want": "void", "note": "hinter Stange"},
        {"p": [-2, 0, 0], "want": "void", "note": "vor Stange"},
    ],
    "backe": [
        {"p": [-3, 20, 10], "want": "solid", "note": "Platte"},
        {"p": [-3, 0, 36], "want": "solid", "note": "Platte über Nuten"},
        {"p": [-0.5, 30, 24], "want": "solid", "note": "Platte neben Senkung"},
        {"p": [-3, -38, 5], "want": "solid", "note": "Platte unten seitlich"},
        {"p": [-5.4, 0, 27], "want": "void", "note": "V-Nut 27"},
        {"p": [-5.4, 0, 34], "want": "void", "note": "V-Nut 34"},
        {"p": [-3, 0, 13], "want": "void", "note": "Mittelbohrung"},
        {"p": [-3, 30, 20], "want": "void", "note": "Schraubenbohrung"},
        {"p": [-5.5, 30, 20], "want": "void", "note": "Senkung"},
        {"p": [1, 10, 10], "want": "void", "note": "hinter Platte"},
        {"p": [-7.5, 0, 30], "want": "void", "note": "vor Platte"},
        {"p": [-3, 0, 42], "want": "void", "note": "über Platte"},
    ],
    "schraube": [
        {"p": [5, 0, 0], "want": "solid", "note": "Schaft"},
        {"p": [-2, 0, 4.5], "want": "solid", "note": "Kopf"},
        {"p": [-2, 3, 0], "want": "solid", "note": "Kopf"},
        {"p": [12, 0, 0], "want": "solid", "note": "Schaft Ende"},
        {"p": [-2, 0, 5.8], "want": "void", "note": "über Kopf"},
        {"p": [5, 0, 3.5], "want": "void", "note": "über Schaft"},
        {"p": [14, 0, 0], "want": "void", "note": "hinter Schraube"},
        {"p": [-5, 0, 0], "want": "void", "note": "vor Schraube"},
        {"p": [5, 4, 4], "want": "void", "note": "diagonal außen"},
    ],
}

PARTS = {}
PARTS["P01_grundkoerper"] = _spec("grundkoerper", "P01 Grundkörper",
                                  "Grundplatte 170×90×14 + feste Backe 25×90×84 + Schutzrohr Ø32×65, 7 Bohrungen X, 4 Montagebohrungen Z",
                                  "koerper", PROBES["koerper"], 0.01, 0.6)
PARTS["P02_bewegliche_backe"] = _spec("bewegliche_backe", "P02 Bewegliche Backe",
                                      "Quader 26×90×69,8, 2 Führungsbohrungen Ø14,3, Spindelbohrung Ø17, 2 Gewindebohrungen M6",
                                      "backe_beweglich", PROBES["backe_beweglich"], 0.01, 0.4)
PARTS["P03_mutter"] = _spec("mutter", "P03 Mutter",
                            "Gewindemutter Ø30×16, Kernbohrung Ø16,2", "mutter", PROBES["mutter"], 0.01, 0.3)
PARTS["P04_spindel"] = _spec("spindel", "P04 Spindel",
                             "Schaft Ø16×139, Bund Ø25,6×8, Handgriffbohrung Ø10,5", "spindel", PROBES["spindel"], 0.01, 0.35)
PARTS["P05_handgriff"] = _spec("handgriff", "P05 Handgriff",
                               "Griff Ø10×150 mit Endknäufen Ø15×9", "handgriff", PROBES["handgriff"], 0.015, 0.35)
PARTS["P06_fuehrungsstange_1"] = _spec("fuehrungsstange_1", "P06 Führungsstange 1",
                                       "Führungsstange Ø14×140", "stange", PROBES["stange"], 0.015, 0.35)
PARTS["P07_fuehrungsstange_2"] = _spec("fuehrungsstange_2", "P07 Führungsstange 2",
                                       "Führungsstange Ø14×140", "stange", PROBES["stange"], 0.015, 0.35)
PARTS["P08_backe_fest"] = _spec("backe_fest", "P08 Spannbacke fest",
                                "Platte 6×84×40, 2 V-Nuten (z=27/34), Mittelbohrung Ø17, 2 Senkbohrungen Ø6,4/Ø11", "backe",
                                PROBES["backe"], 0.012, 0.3)
PARTS["P09_backe_bew"] = _spec("backe_bew", "P09 Spannbacke beweglich",
                               "Platte 6×84×40, 2 V-Nuten (z=27/34), Mittelbohrung Ø17, 2 Senkbohrungen Ø6,4/Ø11", "backe",
                               PROBES["backe"], 0.012, 0.3)
for i, nm in enumerate(("schraube_f1", "schraube_f2", "schraube_m1", "schraube_m2")):
    PARTS[f"P{10+i}_{nm}"] = _spec(nm, f"P{10+i} Schraube {nm.split('_')[1]}",
                                   "Zylinderschraube M6×13,5 mit Kopf Ø10,6×4", "schraube", PROBES["schraube"], 0.02, 0.2)

PART_TO_VISE = {"P01_grundkoerper": "grundkoerper", "P02_bewegliche_backe": "bewegliche_backe",
                "P03_mutter": "mutter", "P04_spindel": "spindel", "P05_handgriff": "handgriff",
                "P06_fuehrungsstange_1": "fuehrungsstange_1", "P07_fuehrungsstange_2": "fuehrungsstange_2",
                "P08_backe_fest": "backe_fest", "P09_backe_bew": "backe_bew",
                "P10_schraube_f1": "schraube_f1", "P11_schraube_f2": "schraube_f2",
                "P12_schraube_m1": "schraube_m1", "P13_schraube_m2": "schraube_m2"}


# ------------------------------------------------------------------ code generators
def _xyz_head(tool):
    return "from numba import njit\n" + ("from fuzzyometry import bodies as fzb\n" if tool.endswith("fuzzyometry") else "") + "from xyzcadrs import render_and_save\n"


def code_backe_beweglich(tool):
    if tool == "openscad":
        return "part.scad", """$fn = 64;
difference() {
  translate([0,-45,0]) cube([26,90,69.8]);
  for (sy=[-32,32]) translate([-1,sy,7.8]) rotate([0,90,0]) cylinder(h=28, r=7.15);
  translate([-1,0,32.8]) rotate([0,90,0]) cylinder(h=28, r=8.5);
  for (sy=[-30,30]) translate([-1,sy,39.8]) rotate([0,90,0]) cylinder(h=14.5, r=3.3);
}
"""
    if tool == "cadquery":
        return "part.py", """import cadquery as cq
p = cq.Solid.makeBox(26, 90, 69.8, cq.Vector(0, -45, 0))
for sy in (1, -1):
    p = p.cut(cq.Solid.makeCylinder(7.15, 28, cq.Vector(-1, sy * 32, 7.8), cq.Vector(1, 0, 0)))
p = p.cut(cq.Solid.makeCylinder(8.5, 28, cq.Vector(-1, 0, 32.8), cq.Vector(1, 0, 0)))
for sy in (1, -1):
    p = p.cut(cq.Solid.makeCylinder(3.3, 14.5, cq.Vector(-1, sy * 30, 39.8), cq.Vector(1, 0, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
"""
    if tool == "build123d":
        return "part.py", """from build123d import *
A = (Align.CENTER, Align.CENTER, Align.MIN)
p = Pos(0,-45,0) * Box(26, 90, 69.8, align=(Align.MIN, Align.MIN, Align.MIN))
for sy in (1, -1):
    p -= Pos(-1, sy*32, 7.8) * Rot(0,90,0) * Cylinder(7.15, 28, align=A)
p -= Pos(-1, 0, 32.8) * Rot(0,90,0) * Cylinder(8.5, 28, align=A)
for sy in (1, -1):
    p -= Pos(-1, sy*30, 39.8) * Rot(0,90,0) * Cylinder(3.3, 14.5, align=A)
export_stl(p, "out.stl")
"""
    if tool == "freecad":
        return "part.py", """import FreeCAD as App, Part
p = Part.makeBox(26, 90, 69.8, App.Vector(0, -45, 0))
for sy in (1, -1):
    p = p.cut(Part.makeCylinder(7.15, 28, App.Vector(-1, sy * 32, 7.8), App.Vector(1, 0, 0)))
p = p.cut(Part.makeCylinder(8.5, 28, App.Vector(-1, 0, 32.8), App.Vector(1, 0, 0)))
for sy in (1, -1):
    p = p.cut(Part.makeCylinder(3.3, 14.5, App.Vector(-1, sy * 30, 39.8), App.Vector(1, 0, 0)))
p = p.removeSplitter()
p.exportStl("out.stl")
"""
    if tool == "solidcraft":
        return "part.py", """import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.box(length=26, width=90, height=69.8, corner=[0, -45, 0], body_name="Part")
    for sy in (1, -1):
        d.cmd.solid.cylinder(radius=7.15, height=28, base=[-1, sy*32, 7.8], axis="X", operation="cut", targets=["Part"])
    d.cmd.solid.cylinder(radius=8.5, height=28, base=[-1, 0, 32.8], axis="X", operation="cut", targets=["Part"])
    for sy in (1, -1):
        d.cmd.solid.cylinder(radius=3.3, height=14.5, base=[-1, sy*30, 39.8], axis="X", operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
    if tool in ("xyzcadrs", "xyzcadrs_fuzzyometry"):
        return "part.py", _xyz_head(tool) + """@njit
def field(p):
    x, y, z, par = p
    if x < -2 or x > 27 or y < -46 or y > 46 or z < -1 or z > 71:
        return 0
    if not (0 <= x <= 26 and -45 <= y <= 45 and 0 <= z <= 69.8):
        return 0
    for sy in (32.0, -32.0):
        if (-1 <= x <= 27) and ((y - sy) * (y - sy) + (z - 7.8) * (z - 7.8) <= 51.1225):
            return 0
    if (-1 <= x <= 27) and (y * y + (z - 32.8) * (z - 32.8) <= 72.25):
        return 0
    for sy in (30.0, -30.0):
        if (-1 <= x <= 13.5) and ((y - sy) * (y - sy) + (z - 39.8) * (z - 39.8) <= 10.89):
            return 0
    return 1
render_and_save(field, "out.stl", 0.4)
"""
    raise ValueError(tool)


def code_mutter(tool):
    if tool == "openscad":
        return "part.scad", """$fn = 64;
difference() {
  rotate([0,90,0]) cylinder(h=16, r=15);
  translate([-1,0,0]) rotate([0,90,0]) cylinder(h=18, r=8.1);
}
"""
    if tool == "cadquery":
        return "part.py", """import cadquery as cq
p = cq.Solid.makeCylinder(15.0, 16.0, cq.Vector(0, 0, 0), cq.Vector(1, 0, 0))
p = p.cut(cq.Solid.makeCylinder(8.1, 18.0, cq.Vector(-1, 0, 0), cq.Vector(1, 0, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
"""
    if tool == "build123d":
        return "part.py", """from build123d import *
A = (Align.CENTER, Align.CENTER, Align.MIN)
p = Rot(0,90,0) * Cylinder(15, 16, align=A)
p -= Pos(-1,0,0) * Rot(0,90,0) * Cylinder(8.1, 18, align=A)
export_stl(p, "out.stl")
"""
    if tool == "freecad":
        return "part.py", """import FreeCAD as App, Part
p = Part.makeCylinder(15.0, 16.0, App.Vector(0, 0, 0), App.Vector(1, 0, 0))
p = p.cut(Part.makeCylinder(8.1, 18.0, App.Vector(-1, 0, 0), App.Vector(1, 0, 0)))
p = p.removeSplitter()
p.exportStl("out.stl")
"""
    if tool == "solidcraft":
        return "part.py", """import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.cylinder(radius=15.0, height=16.0, base=[0, 0, 0], axis="X", body_name="Part")
    d.cmd.solid.cylinder(radius=8.1, height=18.0, base=[-1, 0, 0], axis="X", operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
    if tool in ("xyzcadrs", "xyzcadrs_fuzzyometry"):
        return "part.py", _xyz_head(tool) + """@njit
def field(p):
    x, y, z, par = p
    if x < -1 or x > 17 or y < -16 or y > 16 or z < -16 or z > 16:
        return 0
    r2 = y * y + z * z
    if not (0 <= x <= 16 and r2 <= 225.0):
        return 0
    if (-1 <= x <= 17) and r2 <= 65.61:
        return 0
    return 1
render_and_save(field, "out.stl", 0.3)
"""
    raise ValueError(tool)


def code_spindel(tool):
    if tool == "openscad":
        return "part.scad", """$fn = 64;
difference() {
  union() {
    translate([-94,0,0]) rotate([0,90,0]) cylinder(h=139, r=8);
    translate([26.4,0,0]) rotate([0,90,0]) cylinder(h=8, r=12.8);
  }
  translate([40,-10,0]) rotate([-90,0,0]) cylinder(h=20, r=5.25);
}
"""
    if tool == "cadquery":
        return "part.py", """import cadquery as cq
p = cq.Solid.makeCylinder(8.0, 139.0, cq.Vector(-94, 0, 0), cq.Vector(1, 0, 0))
p = p.fuse(cq.Solid.makeCylinder(12.8, 8.0, cq.Vector(26.4, 0, 0), cq.Vector(1, 0, 0)))
p = p.cut(cq.Solid.makeCylinder(5.25, 20.0, cq.Vector(40, -10, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
"""
    if tool == "build123d":
        return "part.py", """from build123d import *
A = (Align.CENTER, Align.CENTER, Align.MIN)
p = Pos(-94,0,0) * Rot(0,90,0) * Cylinder(8, 139, align=A)
p += Pos(26.4,0,0) * Rot(0,90,0) * Cylinder(12.8, 8, align=A)
p -= Pos(40,-10,0) * Rot(-90,0,0) * Cylinder(5.25, 20, align=A)
export_stl(p, "out.stl")
"""
    if tool == "freecad":
        return "part.py", """import FreeCAD as App, Part
p = Part.makeCylinder(8.0, 139.0, App.Vector(-94, 0, 0), App.Vector(1, 0, 0))
p = p.fuse(Part.makeCylinder(12.8, 8.0, App.Vector(26.4, 0, 0), App.Vector(1, 0, 0)))
p = p.cut(Part.makeCylinder(5.25, 20.0, App.Vector(40, -10, 0), App.Vector(0, 1, 0)))
p = p.removeSplitter()
p.exportStl("out.stl")
"""
    if tool == "solidcraft":
        return "part.py", """import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.cylinder(radius=8.0, height=139.0, base=[-94, 0, 0], axis="X", body_name="Part")
    d.cmd.solid.cylinder(radius=12.8, height=8.0, base=[26.4, 0, 0], axis="X", operation="join", targets=["Part"])
    d.cmd.solid.cylinder(radius=5.25, height=20.0, base=[40, -10, 0], axis="Y", operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
    if tool in ("xyzcadrs", "xyzcadrs_fuzzyometry"):
        return "part.py", _xyz_head(tool) + """@njit
def field(p):
    x, y, z, par = p
    if x < -95 or x > 46 or y < -13.5 or y > 13.5 or z < -13.5 or z > 13.5:
        return 0
    r2 = y * y + z * z
    solid = ((-94 <= x <= 45) and r2 <= 64.0) or ((26.4 <= x <= 34.4) and r2 <= 163.84)
    if not solid:
        return 0
    if (34.75 <= x <= 45.25) and (-10 <= y <= 10) and ((x - 40) * (x - 40) + z * z <= 27.5625):
        return 0
    return 1
render_and_save(field, "out.stl", 0.35)
"""
    raise ValueError(tool)


def code_handgriff(tool):
    if tool == "openscad":
        return "part.scad", """$fn = 64;
union() {
  translate([0,-75,0]) rotate([-90,0,0]) cylinder(h=150, r=5);
  translate([0,66,0]) rotate([-90,0,0]) cylinder(h=9, r=7.5);
  translate([0,-75,0]) rotate([-90,0,0]) cylinder(h=9, r=7.5);
}
"""
    if tool == "cadquery":
        return "part.py", """import cadquery as cq
p = cq.Solid.makeCylinder(5.0, 150.0, cq.Vector(0, -75, 0), cq.Vector(0, 1, 0))
for y0 in (66.0, -75.0):
    p = p.fuse(cq.Solid.makeCylinder(7.5, 9.0, cq.Vector(0, y0, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
"""
    if tool == "build123d":
        return "part.py", """from build123d import *
A = (Align.CENTER, Align.CENTER, Align.MIN)
p = Pos(0,-75,0) * Rot(-90,0,0) * Cylinder(5, 150, align=A)
p += Pos(0,66,0) * Rot(-90,0,0) * Cylinder(7.5, 9, align=A)
p += Pos(0,-75,0) * Rot(-90,0,0) * Cylinder(7.5, 9, align=A)
export_stl(p, "out.stl")
"""
    if tool == "freecad":
        return "part.py", """import FreeCAD as App, Part
p = Part.makeCylinder(5.0, 150.0, App.Vector(0, -75, 0), App.Vector(0, 1, 0))
for y0 in (66.0, -75.0):
    p = p.fuse(Part.makeCylinder(7.5, 9.0, App.Vector(0, y0, 0), App.Vector(0, 1, 0)))
p = p.removeSplitter()
p.exportStl("out.stl")
"""
    if tool == "solidcraft":
        return "part.py", """import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.cylinder(radius=5.0, height=150.0, base=[0, -75, 0], axis="Y", body_name="Part")
    d.cmd.solid.cylinder(radius=7.5, height=9.0, base=[0, 66, 0], axis="Y", operation="join", targets=["Part"])
    d.cmd.solid.cylinder(radius=7.5, height=9.0, base=[0, -75, 0], axis="Y", operation="join", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
    if tool in ("xyzcadrs", "xyzcadrs_fuzzyometry"):
        return "part.py", _xyz_head(tool) + """@njit
def field(p):
    x, y, z, par = p
    if x < -8 or x > 8 or y < -76 or y > 76 or z < -8 or z > 8:
        return 0
    r2 = x * x + z * z
    solid = ((-75 <= y <= 75) and r2 <= 25.0) or ((66 <= y <= 75) and r2 <= 56.25) or ((-75 <= y <= -66) and r2 <= 56.25)
    return 1 if solid else 0
render_and_save(field, "out.stl", 0.35)
"""
    raise ValueError(tool)


def code_stange(tool):
    if tool == "openscad":
        return "part.scad", """$fn = 64;
rotate([0,90,0]) cylinder(h=140, r=7);
"""
    if tool == "cadquery":
        return "part.py", """import cadquery as cq
p = cq.Solid.makeCylinder(7.0, 140.0, cq.Vector(0, 0, 0), cq.Vector(1, 0, 0))
p = p.clean()
cq.exporters.export(p, "out.stl")
"""
    if tool == "build123d":
        return "part.py", """from build123d import *
p = Rot(0,90,0) * Cylinder(7, 140, align=(Align.CENTER, Align.CENTER, Align.MIN))
export_stl(p, "out.stl")
"""
    if tool == "freecad":
        return "part.py", """import FreeCAD as App, Part
p = Part.makeCylinder(7.0, 140.0, App.Vector(0, 0, 0), App.Vector(1, 0, 0))
p = p.removeSplitter()
p.exportStl("out.stl")
"""
    if tool == "solidcraft":
        return "part.py", """import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.cylinder(radius=7.0, height=140.0, base=[0, 0, 0], axis="X", body_name="Part")
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
    if tool in ("xyzcadrs", "xyzcadrs_fuzzyometry"):
        return "part.py", _xyz_head(tool) + """@njit
def field(p):
    x, y, z, par = p
    if x < -1 or x > 141 or y < -8 or y > 8 or z < -8 or z > 8:
        return 0
    if 0 <= x <= 140 and y * y + z * z <= 49.0:
        return 1
    return 0
render_and_save(field, "out.stl", 0.35)
"""
    raise ValueError(tool)


def code_backe(tool):
    if tool == "openscad":
        return "part.scad", """$fn = 64;
difference() {
  translate([-6,-42,0]) cube([6,84,40]);
  translate([-7,0,13]) rotate([0,90,0]) cylinder(h=9, r=8.5);
  for (sy=[-30,30]) translate([-7,sy,20]) rotate([0,90,0]) cylinder(h=8, r=3.2);
  for (sy=[-30,30]) translate([-7,sy,20]) rotate([0,90,0]) cylinder(h=6, r=5.5);
  translate([0,42,0]) rotate([90,0,0]) linear_extrude(84) polygon([[-6,25.5],[-6,28.5],[-4.8,27]]);
  translate([0,42,0]) rotate([90,0,0]) linear_extrude(84) polygon([[-6,32.5],[-6,35.5],[-4.8,34]]);
}
"""
    if tool == "cadquery":
        return "part.py", """import cadquery as cq
p = cq.Solid.makeBox(6, 84, 40, cq.Vector(-6, -42, 0))
for z0 in (27.0, 34.0):
    pts = [cq.Vector(-6, -42, z0 - 1.5), cq.Vector(-6, -42, z0 + 1.5), cq.Vector(-4.8, -42, z0)]
    wire = cq.Wire.makePolygon(pts + [pts[0]])
    p = p.cut(cq.Solid.extrudeLinear(wire, [], cq.Vector(0, 84, 0)))
p = p.cut(cq.Solid.makeCylinder(8.5, 9, cq.Vector(-7, 0, 13), cq.Vector(1, 0, 0)))
for sy in (1, -1):
    p = p.cut(cq.Solid.makeCylinder(3.2, 8, cq.Vector(-7, sy * 30, 20), cq.Vector(1, 0, 0)))
    p = p.cut(cq.Solid.makeCylinder(5.5, 6, cq.Vector(-7, sy * 30, 20), cq.Vector(1, 0, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
"""
    if tool == "build123d":
        return "part.py", """from build123d import *
A = (Align.CENTER, Align.CENTER, Align.MIN)
p = Pos(-6,-42,0) * Box(6, 84, 40, align=(Align.MIN, Align.MIN, Align.MIN))
for z0 in (27.0, 34.0):
    w = Wire.make_polygon([Vector(-6,-42,z0-1.5), Vector(-6,-42,z0+1.5), Vector(-4.8,-42,z0)], close=True)
    p -= extrude(Face(w), amount=84)
p -= Pos(-7, 0, 13) * Rot(0,90,0) * Cylinder(8.5, 9, align=A)
for sy in (1, -1):
    p -= Pos(-7, sy*30, 20) * Rot(0,90,0) * Cylinder(3.2, 8, align=A)
    p -= Pos(-7, sy*30, 20) * Rot(0,90,0) * Cylinder(5.5, 6, align=A)
export_stl(p, "out.stl")
"""
    if tool == "freecad":
        return "part.py", """import FreeCAD as App, Part
p = Part.makeBox(6, 84, 40, App.Vector(-6, -42, 0))
for z0 in (27.0, 34.0):
    pts = [App.Vector(-6, -42, z0 - 1.5), App.Vector(-6, -42, z0 + 1.5), App.Vector(-4.8, -42, z0), App.Vector(-6, -42, z0 - 1.5)]
    p = p.cut(Part.Face(Part.makePolygon(pts)).extrude(App.Vector(0, 84, 0)))
p = p.cut(Part.makeCylinder(8.5, 9, App.Vector(-7, 0, 13), App.Vector(1, 0, 0)))
for sy in (1, -1):
    p = p.cut(Part.makeCylinder(3.2, 8, App.Vector(-7, sy * 30, 20), App.Vector(1, 0, 0)))
    p = p.cut(Part.makeCylinder(5.5, 6, App.Vector(-7, sy * 30, 20), App.Vector(1, 0, 0)))
p = p.removeSplitter()
p.exportStl("out.stl")
"""
    if tool == "solidcraft":
        return "part.py", """import os
import solidcraft as sc
with sc.session() as d:
    s = d.cmd.sketch.create(plane={"origin": [0, -42, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, -1]})
    d.cmd.sketch.line(points=[[-6,0],[0,0],[0,-40],[-6,-40],[-6,-34.5],[-4.8,-34],[-6,-33.5],[-6,-27.5],[-4.8,-27],[-6,-26.5],[-6,0]])
    e = d.cmd.solid.extrude(sketch=s["sketch"], distance=84)
    body = e["bodies"][0]
    d.cmd.solid.cylinder(radius=8.5, height=9, base=[-7, 0, 13], axis="X", operation="cut", targets=[body])
    for sy in (1, -1):
        d.cmd.solid.cylinder(radius=3.2, height=8, base=[-7, sy*30, 20], axis="X", operation="cut", targets=[body])
        d.cmd.solid.cylinder(radius=5.5, height=6, base=[-7, sy*30, 20], axis="X", operation="cut", targets=[body])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
    if tool in ("xyzcadrs", "xyzcadrs_fuzzyometry"):
        return "part.py", _xyz_head(tool) + """@njit
def field(p):
    x, y, z, par = p
    if x < -7 or x > 1 or y < -43 or y > 43 or z < -1 or z > 41:
        return 0
    if not (-6 <= x <= 0 and -42 <= y <= 42 and 0 <= z <= 40):
        return 0
    for z0 in (27.0, 34.0):
        if (-6.0 <= x <= -4.8) and abs(z - z0) <= 1.5 * (-4.8 - x) / 1.2:
            return 0
    if (-7 <= x <= 2) and (y * y + (z - 13.0) * (z - 13.0) <= 72.25):
        return 0
    for sy in (30.0, -30.0):
        if (-7 <= x <= 1) and ((y - sy) * (y - sy) + (z - 20.0) * (z - 20.0) <= 10.24):
            return 0
        if (-7 <= x <= -1) and ((y - sy) * (y - sy) + (z - 20.0) * (z - 20.0) <= 30.25):
            return 0
    return 1
render_and_save(field, "out.stl", 0.3)
"""
    raise ValueError(tool)


def code_schraube(tool):
    if tool == "openscad":
        return "part.scad", """$fn = 64;
union() {
  rotate([0,90,0]) cylinder(h=13.5, r=3);
  translate([-4,0,0]) rotate([0,90,0]) cylinder(h=4, r=5.3);
}
"""
    if tool == "cadquery":
        return "part.py", """import cadquery as cq
p = cq.Solid.makeCylinder(3.0, 13.5, cq.Vector(0, 0, 0), cq.Vector(1, 0, 0))
p = p.fuse(cq.Solid.makeCylinder(5.3, 4.0, cq.Vector(-4, 0, 0), cq.Vector(1, 0, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
"""
    if tool == "build123d":
        return "part.py", """from build123d import *
A = (Align.CENTER, Align.CENTER, Align.MIN)
p = Rot(0,90,0) * Cylinder(3, 13.5, align=A)
p += Pos(-4,0,0) * Rot(0,90,0) * Cylinder(5.3, 4, align=A)
export_stl(p, "out.stl")
"""
    if tool == "freecad":
        return "part.py", """import FreeCAD as App, Part
p = Part.makeCylinder(3.0, 13.5, App.Vector(0, 0, 0), App.Vector(1, 0, 0))
p = p.fuse(Part.makeCylinder(5.3, 4.0, App.Vector(-4, 0, 0), App.Vector(1, 0, 0)))
p = p.removeSplitter()
p.exportStl("out.stl")
"""
    if tool == "solidcraft":
        return "part.py", """import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.cylinder(radius=3.0, height=13.5, base=[0, 0, 0], axis="X", body_name="Part")
    d.cmd.solid.cylinder(radius=5.3, height=4.0, base=[-4, 0, 0], axis="X", operation="join", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
    if tool in ("xyzcadrs", "xyzcadrs_fuzzyometry"):
        return "part.py", _xyz_head(tool) + """@njit
def field(p):
    x, y, z, par = p
    if x < -5 or x > 14.5 or y < -6 or y > 6 or z < -6 or z > 6:
        return 0
    r2 = y * y + z * z
    solid = ((0 <= x <= 13.5) and r2 <= 9.0) or ((-4 <= x <= 0) and r2 <= 28.09)
    return 1 if solid else 0
render_and_save(field, "out.stl", 0.2)
"""
    raise ValueError(tool)


XYZ_RES = {"koerper": 0.35, "backe_beweglich": 0.4, "mutter": 0.15, "spindel": 0.35,
           "handgriff": 0.35, "stange": 0.35, "backe": 0.3, "schraube": 0.2}

CODE_KINDS = {"koerper": e18.code_e1, "backe_beweglich": code_backe_beweglich, "mutter": code_mutter,
              "spindel": code_spindel, "handgriff": code_handgriff, "stange": code_stange,
              "backe": code_backe, "schraube": code_schraube}


# ------------------------------------------------------------------ run + validate
def cmd_for(tool, fn):
    return e18.cmd_for(tool, fn)


def run_one(pid, tool, timeout=300, force=False):
    spec = PARTS[pid]
    fn, code = CODE_KINDS[spec["kind"]](tool)
    if tool in ("xyzcadrs", "xyzcadrs_fuzzyometry"):
        import re
        code = re.sub(r'render_and_save\(field, "out.stl", [0-9.]+\)', f'render_and_save(field, "out.stl", {XYZ_RES[spec["kind"]]})', code)
    wdir = os.path.join(RUN_DIR, pid, tool)
    stl = os.path.join(wdir, "out.stl")
    if force and os.path.exists(wdir):
        shutil.rmtree(wdir)
    if (not force) and os.path.exists(stl):
        val = cb.validate(stl, spec, False)
        return {"part": pid, "tool": tool, "exit_code": 0, "time_s": 0.0, "peak_rss_mb": 0.0,
                "cached": True, "guard": None, "loc": len([l for l in code.splitlines() if l.strip()]),
                "feature_note": None, "val": val}
    os.makedirs(wdir, exist_ok=True)
    open(os.path.join(wdir, fn), "w").write(code)
    env = os.environ.copy(); env.update(ENV_EXTRA.get(tool, {}))
    r = run_guarded(cmd_for(tool, fn), cwd=wdir, env=env, timeout_s=timeout, max_rss_mb=3200)
    val = cb.validate(stl, spec, False)
    return {"part": pid, "tool": tool, "exit_code": r.get("exit_code"), "time_s": r.get("time_s"),
            "peak_rss_mb": r.get("peak_rss_mb"), "guard": r.get("guard"), "cached": False,
            "loc": len([l for l in code.splitlines() if l.strip()]), "feature_note": None, "val": val}


# ------------------------------------------------------------------ assembly check per tool
def check_assembly(tool):
    """Assemble the 13 tool-built parts with asm_vise poses and check exact interference."""
    import asm_vise as av
    import assembly_engine as ae
    import trimesh
    meshes = {}
    for pid, vname in PART_TO_VISE.items():
        stl = os.path.join(RUN_DIR, pid, tool, "out.stl")
        if not os.path.exists(stl):
            return {"ok": False, "error": f"missing {pid}"}
        m = trimesh.load(stl, force="mesh", process=True)
        m, _flags, ncomp = cb.clean_and_repair(m)
        if not (m.is_watertight and ncomp == 1):
            return {"ok": False, "error": f"invalid part {pid}"}
        meshes[vname] = m
    allow = set(tuple(sorted(p)) for p in av.ALLOW_CONTACT)
    states = av.make_states()
    out = {"states": {}, "ok": True}
    for sname, st in states.items():
        placed = {n: ae.place(meshes[n], pose) for n, pose in st["poses"].items()}
        bad = []
        names = sorted(placed)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b = names[i], names[j]
                if tuple(sorted((a, b))) in allow:
                    continue
                v = ae.interference(placed[a], placed[b])
                if v is None or (isinstance(v, float) and np.isnan(v)) or v > 0.05:
                    bad.append({"pair": [a, b], "volume_mm3": None if (v is None or (isinstance(v, float) and np.isnan(v))) else round(v, 2)})
        vol = float(sum(abs(m.volume) for m in placed.values()))
        bb = np.vstack([p.bounds for p in placed.values()])
        ext = (bb.max(axis=0) - bb.min(axis=0)).round(1).tolist()
        out["states"][sname] = {"failures": bad, "assembly_volume_mm3": round(vol, 1), "bbox_mm": ext}
        if bad:
            out["ok"] = False
        print(f"  assembly {tool} {sname}: failures={len(bad)} vol={vol:.0f} bbox={ext}", flush=True)
    return out


def main(argv):
    force = "--force" in argv
    do_assembly = "assembly" in argv
    names = [a for a in argv if a in PARTS]
    tools = [a for a in argv if a in TOOLS]
    only_parts = names or list(PARTS)
    only_tools = tools or list(TOOLS)
    out_path = RES
    payload = {"generated": __import__("datetime").datetime.now().isoformat(timespec="seconds"),
               "records": [], "assembly": {}}
    if os.path.exists(RES):
        payload = json.load(open(RES))
    recs = {(r["part"], r["tool"]): r for r in payload.get("records", [])}
    if not do_assembly:
        for pid in only_parts:
            for tool in only_tools:
                print(f"=== {pid} / {tool}", flush=True)
                rec = run_one(pid, tool, force=force)
                v = rec["val"]
                print(f"  exit={rec['exit_code']} t={rec['time_s']} rss={rec['peak_rss_mb']} "
                      f"wt={v.get('watertight')} comp={v.get('components')} probe={v.get('probe_acc')} "
                      f"vol={v.get('volume_err_rel')} bbox={v.get('bbox_err_mm')}", flush=True)
                if v.get("failed_probes"):
                    print("   fails:", v["failed_probes"][:3], flush=True)
                recs[(pid, tool)] = rec
    else:
        payload.setdefault("assembly", {})
        for tool in only_tools:
            print(f"=== assembly / {tool}", flush=True)
            payload["assembly"][tool] = check_assembly(tool)
    payload["records"] = list(recs.values())
    json.dump(payload, open(out_path, "w"), indent=2, ensure_ascii=False)
    print("saved", out_path, len(payload["records"]), "records")


if __name__ == "__main__":
    main(sys.argv[1:])
