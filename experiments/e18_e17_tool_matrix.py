"""E18 — E17-Assembly-Komponenten im 7-Tool-Vergleich.

Vier repräsentative, komplexe Bauteile aus den E17-Baugruppen werden in allen 7 CAD-Tools
idiomatisch nachgebaut und gegen B-Rep-Referenzen (CadQuery-Build) geprüft:
  E1_schraubstock_koerper  — Schraubstock-Grundkörper (Union mehrerer Quader + Rohr,
                             Bohrungen in X- und Z-Richtung, 4 Führungsbohrungen, 2 Gewinde)
  E2_schraegzahnrad_z17    — schrägverzahntes Evolventenzahnrad (m_n=2, β=15°, z=17, b=16)
  E3_schraubzwinge_schiene — Führungsschiene 300×25×8 mit 12 Rastlöchern Ø7 (Teilung 20)
  E4_cvt_scheibe           — CVT-Kegelscheibe (Ø120, Konus 60→32, Nabe Ø44, Bohrung Ø16,4)
Kein Variantenlauf (die Parametrik ist in E16/E18 separat belegt). Ergebnisse:
experiments/results/e18_e17_matrix.json
"""
from __future__ import annotations
import json, math, os, shutil, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import complex_benchmark as cb
from oom_guard import run_guarded

TOOLS = cb.TOOLS
RUN_DIR = os.path.join(ROOT, "experiments", "e18_runs")
RES = os.path.join(ROOT, "experiments", "results", "e18_e17_matrix.json")
ENV_EXTRA = {"freecad": {"QT_QPA_PLATFORM": "offscreen"}}

# ------------------------------------------------------------------ gear profile helpers
M_N, BETA, ALPHA_N, BACKLASH = 2.0, 15.0, 20.0, 0.08
Z, WIDTH, BORE_R = 17, 16.0, 5.1


def _dims(z):
    beta = math.radians(BETA); an = math.radians(ALPHA_N)
    m_t = M_N / math.cos(beta); at = math.atan(math.tan(an) / math.cos(beta))
    rp = m_t * z / 2.0
    return dict(m_t=m_t, alpha_t=at, rp=rp, rt=rp + M_N, rf=rp - 1.25 * M_N, rb=rp * math.cos(at))


D = _dims(Z)


def profile_pts(z=Z, nsamp=8, nroot=2):
    d = _dims(z)
    rp, rt, rf, rb, at = d["rp"], d["rt"], d["rf"], d["rb"], d["alpha_t"]
    inv_a = math.tan(at) - at
    psi_p = math.pi / (2.0 * z) - BACKLASH / (2.0 * rp)
    phi_root = psi_p + inv_a

    def phi(r):
        ar = math.acos(min(1.0, rb / r))
        return psi_p + inv_a - (math.tan(ar) - ar)
    step = 2.0 * math.pi / z
    rs = [rb + (rt - rb) * i / (nsamp - 1) for i in range(nsamp)]
    pts = []
    for k in range(z):
        th = k * step
        pts.append((rf * math.cos(th - phi_root), rf * math.sin(th - phi_root)))
        for r in rs:
            ph = phi(r); pts.append((r * math.cos(th - ph), r * math.sin(th - ph)))
        for r in rs[::-1]:
            ph = phi(r); pts.append((r * math.cos(th + ph), r * math.sin(th + ph)))
        pts.append((rf * math.cos(th + phi_root), rf * math.sin(th + phi_root)))
        thn = (k + 1) * step
        for q in [th + phi_root + (thn - th - 2 * phi_root) * (i + 1) / (nroot + 1) for i in range(nroot)]:
            pts.append((rf * math.cos(q), rf * math.sin(q)))
    return pts


GPTS = profile_pts()
G_K = math.tan(math.radians(BETA)) / D["rp"]

