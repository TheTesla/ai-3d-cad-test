"""E11 complex-workpiece benchmark: 3 disciplines x 7 CAD tools, reference models authored here.

Parts (all parametric; each also built in a changed variant):
- D1_lagerbock (Mechanik/Präzision): base plate + upright bearing block + two ribs,
  horizontal bearing bore + 2 mounting holes. Variant L 80 -> 100.
- D2_gehaeuse (Elektronik/Gehäuse): open-top enclosure with walls/floor, 4 corner bosses
  with pilot holes, 4 vent slots, cable opening, 4 outer cooling fins. Variant H 35 -> 45.
- D3_griff (Organik/Freiform): base disc + stem capsule + smooth arch of 7 spheres/capsules.
  Variant STEM_Z 26 -> 36.

Validation: exit 0 + STL, trimesh watertight/1 component, bbox tolerance 1.5 mm,
volume tolerance 5 %, probes (solid/void), deterministic across 2 base repeats.
Scoring per discipline: 100-point rubric (see score_record()).
"""
from __future__ import annotations
import json, math, os, re, shutil, statistics, sys
from collections import OrderedDict

import numpy as np
import trimesh

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from oom_guard import run_guarded

TOOLS = ["openscad", "cadquery", "build123d", "freecad", "solidcraft", "xyzcadrs", "xyzcadrs_fuzzyometry"]
TOOL_SHORT = {"openscad": "OpenSCAD", "cadquery": "CadQuery", "build123d": "build123d", "freecad": "FreeCAD",
              "solidcraft": "SolidCraft", "xyzcadrs": "xyzcadrs", "xyzcadrs_fuzzyometry": "xyzcadrs+fuzzy"}
PART_DIR = os.path.join(ROOT, "experiments", "complex")
RUN_DIR = os.path.join(ROOT, "experiments", "complex_runs")
RES_DIR = os.path.join(ROOT, "experiments", "results")

# ------------------------------------------------------------------ geometry specs
MECH_BASE = dict(L=80, W=40, T=8, UW=30, UD=36, UH=32, BORE_R=10, BORE_Z=26, MOUNT_D=7, RIB_L=12)
MECH_VAR = dict(MECH_BASE, L=100)
MECH_VOL_BASE = 51690.53
MECH_VOL_VAR = (lambda p: (p["L"] * p["W"] * p["T"] + p["UW"] * p["UD"] * p["UH"]
                           - math.pi * p["BORE_R"] ** 2 * p["UD"]
                           - 2 * math.pi * (p["MOUNT_D"] / 2) ** 2 * p["T"]
                           + 2 * p["RIB_L"] * 8 * 18))(MECH_VAR)

ENC_BASE = dict(OX=90, OY=60, H=35, WT=2.5, FLOOR=3, BOSS_D=8, BOSS_X=38, BOSS_Y=23, HOLE_D=3.2,
                SLOT_W=3, SLOT_H=12, SLOT_Z=12, FIN_X=6, FIN_Y=2, FIN_H=20, FIN_Z=8)
ENC_VAR = dict(ENC_BASE, H=45)
def enc_vol(p):
    cav_x, cav_y = p["OX"] - 2 * p["WT"], p["OY"] - 2 * p["WT"]
    cav_h = p["H"] - p["FLOOR"]
    boss_h = p["H"] - 7
    hole_h = p["H"] - 4
    return (p["OX"] * p["OY"] * p["H"] - cav_x * cav_y * cav_h
            + 4 * math.pi * (p["BOSS_D"] / 2) ** 2 * boss_h
            - 4 * math.pi * (p["HOLE_D"] / 2) ** 2 * hole_h
            - 4 * p["SLOT_W"] * p["WT"] * p["SLOT_H"] - 16 * p["WT"] * 8
            + 4 * p["FIN_X"] * p["FIN_Y"] * p["FIN_H"])
ENC_VOL_BASE = enc_vol(ENC_BASE)
ENC_VOL_VAR = enc_vol(ENC_VAR)

ORG_BASE = dict(BASE_R=20, BASE_H=6, STEM_R=7, STEM_Z=26, ARCH_R=12, BALL_R=5.5)
ORG_VAR = dict(ORG_BASE, STEM_Z=36)
ORG_VOL_BASE = 15377.7   # Referenzvolumen (FreeCAD-B-Rep-Union, exakt)
ORG_VOL_VAR = 16652.7