# ------------------------------------------------------------------ part specs
PARTS = {
    "E1_schraubstock_koerper": dict(
        short="E1 Schraubstockkörper",
        desc="Grundkörper 235×90×84, 3 Quader/1 Rohr gefügt, 7 Bohrungen in X-Richtung, 4 Montagebohrungen Z",
        bbox=[235.0, 90.0, 84.0], vol=361525.8, vol_tol=0.01, res=0.6,
        probes=[
            {"p": [-100, 0, 7], "want": "solid", "note": "Grundplatte"},
            {"p": [-110, 0, 70], "want": "solid", "note": "feste Backe oben"},
            {"p": [-150, 0, 62], "want": "solid", "note": "Spindelrohr"},
            {"p": [-100, 32, 7], "want": "solid", "note": "Grundplatte Führung"},
            {"p": [-120, -30, 54], "want": "solid", "note": "Backe zwischen Bohrungen"},
            {"p": [-150, 0, 47], "want": "void", "note": "Spindelbohrung"},
            {"p": [-110, 0, 42], "want": "void", "note": "Muttertasche"},
            {"p": [-110, 32, 22], "want": "void", "note": "Führungsbohrung"},
            {"p": [-100, 29, 54], "want": "void", "note": "Gewindebohrung"},
            {"p": [-200, 0, 47], "want": "void", "note": "außen"},
            {"p": [-150, 0, -2], "want": "void", "note": "unten"},
            {"p": [-140, 0, 75], "want": "void", "note": "neben Backe"},
        ]),
    "E2_schraegzahnrad_z17": dict(
        short="E2 Schrägzahnrad z17",
        desc="Schrägzahnrad m_n=2, β=15°, z=17, b=16, Evolvente, Backlash 0,08, Bohrung Ø10,2",
        bbox=[2 * D["rt"], WIDTH, 2 * D["rt"]], vol=13727.7, vol_tol=0.006, res=0.4,
        probes=[
            {"p": [D["rp"], 0, 0], "want": "solid", "note": "Zahnteilkreis"},
            {"p": [D["rt"] - 0.3, 0, 0], "want": "solid", "note": "Zahnkopf"},
            {"p": [13.5 * math.cos(math.pi / Z), 0, 13.5 * math.sin(math.pi / Z)], "want": "solid", "note": "Fußkreis"},
            {"p": [0, 0, 0], "want": "void", "note": "Bohrung"},
            {"p": [0, 10, 0], "want": "void", "note": "über Rad"},
            {"p": [0, -9, 0], "want": "void", "note": "unter Rad"},
            {"p": [16 * math.cos(math.pi / Z), 0, 16 * math.sin(math.pi / Z)], "want": "void", "note": "Zahnlücke"},
            {"p": [(D["rt"] - 0.3) * math.cos(math.pi / Z), 0, (D["rt"] - 0.3) * math.sin(math.pi / Z)], "want": "void", "note": "Zahnlücke Kopf"},
            {"p": [22, 0, 0], "want": "void", "note": "außen"},
        ]),
    "E3_schraubzwinge_schiene": dict(
        short="E3 Schienenprofil",
        desc="Führungsschiene 300×25×8 mit 12 Rastlöchern Ø7 (Teilung 20 mm)",
        bbox=[300.0, 25.0, 8.0], vol=300 * 25 * 8 - 12 * math.pi * 3.5 ** 2 * 8, vol_tol=0.004, res=0.5,
        probes=[
            {"p": [25, 0, -4], "want": "solid", "note": "Schiene"},
            {"p": [180, 10, -4], "want": "solid", "note": "Schiene"},
            {"p": [290, -11, -4], "want": "solid", "note": "Schiene Ende"},
            {"p": [100, 0, -4], "want": "solid", "note": "Steg zwischen Löchern"},
            {"p": [50, 0, -4], "want": "void", "note": "Rastloch"},
            {"p": [250, 0, -4], "want": "void", "note": "Rastloch"},
            {"p": [70, 2, -4], "want": "void", "note": "Rastloch"},
            {"p": [10, 13, -4], "want": "void", "note": "seitlich außen"},
            {"p": [100, 0, 1], "want": "void", "note": "oben"},
            {"p": [100, 0, -9], "want": "void", "note": "unten"},
        ]),
    "E4_cvt_scheibe": dict(
        short="E4 CVT-Kegelscheibe",
        desc="Kegelscheibe Ø120, Scheibe 10, Nabe Ø44×10, Konus 60→32 (12,4°), Bohrung Ø16,4",
        bbox=[120.0, 26.16, 120.0], vol=164887.5, vol_tol=0.01, res=0.5,
        probes=[
            {"p": [50, -7, 0], "want": "solid", "note": "Scheibe"},
            {"p": [0, -17, 15], "want": "solid", "note": "Nabe"},
            {"p": [15, -17, 0], "want": "solid", "note": "Nabe"},
            {"p": [30, -1, 0], "want": "solid", "note": "Konus"},
            {"p": [0, 3.5, 20], "want": "solid", "note": "Konus oben"},
            {"p": [0, 3.5, 10], "want": "solid", "note": "Konus innen"},
            {"p": [0, 0, 0], "want": "void", "note": "Bohrung"},
            {"p": [0, -15, 30], "want": "void", "note": "neben Nabe"},
            {"p": [65, -7, 0], "want": "void", "note": "außen"},
            {"p": [0, 6, 0], "want": "void", "note": "über Konus"},
            {"p": [30, 4.5, 20], "want": "void", "note": "über Konus seitlich"},
            {"p": [0, -25, 0], "want": "void", "note": "unter Nabe"},
        ]),
}


# ------------------------------------------------------------------ code generators
def code_e1(tool):
    if tool == "openscad":
        return "part.scad", """$fn = 64;
difference() {
  union() {
    translate([-125,-45,0]) cube([170,90,14]);
    translate([-125,-45,0]) cube([25,90,84]);
    translate([-190,0,47]) rotate([0,90,0]) cylinder(h=65, r=16);
  }
  translate([-126,32,22]) rotate([0,90,0]) cylinder(h=26, r=7);
  translate([-126,-32,22]) rotate([0,90,0]) cylinder(h=26, r=7);
  translate([-126,0,47]) rotate([0,90,0]) cylinder(h=27, r=8.5);
  translate([-121,0,47]) rotate([0,90,0]) cylinder(h=16, r=15.15);
  translate([-189,0,47]) rotate([0,90,0]) cylinder(h=64, r=13.5);
  for (fx=[-80,25]) for (sy=[-32,32]) translate([fx,sy,-1]) cylinder(h=16, r=4.5);
  for (sy=[-30,30]) translate([-114.2,sy,54]) rotate([0,90,0]) cylinder(h=14.5, r=3.3);
}
"""
    if tool == "cadquery":
        return "part.py", """import cadquery as cq
p = cq.Solid.makeBox(170, 90, 14, cq.Vector(-125, -45, 0))
p = p.fuse(cq.Solid.makeBox(25, 90, 84, cq.Vector(-125, -45, 0)))
p = p.fuse(cq.Solid.makeCylinder(16.0, 65.0, cq.Vector(-190, 0, 47), cq.Vector(1, 0, 0)))
for sy in (1, -1):
    p = p.cut(cq.Solid.makeCylinder(7.0, 26, cq.Vector(-126, sy * 32, 22), cq.Vector(1, 0, 0)))
p = p.cut(cq.Solid.makeCylinder(8.5, 27, cq.Vector(-126, 0, 47), cq.Vector(1, 0, 0)))
p = p.cut(cq.Solid.makeCylinder(15.15, 16, cq.Vector(-121, 0, 47), cq.Vector(1, 0, 0)))
p = p.cut(cq.Solid.makeCylinder(13.5, 64, cq.Vector(-189, 0, 47), cq.Vector(1, 0, 0)))
for fx in (-80, 25):
    for sy in (1, -1):
        p = p.cut(cq.Solid.makeCylinder(4.5, 16, cq.Vector(fx, sy * 32, -1), cq.Vector(0, 0, 1)))
for sy in (1, -1):
    p = p.cut(cq.Solid.makeCylinder(3.3, 14.5, cq.Vector(-114.2, sy * 30, 54), cq.Vector(1, 0, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
"""
    if tool == "build123d":
        return "part.py", """from build123d import *
p = Pos(-125,-45,0) * Box(170, 90, 14, align=(Align.MIN, Align.MIN, Align.MIN))
p += Pos(-125,-45,0) * Box(25, 90, 84, align=(Align.MIN, Align.MIN, Align.MIN))
p += Pos(-190,0,47) * Rot(0,90,0) * Cylinder(16, 65, align=(Align.CENTER, Align.CENTER, Align.MIN))
for sy in (1, -1):
    p -= Pos(-126, sy*32, 22) * Rot(0,90,0) * Cylinder(7, 26, align=(Align.CENTER, Align.CENTER, Align.MIN))
p -= Pos(-126,0,47) * Rot(0,90,0) * Cylinder(8.5, 27, align=(Align.CENTER, Align.CENTER, Align.MIN))
p -= Pos(-121,0,47) * Rot(0,90,0) * Cylinder(15.15, 16, align=(Align.CENTER, Align.CENTER, Align.MIN))
p -= Pos(-189,0,47) * Rot(0,90,0) * Cylinder(13.5, 64, align=(Align.CENTER, Align.CENTER, Align.MIN))
for fx in (-80, 25):
    for sy in (1, -1):
        p -= Pos(fx, sy*32, -1) * Cylinder(4.5, 16, align=(Align.CENTER, Align.CENTER, Align.MIN))
for sy in (1, -1):
    p -= Pos(-114.2, sy*30, 54) * Rot(0,90,0) * Cylinder(3.3, 14.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
export_stl(p, "out.stl")
"""
    if tool == "freecad":
        return "part.py", """import FreeCAD as App
import Part
p = Part.makeBox(170, 90, 14, App.Vector(-125, -45, 0))
p = p.fuse(Part.makeBox(25, 90, 84, App.Vector(-125, -45, 0)))
p = p.fuse(Part.makeCylinder(16.0, 65.0, App.Vector(-190, 0, 47), App.Vector(1, 0, 0)))
for sy in (1, -1):
    p = p.cut(Part.makeCylinder(7.0, 26, App.Vector(-126, sy * 32, 22), App.Vector(1, 0, 0)))
p = p.cut(Part.makeCylinder(8.5, 27, App.Vector(-126, 0, 47), App.Vector(1, 0, 0)))
p = p.cut(Part.makeCylinder(15.15, 16, App.Vector(-121, 0, 47), App.Vector(1, 0, 0)))
p = p.cut(Part.makeCylinder(13.5, 64, App.Vector(-189, 0, 47), App.Vector(1, 0, 0)))
for fx in (-80, 25):
    for sy in (1, -1):
        p = p.cut(Part.makeCylinder(4.5, 16, App.Vector(fx, sy * 32, -1), App.Vector(0, 0, 1)))
for sy in (1, -1):
    p = p.cut(Part.makeCylinder(3.3, 14.5, App.Vector(-114.2, sy * 30, 54), App.Vector(1, 0, 0)))
p = p.removeSplitter()
p.exportStl("out.stl")
"""
    if tool == "solidcraft":
        return "part.py", """import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.box(length=170, width=90, height=14, center=[-40, 0, 7], body_name="Part")
    d.cmd.solid.box(length=25, width=90, height=84, center=[-112.5, 0, 42], operation="join", targets=["Part"])
    d.cmd.solid.cylinder(radius=16.0, height=65.0, base=[-190, 0, 47], axis="X", operation="join", targets=["Part"])
    for sy in (1, -1):
        d.cmd.solid.cylinder(radius=7.0, height=26, base=[-126, sy*32, 22], axis="X", operation="cut", targets=["Part"])
    d.cmd.solid.cylinder(radius=8.5, height=27, base=[-126, 0, 47], axis="X", operation="cut", targets=["Part"])
    d.cmd.solid.cylinder(radius=15.15, height=16, base=[-121, 0, 47], axis="X", operation="cut", targets=["Part"])
    d.cmd.solid.cylinder(radius=13.5, height=64, base=[-189, 0, 47], axis="X", operation="cut", targets=["Part"])
    for fx in (-80, 25):
        for sy in (1, -1):
            d.cmd.solid.cylinder(radius=4.5, height=16, base=[fx, sy*32, -1], axis="Z", operation="cut", targets=["Part"])
    for sy in (1, -1):
        d.cmd.solid.cylinder(radius=3.3, height=14.5, base=[-114.2, sy*30, 54], axis="X", operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
    if tool in ("xyzcadrs", "xyzcadrs_fuzzyometry"):
        head = "from numba import njit\n" + ("from fuzzyometry import bodies as fzb\n" if tool.endswith("fuzzyometry") else "") + "from xyzcadrs import render_and_save\n"
        return "part.py", head + """@njit