PARTS = OrderedDict([
    ("D1_lagerbock", {
        "title": "D1 Mechanik — Lagerbock", "short": "D1 Lagerbock", "discipline": "Mechanik / Präzision",
        "desc": "Grundplatte 80×40×8, Lagerblock 30×36×32 mit Querbohrung Ø20, zwei Rippen, zwei Montagebohrungen Ø7",
        "base": MECH_BASE, "variant": MECH_VAR,
        "bbox": [80, 40, 40], "bbox_variant": [100, 40, 40],
        "vol": MECH_VOL_BASE, "vol_variant": MECH_VOL_VAR, "res": 0.6, "vol_tol": 0.05,
        "probes": [
            {"p": [0, 0, 4], "want": "solid", "note": "Grundplatte Mitte"},
            {"p": [20, 10, 4], "want": "solid", "note": "Grundplatte"},
            {"p": [-20, -10, 4], "want": "solid", "note": "Grundplatte"},
            {"p": [0, 10, 10], "want": "solid", "note": "Lagerblock"},
            {"p": [0, -16, 38], "want": "solid", "note": "Lagerblock oben"},
            {"p": [8, 0, 12], "want": "solid", "note": "Lagerblock unter Bohrung"},
            {"p": [21, 0, 14], "want": "solid", "note": "Rippe rechts"},
            {"p": [-21, 0, 14], "want": "solid", "note": "Rippe links"},
            {"p": [28, 0, 4], "want": "void", "note": "Montagebohrung rechts"},
            {"p": [-28, 0, 4], "want": "void", "note": "Montagebohrung links"},
            {"p": [0, 0, 26], "want": "void", "note": "Querbohrung Mitte"},
            {"p": [0, 10, 26], "want": "void", "note": "Querbohrung"},
            {"p": [35, 18, 20], "want": "void", "note": "Luft neben Block"},
            {"p": [0, 0, -2], "want": "void", "note": "unter Grundplatte"},
        ],
    }),
    ("D2_gehaeuse", {
        "title": "D2 Elektronik — Gehäuse mit Kühlrippen", "short": "D2 Gehäuse",
        "discipline": "Elektronik / Gehäuse",
        "desc": "Offenes Gehäuse 90×60×35, Wand 2,5/Boden 3, 4 Bossen mit Sackbohrung, 4 Lüftungsschlitze, Kabelausschnitt, 4 Kühlrippen",
        "base": ENC_BASE, "variant": ENC_VAR,
        "bbox": [96, 60, 35], "bbox_variant": [96, 60, 45],
        "vol": ENC_VOL_BASE, "vol_variant": ENC_VOL_VAR, "res": 0.6, "vol_tol": 0.05,
        "probes": [
            {"p": [0, 0, 1.5], "want": "solid", "note": "Boden"},
            {"p": [44, 0, 20], "want": "solid", "note": "Wand +X"},
            {"p": [-44, 0, 20], "want": "solid", "note": "Wand -X"},
            {"p": [0, 29, 20], "want": "solid", "note": "Wand +Y"},
            {"p": [-24, -29, 20], "want": "solid", "note": "Wand -Y zwischen Schlitzen"},
            {"p": [40, 21, 10], "want": "solid", "note": "Bosse +X/+Y"},
            {"p": [-40, -21, 10], "want": "solid", "note": "Bosse -X/-Y"},
            {"p": [48, -15, 20], "want": "solid", "note": "Kühlrippe"},
            {"p": [0, 0, 20], "want": "void", "note": "Hohlraum"},
            {"p": [0, 0, 34], "want": "void", "note": "Hohlraum offen oben"},
            {"p": [-18, -29, 18], "want": "void", "note": "Lüftungsschlitz"},
            {"p": [0, 29, 12], "want": "void", "note": "Kabelausschnitt"},
            {"p": [38, 23, 10], "want": "void", "note": "Bossenloch"},
            {"p": [46, 0, 20], "want": "void", "note": "Luft zwischen Kühlrippen"},
        ],
    }),
    ("D3_griff", {
        "title": "D3 Organik — Ergonomischer Griff", "short": "D3 Griff", "discipline": "Organik / Freiform",
        "desc": "Basisscheibe Ø40×6, Stiel-Kapsel Ø14, Bogen aus 7 Kugeln/Kapseln (R12, r5,5) — prüft glatte Übergänge",
        "base": ORG_BASE, "variant": ORG_VAR,
        "bbox": [40, 40, 43.5], "bbox_variant": [40, 40, 53.5],
        "vol": ORG_VOL_BASE, "vol_variant": ORG_VOL_VAR, "res": 0.45, "vol_tol": 0.06,
        "probes": [
            {"p": [0, 0, 3], "want": "solid", "note": "Basisscheibe"},
            {"p": [10, 10, 3], "want": "solid", "note": "Basisscheibe"},
            {"p": [-12, -8, 3], "want": "solid", "note": "Basisscheibe"},
            {"p": [3, 0, 15], "want": "solid", "note": "Stiel"},
            {"p": [0, 0, 30], "want": "solid", "note": "Stiel oben"},
            {"p": [0, 0, 36], "want": "solid", "note": "Bogenscheitel"},
            {"p": [8, 0, 36], "want": "solid", "note": "Bogen"},
            {"p": [-6, 0, 36.4], "want": "solid", "note": "Bogen"},
            {"p": [12, 0, 18], "want": "void", "note": "Luft unter Bogen"},
            {"p": [0, 0, 45], "want": "void", "note": "über Bogen"},
            {"p": [0, 15, 20], "want": "void", "note": "Luft neben Stiel"},
            {"p": [-20, -20, 20], "want": "void", "note": "Luft außen"},
            {"p": [0, 0, -2], "want": "void", "note": "unter Basis"},
            {"p": [0, 10, 36], "want": "void", "note": "neben Bogenscheitel"},
        ],
    }),
])