def field(p):
    x, y, z, par = p
    if x < -192 or x > 47 or y < -47 or y > 47 or z < -2 or z > 86:
        return 0
    solid = ((-125 <= x <= 45) and (-45 <= y <= 45) and (0 <= z <= 14))
    solid = solid or ((-125 <= x <= -100) and (-45 <= y <= 45) and (0 <= z <= 84))
    r2t = y*y + (z-47)*(z-47)
    solid = solid or ((-190 <= x <= -125) and r2t <= 256.0)
    if not solid:
        return 0
    for sy in (32.0, -32.0):
        if ((-126 <= x <= -100) and ((y-sy)*(y-sy) + (z-22)*(z-22) <= 49.0)):
            return 0
    if ((-126 <= x <= -99) and (y*y + (z-47)*(z-47) <= 72.25)):
        return 0
    if ((-121 <= x <= -105) and (y*y + (z-47)*(z-47) <= 229.5225)):
        return 0
    if ((-189 <= x <= -125) and (y*y + (z-47)*(z-47) <= 182.25)):
        return 0
    for fx in (-80.0, 25.0):
        for sy in (32.0, -32.0):
            if ((-1 <= z <= 15) and ((x-fx)*(x-fx) + (y-sy)*(y-sy) <= 20.25)):
                return 0
    for sy in (30.0, -30.0):
        if ((-114.2 <= x <= -99.7) and ((y-sy)*(y-sy) + (z-54)*(z-54) <= 10.89)):
            return 0
    return 1