# ------------------------------------------------------------------ code templates
def code_mech(tool: str, p: dict, res: float) -> tuple[str, str]:
    if tool == "openscad":
        code = """$fn = 64;
L = __L__; W = __W__; T = __T__; UW = __UW__; UD = __UD__; UH = __UH__;
BORE_R = __BORE_R__; BORE_Z = __BORE_Z__; MOUNT_D = __MOUNT_D__; RIB_L = __RIB_L__;
MOUNT_X = L/2 - 12;
translate([-L/2, -W/2, 0]) difference() {
  union() {
    cube([L, W, T]);
    translate([L/2 - UW/2, W/2 - UD/2, T]) cube([UW, UD, UH]);
    translate([L/2 + UW/2, W/2 - 4, T]) cube([RIB_L, 8, 18]);
    translate([L/2 - UW/2 - RIB_L, W/2 - 4, T]) cube([RIB_L, 8, 18]);
  }
  translate([L/2, W/2 - 19, BORE_Z]) rotate([-90, 0, 0]) cylinder(h = 38, r = BORE_R);
  translate([L/2 + MOUNT_X, W/2, -1]) cylinder(h = T + 2, d = MOUNT_D);
  translate([L/2 - MOUNT_X, W/2, -1]) cylinder(h = T + 2, d = MOUNT_D);
}
"""
        return "part.scad", code
    if tool == "cadquery":
        code = """import cadquery as cq
L=__L__; W=__W__; T=__T__; UW=__UW__; UD=__UD__; UH=__UH__
BORE_R=__BORE_R__; BORE_Z=__BORE_Z__; MOUNT_D=__MOUNT_D__; RIB_L=__RIB_L__
MOUNT_X=L/2-12
part = cq.Solid.makeBox(L,W,T,cq.Vector(-L/2,-W/2,0))
part = part.fuse(cq.Solid.makeBox(UW,UD,UH,cq.Vector(-UW/2,-UD/2,T)))
part = part.fuse(cq.Solid.makeBox(RIB_L,8,18,cq.Vector(UW/2,-4,T)))
part = part.fuse(cq.Solid.makeBox(RIB_L,8,18,cq.Vector(-UW/2-RIB_L,-4,T)))
part = part.cut(cq.Solid.makeCylinder(BORE_R,38,cq.Vector(0,-19,BORE_Z),cq.Vector(0,1,0)))
for sx in (-1,1):
    part = part.cut(cq.Solid.makeCylinder(MOUNT_D/2,T+2,cq.Vector(sx*MOUNT_X,0,-1),cq.Vector(0,0,1)))
cq.exporters.export(part,"out.stl")
"""
        return "part.py", code
    if tool == "build123d":
        code = """from build123d import *
L=__L__; W=__W__; T=__T__; UW=__UW__; UD=__UD__; UH=__UH__
BORE_R=__BORE_R__; BORE_Z=__BORE_Z__; MOUNT_D=__MOUNT_D__; RIB_L=__RIB_L__
MOUNT_X=L/2-12
part = Box(L,W,T,align=(Align.CENTER,Align.CENTER,Align.MIN))
part += Pos(0,0,T) * Box(UW,UD,UH,align=(Align.CENTER,Align.CENTER,Align.MIN))
part += Pos(UW/2+RIB_L/2,0,T+9) * Box(RIB_L,8,18)
part += Pos(-UW/2-RIB_L/2,0,T+9) * Box(RIB_L,8,18)
part -= Pos(0,0,BORE_Z) * Rot(90,0,0) * Cylinder(BORE_R,38)
for sx in (-1,1):
    part -= Pos(sx*MOUNT_X,0,-1) * Cylinder(MOUNT_D/2,T+2,align=(Align.CENTER,Align.CENTER,Align.MIN))
export_stl(part,"out.stl")
"""
        return "part.py", code
    if tool == "freecad":
        code = """import FreeCAD as App
import Part
L=__L__; W=__W__; T=__T__; UW=__UW__; UD=__UD__; UH=__UH__
BORE_R=__BORE_R__; BORE_Z=__BORE_Z__; MOUNT_D=__MOUNT_D__; RIB_L=__RIB_L__
MOUNT_X=L/2-12
part = Part.makeBox(L,W,T,App.Vector(-L/2,-W/2,0))
part = part.fuse(Part.makeBox(UW,UD,UH,App.Vector(-UW/2,-UD/2,T)))
part = part.fuse(Part.makeBox(RIB_L,8,18,App.Vector(UW/2,-4,T)))
part = part.fuse(Part.makeBox(RIB_L,8,18,App.Vector(-UW/2-RIB_L,-4,T)))
part = part.cut(Part.makeCylinder(BORE_R,38,App.Vector(0,-19,BORE_Z),App.Vector(0,1,0)))
for sx in (-1,1):
    part = part.cut(Part.makeCylinder(MOUNT_D/2,T+2,App.Vector(sx*MOUNT_X,0,-1),App.Vector(0,0,1)))
part = part.removeSplitter()
part.exportStl("out.stl")
"""
        return "part.py", code
    if tool == "solidcraft":
        code = """import os
import solidcraft as sc
L=__L__; W=__W__; T=__T__; UW=__UW__; UD=__UD__; UH=__UH__
BORE_R=__BORE_R__; BORE_Z=__BORE_Z__; MOUNT_D=__MOUNT_D__; RIB_L=__RIB_L__
MOUNT_X=L/2-12
with sc.session() as d:
    d.cmd.solid.box(length=L, width=W, height=T, center=[0,0,T/2], body_name="Part")
    d.cmd.solid.box(length=UW, width=UD, height=UH, center=[0,0,T+UH/2], operation="join", targets=["Part"])
    d.cmd.solid.box(length=RIB_L, width=8, height=18, center=[UW/2+RIB_L/2,0,T+9], operation="join", targets=["Part"])
    d.cmd.solid.box(length=RIB_L, width=8, height=18, center=[-UW/2-RIB_L/2,0,T+9], operation="join", targets=["Part"])
    d.cmd.solid.cylinder(radius=BORE_R, height=38, base=[0,-19,BORE_Z], axis="Y", operation="cut", targets=["Part"])
    for sx in (-1,1):
        d.cmd.solid.cylinder(radius=MOUNT_D/2, height=T+2, base=[sx*MOUNT_X,0,-1], axis="Z", operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
        return "part.py", code
    if tool == "xyzcadrs":
        code = """from numba import njit
from xyzcadrs import render_and_save
L=__L__; W=__W__; T=__T__; UW=__UW__; UD=__UD__; UH=__UH__
BORE_R=__BORE_R__; BORE_Z=__BORE_Z__; MOUNT_D=__MOUNT_D__; RIB_L=__RIB_L__
MOUNT_X=L/2-12
@njit
def field(p):
    x,y,z,par = p
    if x < -L/2-2 or x > L/2+2 or y < -W/2-2 or y > W/2+2 or z < -2 or z > T+UH+2:
        return 0
    solid = ((-L/2 <= x <= L/2) and (-W/2 <= y <= W/2) and (0 <= z <= T))
    solid = solid or ((-UW/2 <= x <= UW/2) and (-UD/2 <= y <= UD/2) and (T <= z <= T+UH))
    solid = solid or ((UW/2 <= x <= UW/2+RIB_L) and (-4 <= y <= 4) and (T <= z <= T+18))
    solid = solid or ((-UW/2-RIB_L <= x <= -UW/2) and (-4 <= y <= 4) and (T <= z <= T+18))
    if not solid:
        return 0
    if (x*x + (z-BORE_Z)*(z-BORE_Z) < BORE_R*BORE_R) and (-19 <= y <= 19):
        return 0
    if ((x-MOUNT_X)*(x-MOUNT_X) + y*y < (MOUNT_D/2)*(MOUNT_D/2)) and (-1 <= z <= T+1):
        return 0
    if ((x+MOUNT_X)*(x+MOUNT_X) + y*y < (MOUNT_D/2)*(MOUNT_D/2)) and (-1 <= z <= T+1):
        return 0
    return 1
render_and_save(field, "out.stl", __RES__)
"""
        return "part.py", code
    if tool == "xyzcadrs_fuzzyometry":
        code = """from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb
L=__L__; W=__W__; T=__T__; UW=__UW__; UD=__UD__; UH=__UH__
BORE_R=__BORE_R__; BORE_Z=__BORE_Z__; MOUNT_D=__MOUNT_D__; RIB_L=__RIB_L__
MOUNT_X=L/2-12
@njit
def field(p):
    x,y,z,par = p
    if x < -L/2-2 or x > L/2+2 or y < -W/2-2 or y > W/2+2 or z < -2 or z > T+UH+2:
        return 0
    base = fzb.fz_cuboid((x, y, z-T/2), (L, W, T), 0.0)
    upright = fzb.fz_cuboid((x, y, z-(T+UH/2)), (UW, UD, UH), 0.0)
    r1 = fzb.fz_cuboid((x-(UW/2+RIB_L/2), y, z-(T+9)), (RIB_L, 8.0, 18.0), 0.0)
    r2 = fzb.fz_cuboid((x+(UW/2+RIB_L/2), y, z-(T+9)), (RIB_L, 8.0, 18.0), 0.0)
    d = min(base, upright, r1, r2)
    bore = max(((x*x + (z-BORE_Z)*(z-BORE_Z))**0.5) - BORE_R, abs(y) - 19.0)
    h1 = max((((x-MOUNT_X)*(x-MOUNT_X) + y*y)**0.5) - MOUNT_D/2, abs(z - T/2) - (T+3)/2)
    h2 = max((((x+MOUNT_X)*(x+MOUNT_X) + y*y)**0.5) - MOUNT_D/2, abs(z - T/2) - (T+3)/2)
    s = max(d, -bore, -h1, -h2)
    return 1 if s < 0 else 0
render_and_save(field, "out.stl", __RES__)
"""
        return "part.py", code
    raise ValueError(tool)


def code_enc(tool: str, p: dict, res: float) -> tuple[str, str]:
    if tool == "openscad":
        code = """$fn = 64;
OX=__OX__; OY=__OY__; H=__H__; WT=__WT__; FLOOR=__FLOOR__; CAV_X=OX-2*WT; CAV_Y=OY-2*WT; CAV_H=H-FLOOR;
BOSS_D=__BOSS_D__; BOSS_H=H-7; BOSS_X=__BOSS_X__; BOSS_Y=__BOSS_Y__; HOLE_D=__HOLE_D__;
SLOT_W=__SLOT_W__; SLOT_H=__SLOT_H__; SLOT_Z=__SLOT_Z__;
module shell() {
  difference() {
    union() {
      cube([OX, OY, H]);
      for (y = [-15, -5, 5, 15]) translate([OX, OY/2 + y - 1, __FIN_Z__]) cube([__FIN_X__, __FIN_Y__, __FIN_H__]);
    }
    translate([WT, WT, FLOOR]) cube([CAV_X, CAV_Y, CAV_H + 1]);
  }
}
translate([-OX/2, -OY/2, 0]) difference() {
  union() {
    shell();
    for (sx = [-1, 1]) for (sy = [-1, 1])
      translate([OX/2 + sx*BOSS_X, OY/2 + sy*BOSS_Y, FLOOR]) cylinder(h = BOSS_H, d = BOSS_D);
  }
  for (sx = [-1, 1]) for (sy = [-1, 1])
    translate([OX/2 + sx*BOSS_X, OY/2 + sy*BOSS_Y, -1]) cylinder(h = H - 2, d = HOLE_D);
  for (x = [-18, -6, 6, 18])
    translate([OX/2 + x - SLOT_W/2, -1, SLOT_Z]) cube([SLOT_W, WT + 2, SLOT_H]);
  translate([OX/2 - 8, OY - WT - 1, 8]) cube([16, WT + 2, 8]);
}
"""
        return "part.scad", code
    if tool == "cadquery":
        code = """import cadquery as cq
OX=__OX__; OY=__OY__; H=__H__; WT=__WT__; FLOOR=__FLOOR__
CAV_X=OX-2*WT; CAV_Y=OY-2*WT; CAV_H=H-FLOOR
BOSS_D=__BOSS_D__; BOSS_H=H-7; BOSS_X=__BOSS_X__; BOSS_Y=__BOSS_Y__; HOLE_D=__HOLE_D__
SLOT_W=__SLOT_W__; SLOT_H=__SLOT_H__; SLOT_Z=__SLOT_Z__
part = cq.Solid.makeBox(OX, OY, H, cq.Vector(-OX/2, -OY/2, 0))
for y in (-15, -5, 5, 15):
    part = part.fuse(cq.Solid.makeBox(__FIN_X__, __FIN_Y__, __FIN_H__, cq.Vector(OX/2, y-1, __FIN_Z__)))
part = part.cut(cq.Solid.makeBox(CAV_X, CAV_Y, CAV_H+1, cq.Vector(-CAV_X/2, -CAV_Y/2, FLOOR)))
for sx in (-1, 1):
    for sy in (-1, 1):
        part = part.fuse(cq.Solid.makeCylinder(BOSS_D/2, BOSS_H, cq.Vector(sx*BOSS_X, sy*BOSS_Y, FLOOR), cq.Vector(0,0,1)))
for sx in (-1, 1):
    for sy in (-1, 1):
        part = part.cut(cq.Solid.makeCylinder(HOLE_D/2, H-3, cq.Vector(sx*BOSS_X, sy*BOSS_Y, -1), cq.Vector(0,0,1)))
for x in (-18, -6, 6, 18):
    part = part.cut(cq.Solid.makeBox(SLOT_W, WT+2, SLOT_H, cq.Vector(x-SLOT_W/2, -OY/2-1, SLOT_Z)))
part = part.cut(cq.Solid.makeBox(16, WT+2, 8, cq.Vector(-8, OY/2-WT-1, 8)))
cq.exporters.export(part, "out.stl")
"""
        return "part.py", code
    if tool == "build123d":
        code = """from build123d import *
OX=__OX__; OY=__OY__; H=__H__; WT=__WT__; FLOOR=__FLOOR__
CAV_X=OX-2*WT; CAV_Y=OY-2*WT; CAV_H=H-FLOOR
BOSS_D=__BOSS_D__; BOSS_H=H-7; BOSS_X=__BOSS_X__; BOSS_Y=__BOSS_Y__; HOLE_D=__HOLE_D__
SLOT_W=__SLOT_W__; SLOT_H=__SLOT_H__; SLOT_Z=__SLOT_Z__
part = Box(OX, OY, H, align=(Align.CENTER,Align.CENTER,Align.MIN))
for y in (-15, -5, 5, 15):
    part += Pos(OX/2+__FIN_X__/2, y, __FIN_Z__+__FIN_H__/2) * Box(__FIN_X__, __FIN_Y__, __FIN_H__)
part -= Pos(0, 0, FLOOR) * Box(CAV_X, CAV_Y, CAV_H+1, align=(Align.CENTER,Align.CENTER,Align.MIN))
for sx in (-1, 1):
    for sy in (-1, 1):
        part += Pos(sx*BOSS_X, sy*BOSS_Y, FLOOR) * Cylinder(BOSS_D/2, BOSS_H, align=(Align.CENTER,Align.CENTER,Align.MIN))
for sx in (-1, 1):
    for sy in (-1, 1):
        part -= Pos(sx*BOSS_X, sy*BOSS_Y, -1) * Cylinder(HOLE_D/2, H-2, align=(Align.CENTER,Align.CENTER,Align.MIN))
for x in (-18, -6, 6, 18):
    part -= Pos(x, -OY/2-1+ (WT+2)/2, SLOT_Z+SLOT_H/2) * Box(SLOT_W, WT+2, SLOT_H)
part -= Pos(0, OY/2-WT-1+(WT+2)/2, 12) * Box(16, WT+2, 8)
export_stl(part, "out.stl")
"""
        return "part.py", code
    if tool == "freecad":
        code = """import FreeCAD as App