render_and_save(field, "out.stl", 0.6)
"""
    raise ValueError(tool)


def code_e2(tool):
    if tool == "openscad":
        pts = ",".join(f"[{x:.4f},{y:.4f}]" for x, y in GPTS)
        twist = math.degrees(G_K * WIDTH)
        return "part.scad", f"""$fn = 64;
pts = [{pts}];
difference() {{
  rotate([-90,0,0]) linear_extrude(height={WIDTH}, twist={-twist:.5f}, slices=20, center=true) rotate([0,0,{-twist/2:.5f}]) polygon(points=pts);
  rotate([-90,0,0]) cylinder(h={WIDTH + 2}, r={BORE_R}, center=true);
}}
"""
    if tool == "cadquery":
        pts = ",".join(f"({x:.4f},{y:.4f})" for x, y in GPTS)
        return "part.py", f"""import cadquery as cq, math
W={WIDTH}; K={G_K:.8f}; pts=[{pts}]
wires=[]
for i in range(5):
    yy = -W/2 + W*i/4
    a = K*yy
    ca, sa = math.cos(a), math.sin(a)
    p3=[cq.Vector(px*ca + pz*sa, yy, -px*sa + pz*ca) for px,pz in pts]
    wires.append(cq.Wire.makePolygon(p3 + [p3[0]]))