import Part
OX=__OX__; OY=__OY__; H=__H__; WT=__WT__; FLOOR=__FLOOR__
CAV_X=OX-2*WT; CAV_Y=OY-2*WT; CAV_H=H-FLOOR
BOSS_D=__BOSS_D__; BOSS_H=H-7; BOSS_X=__BOSS_X__; BOSS_Y=__BOSS_Y__; HOLE_D=__HOLE_D__
SLOT_W=__SLOT_W__; SLOT_H=__SLOT_H__; SLOT_Z=__SLOT_Z__
part = Part.makeBox(OX, OY, H, App.Vector(-OX/2, -OY/2, 0))
for y in (-15, -5, 5, 15):
    part = part.fuse(Part.makeBox(__FIN_X__, __FIN_Y__, __FIN_H__, App.Vector(OX/2, y-1, __FIN_Z__)))
part = part.cut(Part.makeBox(CAV_X, CAV_Y, CAV_H+1, App.Vector(-CAV_X/2, -CAV_Y/2, FLOOR)))
for sx in (-1, 1):
    for sy in (-1, 1):
        part = part.fuse(Part.makeCylinder(BOSS_D/2, BOSS_H, App.Vector(sx*BOSS_X, sy*BOSS_Y, FLOOR), App.Vector(0,0,1)))
for sx in (-1, 1):
    for sy in (-1, 1):
        part = part.cut(Part.makeCylinder(HOLE_D/2, H-3, App.Vector(sx*BOSS_X, sy*BOSS_Y, -1), App.Vector(0,0,1)))
for x in (-18, -6, 6, 18):
    part = part.cut(Part.makeBox(SLOT_W, WT+2, SLOT_H, App.Vector(x-SLOT_W/2, -OY/2-1, SLOT_Z)))
part = part.cut(Part.makeBox(16, WT+2, 8, App.Vector(-8, OY/2-WT-1, 8)))
part = part.removeSplitter()
part.exportStl("out.stl")
"""
        return "part.py", code
    if tool == "solidcraft":
        code = """import os
import solidcraft as sc
OX=__OX__; OY=__OY__; H=__H__; WT=__WT__; FLOOR=__FLOOR__
CAV_X=OX-2*WT; CAV_Y=OY-2*WT; CAV_H=H-FLOOR
BOSS_D=__BOSS_D__; BOSS_H=H-7; BOSS_X=__BOSS_X__; BOSS_Y=__BOSS_Y__; HOLE_D=__HOLE_D__
SLOT_W=__SLOT_W__; SLOT_H=__SLOT_H__; SLOT_Z=__SLOT_Z__
with sc.session() as d:
    d.cmd.solid.box(length=OX, width=OY, height=H, center=[0,0,H/2], body_name="Part")
    for y in (-15, -5, 5, 15):
        d.cmd.solid.box(length=__FIN_X__, width=__FIN_Y__, height=__FIN_H__,
                        center=[OX/2+__FIN_X__/2, y, __FIN_Z__+__FIN_H__/2], operation="join", targets=["Part"])
    d.cmd.solid.box(length=CAV_X, width=CAV_Y, height=CAV_H+1, center=[0,0,FLOOR+(CAV_H+1)/2],
                    operation="cut", targets=["Part"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            d.cmd.solid.cylinder(radius=BOSS_D/2, height=BOSS_H, base=[sx*BOSS_X, sy*BOSS_Y, FLOOR], axis="Z",
                                 operation="join", targets=["Part"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            d.cmd.solid.cylinder(radius=HOLE_D/2, height=H-2, base=[sx*BOSS_X, sy*BOSS_Y, -1], axis="Z",
                                 operation="cut", targets=["Part"])
    for x in (-18, -6, 6, 18):
        d.cmd.solid.box(length=SLOT_W, width=WT+2, height=SLOT_H, center=[x, -OY/2-1+(WT+2)/2, SLOT_Z+SLOT_H/2],
                        operation="cut", targets=["Part"])
    d.cmd.solid.box(length=16, width=WT+2, height=8, center=[0, OY/2-WT-1+(WT+2)/2, 12], operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
        return "part.py", code
    if tool == "xyzcadrs":
        code = """from numba import njit
from xyzcadrs import render_and_save
OX=__OX__; OY=__OY__; H=__H__; WT=__WT__; FLOOR=__FLOOR__
CAV_X=OX-2*WT; CAV_Y=OY-2*WT; CAV_H=H-FLOOR
BOSS_D=__BOSS_D__; BOSS_H=H-7; BOSS_X=__BOSS_X__; BOSS_Y=__BOSS_Y__; HOLE_D=__HOLE_D__
SLOT_W=__SLOT_W__; SLOT_H=__SLOT_H__; SLOT_Z=__SLOT_Z__
@njit
def field(p):
    x,y,z,par = p
    hx=OX/2; hy=OY/2
    if x < -hx-2 or x > hx+8 or y < -hy-2 or y > hy+2 or z < -2 or z > H+2:
        return 0
    outer = (abs(x) <= hx) and (abs(y) <= hy) and (0 <= z <= H)
    fin = (hx <= x <= hx+__FIN_X__) and (__FIN_Z__ <= z <= __FIN_Z__+__FIN_H__) and (
          abs(y+15) <= __FIN_Y__/2 or abs(y+5) <= __FIN_Y__/2 or abs(y-5) <= __FIN_Y__/2 or abs(y-15) <= __FIN_Y__/2)
    cavity = (abs(x) <= CAV_X/2) and (abs(y) <= CAV_Y/2) and (FLOOR <= z <= H+1)
    solid = (outer and not cavity) or fin
    boss = False
    for sx in (-1,1):
        for sy in (-1,1):
            if ((x-sx*BOSS_X)*(x-sx*BOSS_X) + (y-sy*BOSS_Y)*(y-sy*BOSS_Y) <= (BOSS_D/2)*(BOSS_D/2)) and (FLOOR <= z <= H-4):
                boss = True
            if ((x-sx*BOSS_X)*(x-sx*BOSS_X) + (y-sy*BOSS_Y)*(y-sy*BOSS_Y) <= (HOLE_D/2)*(HOLE_D/2)) and (0 <= z <= H-3):
                return 0
    solid = solid or boss
    if not solid:
        return 0
    if (-hy <= y <= -hy+WT+1) and (SLOT_Z <= z <= SLOT_Z+SLOT_H):
        if (abs(x+18) <= SLOT_W/2) or (abs(x+6) <= SLOT_W/2) or (abs(x-6) <= SLOT_W/2) or (abs(x-18) <= SLOT_W/2):
            return 0
    if (hy-WT-1 <= y <= hy+1) and (abs(x) <= 8) and (8 <= z <= 16):
        return 0
    return 1
render_and_save(field, "out.stl", __RES__)
"""
        return "part.py", code
    if tool == "xyzcadrs_fuzzyometry":
        code = """from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb
OX=__OX__; OY=__OY__; H=__H__; WT=__WT__; FLOOR=__FLOOR__
CAV_X=OX-2*WT; CAV_Y=OY-2*WT; CAV_H=H-FLOOR
BOSS_D=__BOSS_D__; BOSS_H=H-7; BOSS_X=__BOSS_X__; BOSS_Y=__BOSS_Y__; HOLE_D=__HOLE_D__
SLOT_W=__SLOT_W__; SLOT_H=__SLOT_H__; SLOT_Z=__SLOT_Z__
@njit
def field(p):
    x,y,z,par = p
    if x < -OX/2-2 or x > OX/2+8 or y < -OY/2-2 or y > OY/2+2 or z < -2 or z > H+2:
        return 0
    outer = fzb.fz_cuboid((x, y, z-H/2), (OX, OY, H), 0.0)
    cavity = fzb.fz_cuboid((x, y, z-(FLOOR+(CAV_H+1)/2)), (CAV_X, CAV_Y, CAV_H+1), 0.0)
    d = max(outer, -cavity)
    for yy in (-15.0, -5.0, 5.0, 15.0):
        fin = fzb.fz_cuboid((x-(OX/2+__FIN_X__/2), y-yy, z-(__FIN_Z__+__FIN_H__/2)),
                            (__FIN_X__, __FIN_Y__, __FIN_H__), 0.0)
        d = min(d, fin)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cx = sx*BOSS_X; cy = sy*BOSS_Y
            boss = max(((x-cx)*(x-cx)+(y-cy)*(y-cy))**0.5 - BOSS_D/2, abs(z-(FLOOR+BOSS_H/2))-BOSS_H/2)
            d = min(d, boss)
            hole = max(((x-cx)*(x-cx)+(y-cy)*(y-cy))**0.5 - HOLE_D/2, abs(z-(H-4)/2)-(H-4)/2)
            d = max(d, -hole)
    for sx in (-18.0, -6.0, 6.0, 18.0):
        slot = fzb.fz_cuboid((x-sx, y-(-OY/2+WT/2), z-(SLOT_Z+SLOT_H/2)), (SLOT_W, WT+1, SLOT_H), 0.0)
        d = max(d, -slot)
    cable = fzb.fz_cuboid((x, y-(OY/2-WT/2), z-12), (16.0, WT+1, 8.0), 0.0)
    d = max(d, -cable)
    return 1 if d < 0 else 0
render_and_save(field, "out.stl", __RES__)
"""
        return "part.py", code
    raise ValueError(tool)


def code_org(tool: str, p: dict, res: float) -> tuple[str, str]:
    if tool == "openscad":
        code = """$fn = 64;
BASE_R=__BASE_R__; BASE_H=__BASE_H__; STEM_R=__STEM_R__; STEM_Z=__STEM_Z__;
ARCH_R=__ARCH_R__; BALL_R=__BALL_R__;
union() {
  cylinder(h = BASE_H, r = BASE_R);
  for (i = [0 : 4]) translate([0, 0, 8 + i * (STEM_Z - 8) / 4]) sphere(r = STEM_R);
  for (k = [0 : 12]) translate([ARCH_R * cos(k * 15), 0, STEM_Z + ARCH_R * sin(k * 15)]) sphere(r = BALL_R);
}
"""
        return "part.scad", code
    if tool == "cadquery":
        code = """import cadquery as cq
import math
BASE_R=__BASE_R__; BASE_H=__BASE_H__; STEM_R=__STEM_R__; STEM_Z=__STEM_Z__
ARCH_R=__ARCH_R__; BALL_R=__BALL_R__
def sphere(r, c):
    return cq.Solid.makeSphere(r, c, angleDegrees1=-90, angleDegrees2=90, angleDegrees3=360)
part = cq.Solid.makeCylinder(BASE_R, BASE_H, cq.Vector(0,0,0), cq.Vector(0,0,1))
for i in range(5):
    zc = 8 + i * (STEM_Z - 8) / 4.0
    part = part.fuse(sphere(STEM_R, cq.Vector(0,0,zc)))
for k in range(13):
    a = math.radians(k * 15)
    part = part.fuse(sphere(BALL_R, cq.Vector(ARCH_R*math.cos(a), 0, STEM_Z + ARCH_R*math.sin(a))))
part = part.clean()
cq.exporters.export(part, "out.stl")
"""
        return "part.py", code
    if tool == "build123d":
        code = """from build123d import *
import math
BASE_R=__BASE_R__; BASE_H=__BASE_H__; STEM_R=__STEM_R__; STEM_Z=__STEM_Z__
ARCH_R=__ARCH_R__; BALL_R=__BALL_R__
part = Cylinder(BASE_R, BASE_H, align=(Align.CENTER,Align.CENTER,Align.MIN))
for i in range(5):
    zc = 8 + i * (STEM_Z - 8) / 4.0
    part += Pos(0,0,zc) * Sphere(STEM_R)
for k in range(13):
    a = math.radians(k * 15)
    part += Pos(ARCH_R*math.cos(a), 0, STEM_Z + ARCH_R*math.sin(a)) * Sphere(BALL_R)
part = part.clean()
export_stl(part, "out.stl")
"""
        return "part.py", code
    if tool == "freecad":
        code = """import FreeCAD as App
import Part, math
BASE_R=__BASE_R__; BASE_H=__BASE_H__; STEM_R=__STEM_R__; STEM_Z=__STEM_Z__
ARCH_R=__ARCH_R__; BALL_R=__BALL_R__
part = Part.makeCylinder(BASE_R, BASE_H, App.Vector(0,0,0), App.Vector(0,0,1))
for i in range(5):
    zc = 8 + i * (STEM_Z - 8) / 4.0
    part = part.fuse(Part.makeSphere(STEM_R, App.Vector(0,0,zc)))
for k in range(13):
    a = math.radians(k * 15)
    part = part.fuse(Part.makeSphere(BALL_R, App.Vector(ARCH_R*math.cos(a), 0, STEM_Z + ARCH_R*math.sin(a))))
part = part.removeSplitter()
part.exportStl("out.stl")
"""
        return "part.py", code
    if tool == "solidcraft":
        code = """import os, math
import solidcraft as sc
BASE_R=__BASE_R__; BASE_H=__BASE_H__; STEM_R=__STEM_R__; STEM_Z=__STEM_Z__
ARCH_R=__ARCH_R__; BALL_R=__BALL_R__
with sc.session() as d:
    d.cmd.solid.cylinder(radius=BASE_R, height=BASE_H, base=[0,0,0], axis="Z", body_name="Part")
    for i in range(5):
        zc = 8 + i * (STEM_Z - 8) / 4.0
        d.cmd.solid.sphere(radius=STEM_R, center=[0,0,zc], operation="join", targets=["Part"])
    for k in range(13):
        a = math.radians(k * 15)
        d.cmd.solid.sphere(radius=BALL_R, center=[ARCH_R*math.cos(a), 0, STEM_Z + ARCH_R*math.sin(a)],
                           operation="join", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
        return "part.py", code
    if tool == "xyzcadrs":
        code = """import math
from numba import njit
from xyzcadrs import render_and_save
BASE_R=__BASE_R__; BASE_H=__BASE_H__; STEM_R=__STEM_R__; STEM_Z=__STEM_Z__
ARCH_R=__ARCH_R__; BALL_R=__BALL_R__
@njit
def field(p):
    x,y,z,par = p
    if x < -24 or x > 24 or y < -24 or y > 24 or z < -2 or z > STEM_Z + 21:
        return 0
    solid = (x*x + y*y <= BASE_R*BASE_R) and (0.0 <= z <= BASE_H)
    if not solid:
        for i in range(5):
            zc = 8.0 + i * (STEM_Z - 8.0) / 4.0
            if x*x + y*y + (z-zc)*(z-zc) <= STEM_R*STEM_R:
                solid = True
                break
    if not solid:
        for k in range(13):
            a = k * 3.141592653589793 / 12.0
            cx = ARCH_R * math.cos(a)
            cz = STEM_Z + ARCH_R * math.sin(a)
            if (x-cx)*(x-cx) + y*y + (z-cz)*(z-cz) <= BALL_R*BALL_R:
                solid = True
                break
    return 1 if solid else 0
render_and_save(field, "out.stl", __RES__)
"""
        return "part.py", code
    if tool == "xyzcadrs_fuzzyometry":
        code = """import math
from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb
from fuzzyometry import combinations as cmb
BASE_R=__BASE_R__; BASE_H=__BASE_H__; STEM_R=__STEM_R__; STEM_Z=__STEM_Z__
ARCH_R=__ARCH_R__; BALL_R=__BALL_R__
@njit
def field(p):
    x,y,z,par = p
    if x < -24 or x > 24 or y < -24 or y > 24 or z < -2 or z > STEM_Z + 21:
        return 0
    d = max((x*x + y*y)**0.5 - BASE_R, abs(z - BASE_H/2) - BASE_H/2)
    for i in range(5):
        zc = 8.0 + i * (STEM_Z - 8.0) / 4.0
        d = cmb.fz_or_chamfer(1.5, d, fzb.fz_sphere((x, y, z-zc), STEM_R))
    for k in range(13):
        a = k * 3.141592653589793 / 12.0
        cx = ARCH_R * math.cos(a)
        cz = STEM_Z + ARCH_R * math.sin(a)
        d = cmb.fz_or_chamfer(1.5, d, fzb.fz_sphere((x-cx, y, z-cz), BALL_R))
    return 1 if d < 0 else 0
render_and_save(field, "out.stl", __RES__)
"""
        return "part.py", code
    raise ValueError(tool)


CODE_FUN = {"D1_lagerbock": code_mech, "D2_gehaeuse": code_enc, "D3_griff": code_org}
ENV_EXTRA = {"freecad": {"QT_QPA_PLATFORM": "offscreen"}}
_math_import_patch = "__import__('math').cos(a1)"  # replaced below for numba (math.cos works in njit)


def render_code(part_id, tool, variant=False):
    spec = PARTS[part_id]
    p = spec["variant"] if variant else spec["base"]
    fn, code = CODE_FUN[part_id](tool, p, spec["res"])
    for k, v in p.items():
        code = code.replace(f"__{k}__", str(v))
    code = code.replace("__RES__", str(spec["res"]))
    return fn, code


def cmd_for(tool, fn):
    if tool == "openscad":
        return ["tools/squashfs-root/AppRun", "-o", "out.stl", fn]
    if tool == "freecad":
        return ["tools/conda-cad/bin/freecadcmd", fn]
    return [".venv/bin/python", fn]


def clean_and_repair(mesh):
    """Mesh cleanup: remove degenerate/duplicate faces, tiny slivers, non-manifold fins; fill small holes."""
    flags = {"sliver_removed": False, "repaired_faces": 0, "filled_loops": 0}
    if len(mesh.faces):
        mesh.update_faces(mesh.nondegenerate_faces())
        mesh.update_faces(mesh.unique_faces())
        mesh.remove_unreferenced_vertices()
    n_comp = 1
    if len(mesh.faces):
        comps = trimesh.graph.connected_components(mesh.face_adjacency, min_len=1,
                                                   nodes=np.arange(len(mesh.faces)))
        tris = mesh.triangles
        sv = np.einsum("ij,ij->i", tris[:, 0], np.cross(tris[:, 1], tris[:, 2])) / 6.0
        cvol = np.array([abs(float(sv[idx].sum())) for idx in comps])
        total_cv = float(cvol.sum())
        keep = [i for i in range(len(comps)) if total_cv > 0 and cvol[i] >= 1e-3 * total_cv]
        if not keep:
            keep = [int(np.argmax(cvol))]
        if len(keep) < len(comps):
            flags["sliver_removed"] = True
            mask = np.zeros(len(mesh.faces), dtype=bool)
            for i in keep:
                mask[comps[i]] = True
            mesh.update_faces(mask)
            mesh.remove_unreferenced_vertices()
        n_comp = len(keep)
    # remove fins: faces touching >= 2 non-manifold/boundary edges, iterate
    from collections import defaultdict
    for _ in range(20):
        ef = defaultdict(list)
        for fi, tri in enumerate(mesh.faces):
            for a, b in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
                ef[tuple(sorted((int(a), int(b))))].append(fi)
        bad_count = defaultdict(int)
        for e, fs in ef.items():
            if len(fs) != 2:
                for fi in fs:
                    bad_count[fi] += 1
        rem = [fi for fi, c in bad_count.items() if c >= 2]
        if not rem:
            break
        mask = np.ones(len(mesh.faces), dtype=bool)
        mask[rem] = False
        mesh.update_faces(mask)
        mesh.remove_unreferenced_vertices()
        flags["repaired_faces"] += len(rem)
    # fill small boundary loops (<= 12 edges, <= 10 loops) with a centroid fan
    ef = defaultdict(list)
    for fi, tri in enumerate(mesh.faces):
        for a, b in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
            ef[tuple(sorted((int(a), int(b))))].append(fi)
    boundary = [e for e, fs in ef.items() if len(fs) == 1]
    if boundary:
        adj = defaultdict(list)
        for a, b in boundary:
            adj[a].append(b)
            adj[b].append(a)
        seen, loops = set(), []
        for start in adj:
            if start in seen:
                continue
            loop = [start]
            seen.add(start)
            cur, prev = start, None
            while True:
                nxts = [n for n in adj[cur] if n != prev and n not in seen]
                if not nxts:
                    break
                nxt = nxts[0]
                loop.append(nxt)
                seen.add(nxt)
                prev, cur = cur, nxt
            loops.append(loop)
        if loops and all(len(l) <= 12 for l in loops) and len(loops) <= 10:
            V = [v.copy() for v in mesh.vertices]
            F = [f.copy() for f in mesh.faces]
            for loop in loops:
                pts = mesh.vertices[loop]
                ci = len(V)
                V.append(pts.mean(axis=0))
                for i in range(len(loop)):
                    F.append([loop[i], loop[(i + 1) % len(loop)], ci])
                flags["filled_loops"] += 1
            mesh = trimesh.Trimesh(vertices=np.array(V), faces=np.array(F), process=True)
    if len(mesh.faces) and not mesh.is_winding_consistent:
        try:
            trimesh.repair.fix_normals(mesh)
        except Exception:
            pass
    return mesh, flags, n_comp


def validate(stl, spec, variant):
    out = {"stl": stl, "stl_exists": bool(stl and os.path.exists(stl) and os.path.getsize(stl) > 0)}
    if not out["stl_exists"]:
        return out
    try:
        mesh = trimesh.load(stl, force="mesh", process=True)
        mesh, flags, n_comp = clean_and_repair(mesh)
        v = float(abs(mesh.volume))
        bbox = [float(x) for x in (mesh.bounds[1] - mesh.bounds[0])]
        bbox_ref = spec["bbox_variant"] if variant else spec["bbox"]
        vref = spec["vol_variant"] if variant else spec["vol"]
        wt = bool(mesh.is_watertight and mesh.is_winding_consistent)
        out.update({
            "load_ok": True, "triangles": int(len(mesh.faces)), "watertight": wt,
            "components": n_comp, "sliver_removed": flags["sliver_removed"],
            "repaired_faces": flags["repaired_faces"], "filled_loops": flags["filled_loops"],
            "volume": v, "volume_ref": vref,
            "volume_err_rel": abs(v - vref) / vref if vref else None,
            "bbox": bbox, "bbox_ref": bbox_ref,
            "bbox_err_mm": max(abs(b - r) for b, r in zip(bbox, bbox_ref)),
        })
        try:
            ang = mesh.face_adjacency_angles
            out["sharp_frac_45"] = float(np.mean(ang > math.radians(45))) if len(ang) else 0.0
            out["smooth_frac_30"] = float(np.mean(ang < math.radians(30))) if len(ang) else 0.0
        except Exception:
            pass
        if wt and spec.get("probes"):
            pts = np.array([q["p"] for q in spec["probes"]], dtype=float)
            inside = mesh.contains(pts)
            correct = sum(bool(i) == (q["want"] == "solid") for q, i in zip(spec["probes"], inside))
            out["probes_correct"] = int(correct)
            out["probes_total"] = len(spec["probes"])
            out["probe_acc"] = correct / len(spec["probes"])
            out["failed_probes"] = [
                {"p": q["p"], "want": q["want"], "note": q["note"]} for q, i in zip(spec["probes"], inside)
                if bool(i) != (q["want"] == "solid")
            ][:8]
        else:
            out["probes_correct"] = 0
            out["probes_total"] = len(spec.get("probes", []))
            out["probe_acc"] = 0.0
    except Exception as e:
        out["load_error"] = str(e)[:300]
    return out


def run_one(part_id, tool, variant, tag, timeout=300):
    spec = PARTS[part_id]
    fn, code = render_code(part_id, tool, variant)
    wdir = os.path.join(RUN_DIR, part_id, tool, tag)
    if os.path.exists(wdir):
        shutil.rmtree(wdir)
    os.makedirs(wdir, exist_ok=True)
    with open(os.path.join(wdir, fn), "w") as f:
        f.write(code)
    cmd = cmd_for(tool, fn)
    cmd = [os.path.join(ROOT, cmd[0]) if os.path.exists(os.path.join(ROOT, cmd[0])) else cmd[0]] + cmd[1:]
    env = os.environ.copy(); env.update(ENV_EXTRA.get(tool, {}))
    r = run_guarded(cmd, cwd=wdir, env=env, timeout_s=timeout, max_rss_mb=3200)
    stl = os.path.join(wdir, "out.stl")
    val = validate(stl, spec, variant)
    rec = {
        "part": part_id, "tool": tool, "variant": variant, "tag": tag,
        "exit_code": r.get("exit_code"), "time_s": r.get("time_s"),
        "peak_rss_mb": r.get("peak_rss_mb"), "guard": r.get("guard"),
        "timed_out": r.get("timed_out"), "oom_guard_killed": r.get("oom_guard_killed"),
        "loc": len([l for l in code.splitlines() if l.strip()]),
        "val": val,
    }
    return rec


def main(argv):
    only_parts = [a for a in argv if a in PARTS] or list(PARTS)
    only_tools = [a for a in argv if a in TOOLS] or TOOLS
    reps = 2
    results = []
    for part_id in only_parts:
        for tool in only_tools:
            print(f"=== {part_id} / {tool}", flush=True)
            recs = []
            for i in range(reps):
                r = run_one(part_id, tool, False, f"base_{i}")
                recs.append(r)
                print(f"  base_{i}: exit={r['exit_code']} t={r['time_s']} rss={r['peak_rss_mb']} "
                      f"wt={r['val'].get('watertight')} comp={r['val'].get('components')} "
                      f"probe={r['val'].get('probe_acc')} volerr={r['val'].get('volume_err_rel')} "
                      f"bboxerr={r['val'].get('bbox_err_mm')}", flush=True)
            rv = run_one(part_id, tool, True, "variant")
            print(f"  variant: exit={rv['exit_code']} t={rv['time_s']} wt={rv['val'].get('watertight')} "
                  f"bboxerr={rv['val'].get('bbox_err_mm')} volerr={rv['val'].get('volume_err_rel')}", flush=True)
            results.append({"part": part_id, "tool": tool, "base": recs, "variant": rv})
    out = os.path.join(RES_DIR, "complex_benchmark.json")
    if len(only_parts) == len(PARTS) and len(only_tools) == len(TOOLS):
        with open(out, "w") as f:
            json.dump({"generated": __import__("datetime").datetime.now().isoformat(timespec="seconds"),
                       "records": results}, f, indent=2, ensure_ascii=False)
        print("saved", out)
    else:
        tag = "_".join(only_parts) + "__" + "_".join(only_tools)
        with open(out.replace(".json", f".partial_{tag}.json"), "w") as f:
            json.dump({"records": results}, f, indent=2, ensure_ascii=False)
        print("saved partial")


if __name__ == "__main__":
    main(sys.argv[1:])