p = cq.Solid.makeLoft(wires, ruled=False)
p = p.cut(cq.Solid.makeCylinder({BORE_R}, W+2, cq.Vector(0, -W/2-1, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
"""
    if tool == "build123d":
        pts = ",".join(f"({x:.4f},{y:.4f})" for x, y in GPTS)
        return "part.py", f"""from build123d import *
import math
W={WIDTH}; K={G_K:.8f}
pts=[{pts}]
faces=[]
for i in range(5):
    yy = -W/2 + W*i/4
    a = K*yy
    ca, sa = math.cos(a), math.sin(a)
    p3=[Vector(px*ca + pz*sa, yy, -px*sa + pz*ca) for px,pz in pts]
    faces.append(Face(Wire.make_polygon(p3, close=True)))
p = loft(faces)
p -= Pos(0,0,0) * Rot(-90,0,0) * Cylinder({BORE_R}, W+2)
export_stl(p, "out.stl")
"""
    if tool == "freecad":
        pts = ",".join(f"({x:.4f},{y:.4f})" for x, y in GPTS)
        return "part.py", f"""import FreeCAD as App, Part, math
W={WIDTH}; K={G_K:.8f}
pts=[{pts}]
wires=[]
for i in range(5):
    yy = -W/2 + W*i/4
    a = K*yy
    ca, sa = math.cos(a), math.sin(a)
    p3=[App.Vector(px*ca + pz*sa, yy, -px*sa + pz*ca) for px,pz in pts]
    wires.append(Part.makePolygon(p3 + [p3[0]]))
p = Part.makeLoft(wires, True, False, False, 5)
p = p.cut(Part.makeCylinder({BORE_R}, W+2, App.Vector(0, -W/2-1, 0), App.Vector(0, 1, 0)))
p = p.removeSplitter()
p.exportStl("out.stl")
"""
    if tool == "solidcraft":
        # SolidCraft: nativer Verzahnungsbefehl (Stirnrad; keine Helix-Option in joint/gear.insert)
        return "part.py", f"""import os
import solidcraft as sc
with sc.session() as d:
    r = d.cmd.gear.insert(module={M_N}, teeth={Z}, pressure_angle={ALPHA_N}, face_width={WIDTH}, backlash={BACKLASH}, flank_points=8)
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
    if tool in ("xyzcadrs", "xyzcadrs_fuzzyometry"):
        head = "from numba import njit\n" + ("from fuzzyometry import bodies as fzb\n" if tool.endswith("fuzzyometry") else "") + "from xyzcadrs import render_and_save\n"
        d = D
        return "part.py", head + f"""import math
RP={d['rp']:.6f}; RT={d['rt']:.6f}; RF={d['rf']:.6f}; RB={d['rb']:.6f}
Z0={Z}; INV_A={math.tan(d['alpha_t']) - d['alpha_t']:.8f}; PSI_P={math.pi/(2*Z) - BACKLASH/(2*d['rp']):.8f}
STEP=2*math.pi/Z0; KK={G_K:.8f}; W={WIDTH}; BR={BORE_R}
@njit
def field(p):
    x, y, z, par = p
    if y < -W/2-1 or y > W/2+1 or x < -RT-1 or x > RT+1 or z < -RT-1 or z > RT+1:
        return 0
    if y < -W/2 or y > W/2:
        return 0
    r = math.sqrt(x*x + z*z)
    if r < BR:
        return 0
    if r > RT:
        return 0
    if r <= RF:
        return 1
    th = math.atan2(z, x) - KK*y
    q = th / STEP
    dlt = (q - math.floor(q + 0.5)) * STEP
    rr = r if r > RB else RB
    ar = math.acos(RB / rr)
    phi = PSI_P + INV_A - (math.tan(ar) - ar)
    if abs(dlt) <= phi:
        return 1
    return 0
render_and_save(field, "out.stl", 0.4)
"""
    raise ValueError(tool)


def code_e3(tool):
    if tool == "openscad":
        return "part.scad", """$fn = 64;
difference() {
  translate([0,-12.5,-8]) cube([300,25,8]);
  for (k=[0:11]) translate([50+20*k,0,-9]) cylinder(h=10, r=3.5);
}
"""
    if tool == "cadquery":
        return "part.py", """import cadquery as cq
p = cq.Solid.makeBox(300, 25, 8, cq.Vector(0, -12.5, -8))
for k in range(12):
    p = p.cut(cq.Solid.makeCylinder(3.5, 10, cq.Vector(50 + 20 * k, 0, -9), cq.Vector(0, 0, 1)))
p = p.clean()
cq.exporters.export(p, "out.stl")
"""
    if tool == "build123d":
        return "part.py", """from build123d import *
p = Pos(0,-12.5,-8) * Box(300, 25, 8, align=(Align.MIN, Align.MIN, Align.MIN))
for k in range(12):
    p -= Pos(50+20*k, 0, -9) * Cylinder(3.5, 10, align=(Align.CENTER, Align.CENTER, Align.MIN))
export_stl(p, "out.stl")
"""
    if tool == "freecad":
        return "part.py", """import FreeCAD as App, Part
p = Part.makeBox(300, 25, 8, App.Vector(0, -12.5, -8))
for k in range(12):
    p = p.cut(Part.makeCylinder(3.5, 10, App.Vector(50 + 20 * k, 0, -9), App.Vector(0, 0, 1)))
p = p.removeSplitter()
p.exportStl("out.stl")
"""
    if tool == "solidcraft":
        return "part.py", """import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.box(length=300, width=25, height=8, center=[150, 0, -4], body_name="Part")
    for k in range(12):
        d.cmd.solid.cylinder(radius=3.5, height=10, base=[50 + 20*k, 0, -9], axis="Z", operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
    if tool in ("xyzcadrs", "xyzcadrs_fuzzyometry"):
        head = "from numba import njit\n" + ("from fuzzyometry import bodies as fzb\n" if tool.endswith("fuzzyometry") else "") + "from xyzcadrs import render_and_save\n"
        return "part.py", head + """@njit
def field(p):
    x, y, z, par = p
    if x < -1 or x > 301 or y < -14 or y > 14 or z < -9 or z > 1:
        return 0
    if not (0 <= x <= 300 and -12.5 <= y <= 12.5 and -8 <= z <= 0):
        return 0
    for k in range(12):
        hx = 50.0 + 20.0 * k
        if (x-hx)*(x-hx) + y*y <= 12.25:
            return 0
    return 1
render_and_save(field, "out.stl", 0.5)
"""
    raise ValueError(tool)


def code_e4(tool):
    if tool == "openscad":
        return "part.scad", """$fn = 96;
difference() {
  union() {
    translate([0,-12,0]) rotate([-90,0,0]) cylinder(h=10, r=60);
    translate([0,-22,0]) rotate([-90,0,0]) cylinder(h=10, r=22);
    translate([0,-2,0]) rotate([-90,0,0]) cylinder(h=6.16, r1=60, r2=32);
  }
  translate([0,-23,0]) rotate([-90,0,0]) cylinder(h=30, r=8.2);
}
"""
    if tool == "cadquery":
        return "part.py", """import cadquery as cq
p = cq.Solid.makeCylinder(60.0, 10.0, cq.Vector(0, -12, 0), cq.Vector(0, 1, 0))
p = p.fuse(cq.Solid.makeCylinder(22.0, 10.0, cq.Vector(0, -22, 0), cq.Vector(0, 1, 0)))
p = p.fuse(cq.Solid.makeCone(60.0, 32.0, 6.16, cq.Vector(0, -2, 0), cq.Vector(0, 1, 0)))
p = p.cut(cq.Solid.makeCylinder(8.2, 30.0, cq.Vector(0, -23, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
"""
    if tool == "build123d":
        return "part.py", """from build123d import *
R = Rot(-90, 0, 0)
p = Pos(0,-12,0) * R * Cylinder(60, 10, align=(Align.CENTER, Align.CENTER, Align.MIN))
p += Pos(0,-22,0) * R * Cylinder(22, 10, align=(Align.CENTER, Align.CENTER, Align.MIN))
p += Pos(0,-2,0) * R * Cone(60, 32, 6.16, align=(Align.CENTER, Align.CENTER, Align.MIN))
p -= Pos(0,-23,0) * R * Cylinder(8.2, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
export_stl(p, "out.stl")
"""
    if tool == "freecad":
        return "part.py", """import FreeCAD as App, Part
p = Part.makeCylinder(60.0, 10.0, App.Vector(0, -12, 0), App.Vector(0, 1, 0))
p = p.fuse(Part.makeCylinder(22.0, 10.0, App.Vector(0, -22, 0), App.Vector(0, 1, 0)))
p = p.fuse(Part.makeCone(60.0, 32.0, 6.16, App.Vector(0, -2, 0), App.Vector(0, 1, 0)))
p = p.cut(Part.makeCylinder(8.2, 30.0, App.Vector(0, -23, 0), App.Vector(0, 1, 0)))
p = p.removeSplitter()
p.exportStl("out.stl")
"""
    if tool == "solidcraft":
        return "part.py", """import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.cylinder(radius=60, height=10, base=[0,-12,0], axis="Y", body_name="Part")
    d.cmd.solid.cylinder(radius=22, height=10, base=[0,-22,0], axis="Y", operation="join", targets=["Part"])
    d.cmd.solid.cone(radius=60, top_radius=32, height=6.16, base=[0,-2,0], axis="Y", operation="join", targets=["Part"])
    d.cmd.solid.cylinder(radius=8.2, height=30, base=[0,-23,0], axis="Y", operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
    if tool in ("xyzcadrs", "xyzcadrs_fuzzyometry"):
        head = "from numba import njit\n" + ("from fuzzyometry import bodies as fzb\n" if tool.endswith("fuzzyometry") else "") + "import math\nfrom xyzcadrs import render_and_save\n"
        return "part.py", head + """@njit
def field(p):
    x, y, z, par = p
    if x < -62 or x > 62 or z < -62 or z > 62 or y < -24 or y > 8:
        return 0
    r = math.sqrt(x*x + z*z)
    if r < 8.2:
        return 0
    if y >= -22.0 and y <= -12.0:
        return 1 if r <= 22.0 else 0
    if y > -12.0 and y <= -2.0:
        return 1 if r <= 60.0 else 0
    if y > -2.0 and y <= 4.16:
        rc = 60.0 + (32.0 - 60.0) * (y + 2.0) / 6.16
        return 1 if r <= rc else 0
    return 0
render_and_save(field, "out.stl", 0.5)
"""
    raise ValueError(tool)


CODE_FUN = {"E1_schraubstock_koerper": code_e1, "E2_schraegzahnrad_z17": code_e2,
            "E3_schraubzwinge_schiene": code_e3, "E4_cvt_scheibe": code_e4}
FEATURE_NOTE = {("E2_schraegzahnrad_z17", "solidcraft"): "Stirnrad statt Schrägzahnrad (gear.insert ohne Helix-Option)"}


def cmd_for(tool, fn):
    if tool == "openscad":
        return [os.path.join(ROOT, "tools/squashfs-root/AppRun"), "-o", "out.stl", fn]
    if tool == "freecad":
        return [os.path.join(ROOT, "tools/conda-cad/bin/freecadcmd"), fn]
    return [os.path.join(ROOT, ".venv/bin/python"), fn]


def run_one(part_id, tool, timeout=300):
    spec = PARTS[part_id]
    fn, code = CODE_FUN[part_id](tool)
    wdir = os.path.join(RUN_DIR, part_id, tool)
    if os.path.exists(wdir):
        shutil.rmtree(wdir)
    os.makedirs(wdir, exist_ok=True)
    open(os.path.join(wdir, fn), "w").write(code)
    env = os.environ.copy(); env.update(ENV_EXTRA.get(tool, {}))
    r = run_guarded(cmd_for(tool, fn), cwd=wdir, env=env, timeout_s=timeout, max_rss_mb=3200)
    stl = os.path.join(wdir, "out.stl")
    val = cb.validate(stl, spec, False)
    return {"part": part_id, "tool": tool, "exit_code": r.get("exit_code"), "time_s": r.get("time_s"),
            "peak_rss_mb": r.get("peak_rss_mb"), "guard": r.get("guard"),
            "loc": len([l for l in code.splitlines() if l.strip()]),
            "feature_note": FEATURE_NOTE.get((part_id, tool)), "val": val}


def main(argv):
    only_parts = [a for a in argv if a in PARTS] or list(PARTS)
    only_tools = [a for a in argv if a in TOOLS] or TOOLS
    results = []
    for pid in only_parts:
        for tool in only_tools:
            print(f"=== {pid} / {tool}", flush=True)
            rec = run_one(pid, tool)
            v = rec["val"]
            print(f"  exit={rec['exit_code']} t={rec['time_s']} rss={rec['peak_rss_mb']} "
                  f"wt={v.get('watertight')} comp={v.get('components')} probe={v.get('probe_acc')} "
                  f"vol={v.get('volume_err_rel')} bbox={v.get('bbox_err_mm')}", flush=True)
            if v.get("failed_probes"):
                print("   fails:", v["failed_probes"][:3], flush=True)
            results.append(rec)
    tag = "" if (len(only_parts) == len(PARTS) and len(only_tools) == len(TOOLS)) else "_partial"
    out = RES if not tag else RES.replace(".json", f"{tag}.json")
    json.dump({"generated": __import__("datetime").datetime.now().isoformat(timespec="seconds"),
               "records": results}, open(out, "w"), indent=2, ensure_ascii=False)
    print("saved", out)


if __name__ == "__main__":
    main(sys.argv[1:])
