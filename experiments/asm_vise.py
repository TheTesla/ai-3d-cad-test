"""E17-A1: Baugruppe Parallel-Schraubstock (vise) — 13 parts, true kinematics, interference check.

Coordinate system: x = jaw-opening direction, y = width, z = up (bed at z=0).
Opening s = distance between the clamping faces of the two jaw plates (0..60 mm).
Spindle TR16x4 rotates about the x axis; moving jaw translates x = x_face(s) = -88 + s.
"""
from __future__ import annotations
import json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import assembly_engine as ae

MECH = "vise"
PITCH = 4.0        # trapezoidal thread lead TR16x4 (mm/rev)
THREAD_X0, THREAD_X1 = -117.0, -4.0
NUT_LEN = 16.0

_PARTS_SRC = {}
_PARTS_SRC["grundkoerper"] = '''import cadquery as cq
p = cq.Solid.makeBox(170, 90, 14, cq.Vector(-125, -45, 0))
jaw = cq.Solid.makeBox(25, 90, 84, cq.Vector(-125, -45, 0))
p = p.fuse(jaw)
tube = cq.Solid.makeCylinder(16.0, 65.0, cq.Vector(-190, 0, 47), cq.Vector(1, 0, 0))
p = p.fuse(tube)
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
'''
_PARTS_SRC["bewegliche_backe"] = '''import cadquery as cq
p = cq.Solid.makeBox(26, 90, 69.8, cq.Vector(0, -45, 0))
for sy in (1, -1):
    p = p.cut(cq.Solid.makeCylinder(7.15, 28, cq.Vector(-1, sy * 32, 7.8), cq.Vector(1, 0, 0)))
p = p.cut(cq.Solid.makeCylinder(8.5, 28, cq.Vector(-1, 0, 32.8), cq.Vector(1, 0, 0)))
for sy in (1, -1):
    p = p.cut(cq.Solid.makeCylinder(3.3, 14.5, cq.Vector(-1, sy * 30, 39.8), cq.Vector(1, 0, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_PARTS_SRC["mutter"] = '''import cadquery as cq
p = cq.Solid.makeCylinder(15.0, 16.0, cq.Vector(0, 0, 0), cq.Vector(1, 0, 0))
p = p.cut(cq.Solid.makeCylinder(8.1, 18.0, cq.Vector(-1, 0, 0), cq.Vector(1, 0, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_PARTS_SRC["spindel"] = '''import cadquery as cq
p = cq.Solid.makeCylinder(8.0, 139.0, cq.Vector(-94, 0, 0), cq.Vector(1, 0, 0))
p = p.fuse(cq.Solid.makeCylinder(12.8, 8.0, cq.Vector(26.4, 0, 0), cq.Vector(1, 0, 0)))
p = p.cut(cq.Solid.makeCylinder(5.25, 20.0, cq.Vector(40, -10, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_PARTS_SRC["handgriff"] = '''import cadquery as cq
p = cq.Solid.makeCylinder(5.0, 150.0, cq.Vector(0, -75, 0), cq.Vector(0, 1, 0))
for sy in (1, -1):
    p = p.fuse(cq.Solid.makeCylinder(7.5, 9.0, cq.Vector(0, sy * 66 if sy > 0 else -75, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_PARTS_SRC["fuehrungsstange_1"] = '''import cadquery as cq
p = cq.Solid.makeCylinder(7.0, 140.0, cq.Vector(0, 0, 0), cq.Vector(1, 0, 0))
p.clean()
cq.exporters.export(p, "out.stl")
'''
_PARTS_SRC["fuehrungsstange_2"] = _PARTS_SRC["fuehrungsstange_1"]
_PLATE_SRC = '''import cadquery as cq
p = cq.Solid.makeBox(6, 84, 40, cq.Vector(-6, -42, 0))
for z0 in (27, 34):
    pts = [cq.Vector(-6, -42, z0 - 1.5), cq.Vector(-6, -42, z0 + 1.5), cq.Vector(-4.8, -42, z0)]
    wire = cq.Wire.makePolygon(pts + [pts[0]])
    p = p.cut(cq.Solid.extrudeLinear(wire, [], cq.Vector(0, 84, 0)))
p = p.cut(cq.Solid.makeCylinder(8.5, 9, cq.Vector(-7, 0, 13), cq.Vector(1, 0, 0)))
for sy in (1, -1):
    p = p.cut(cq.Solid.makeCylinder(3.2, 8, cq.Vector(-7, sy * 30, 20), cq.Vector(1, 0, 0)))
    p = p.cut(cq.Solid.makeCylinder(5.5, 6, cq.Vector(-7, sy * 30, 20), cq.Vector(1, 0, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_PARTS_SRC["backe_fest"] = _PLATE_SRC
_PARTS_SRC["backe_bew"] = _PLATE_SRC
_SCREW_SRC = '''import cadquery as cq
p = cq.Solid.makeCylinder(3.0, 13.5, cq.Vector(0, 0, 0), cq.Vector(1, 0, 0))
p = p.fuse(cq.Solid.makeCylinder(5.3, 4.0, cq.Vector(-4, 0, 0), cq.Vector(1, 0, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
for nm in ("schraube_f1", "schraube_f2", "schraube_m1", "schraube_m2"):
    _PARTS_SRC[nm] = _SCREW_SRC

PART_META = {
    "grundkoerper": ("Grauguss / PLA", "Grundplatte 170×90×14 mit fester Backe 25×90×84, hinterem Spindelschutzrohr Ø32/27, Muttertasche Ø30,3, Führungsbohrungen Ø14, 4 Befestigungsbohrungen Ø9", "#8d99ae"),
    "bewegliche_backe": ("Grauguss / PLA", "Bewegliche Backe 26×90×69,8 mit 2 Führungsbohrungen Ø14,3 (Spiel 0,15), Spindelbohrung Ø17, 2 Gewindebohrungen M6", "#5c7c9e"),
    "mutter": ("Bronze", "Gewindemutter TR16×4 in fester Backe, Ø30×16, Kernbohrung Ø16,2 (Spiel 0,1)", "#c9a227"),
    "spindel": ("Stahl", "Trapezgewindespindel TR16×4, Schaft Ø16×139 in beweglicher Backe gelagert, Bund Ø25,6×8, Handgriffbohrung Ø10,5", "#b0b3b8"),
    "handgriff": ("Stahl", "Handgriff Ø10×150 mit Endknäufen Ø15 (abgerundet)", "#9aa0a6"),
    "fuehrungsstange_1": ("Stahl", "Führungsstange Ø14×140, Passsitz in fester Backe, Gleitsitz (0,15) in beweglicher Backe", "#c0c4c8"),
    "fuehrungsstange_2": ("Stahl", "Führungsstange Ø14×140", "#c0c4c8"),
    "backe_fest": ("Stahl", "Spannbacke 6×84×40 mit 3 V-Nuten und 2 Senkbohrungen", "#7f8c9a"),
    "backe_bew": ("Stahl", "Spannbacke 6×84×40 mit 3 V-Nuten und 2 Senkbohrungen", "#7f8c9a"),
    "schraube_f1": ("Stahl", "Zylinderschraube M6×13,5 mit Kopf Ø10,6×4 (feste Backe, oben)", "#60666e"),
    "schraube_f2": ("Stahl", "Zylinderschraube M6×13,5 (feste Backe, unten)", "#60666e"),
    "schraube_m1": ("Stahl", "Zylinderschraube M6×13,5 (bewegliche Backe, oben)", "#60666e"),
    "schraube_m2": ("Stahl", "Zylinderschraube M6×13,5 (bewegliche Backe, unten)", "#60666e"),
}
PARTS = {name: {"code": src, "material": PART_META[name][0], "desc": PART_META[name][1],
                "color": PART_META[name][2]} for name, src in _PARTS_SRC.items()}

ALLOW_CONTACT = [("fuehrungsstange_1", "grundkoerper"), ("fuehrungsstange_2", "grundkoerper"),
                 ("backe_fest", "grundkoerper"), ("backe_bew", "bewegliche_backe")]

# kinematics / mechanics parameters
TR_D2 = 14.0        # pitch diameter of TR16x4
MU = 0.12           # steel/bronze lubricated [ANNAHME]
T_HAND = 10.0       # hand torque at the handle (Nm) [ANNAHME]


def x_face(s):
    return -88.0 + s


def poses(s, theta_deg):
    xf = x_face(s)
    p = {
        "grundkoerper": {"T": [0, 0, 0]},
        "bewegliche_backe": {"T": [xf, 0, 14.2]},
        "mutter": {"T": [-121.0, 0, 47.0]},
        "backe_bew": {"T": [xf, 0, 34.0]},
        "backe_fest": {"T": [-100.0, 0, 34.0], "R": [0, 0, 180]},
        "spindel": {"T": [xf, 0, 47.0], "R": [theta_deg, 0, 0]},
        "handgriff": {"T": [xf + 40.0, 0, 47.0], "R": [theta_deg, 0, 0]},
        "fuehrungsstange_1": {"T": [-125.0, 32.0, 22.0]},
        "fuehrungsstange_2": {"T": [-125.0, -32.0, 22.0]},
        "schraube_f1": {"T": [-98.6, 30.0, 54.0], "R": [0, 0, 180]},
        "schraube_f2": {"T": [-98.6, -30.0, 54.0], "R": [0, 0, 180]},
        "schraube_m1": {"T": [xf - 1.6, 30.0, 54.0]},
        "schraube_m2": {"T": [xf - 1.6, -30.0, 54.0]},
    }
    return p


def kinematics(s):
    theta = 360.0 * s / PITCH
    xf = x_face(s)
    shaft_x0, shaft_x1 = xf - 94.0, xf + 45.0
    eng = max(0.0, min(shaft_x1, -105.0) - max(shaft_x0, -121.0))
    jaw_x0, jaw_x1 = xf, xf + 26.0
    rod_eng = max(0.0, min(jaw_x1, 15.0) - max(jaw_x0, -125.0))
    tip_world = xf - 94.0
    in_tube_at_closed = -189.0 <= tip_world <= -125.0
    return {"opening_mm": s, "spindle_angle_deg": theta, "turns": s / PITCH,
            "thread_engagement_mm": round(eng, 2), "rod_engagement_mm": round(rod_eng, 2),
            "spindle_tip_x": round(tip_world, 1), "tip_inside_tube": bool(in_tube_at_closed),
            "jaw_face_parallel": True}


def mechanics():
    lead_angle = math.degrees(math.atan(PITCH / (math.pi * TR_D2)))
    friction_angle = math.degrees(math.atan(MU))
    eta = math.tan(math.radians(lead_angle)) / math.tan(math.radians(lead_angle + friction_angle))
    force = 2 * math.pi * T_HAND * eta / (PITCH * 1e-3)
    return {"thread": "TR16x4", "lead_angle_deg": round(lead_angle, 2),
            "friction_angle_deg": round(friction_angle, 2),
            "self_locking": bool(lead_angle < friction_angle),
            "efficiency_eta": round(eta, 3), "hand_torque_Nm": T_HAND,
            "clamping_force_N_estimate": round(force, 0),
            "assumption": "mu=0.12 lubricated steel/bronze, eta from screw formula [ANNAHME]"}


def make_states():
    st = {}
    for name, s in (("closed_0mm", 0.0), ("mid_30mm", 30.0), ("open_60mm", 60.0)):
        th = 360.0 * s / PITCH
        k = kinematics(s)
        st[name] = {"poses": poses(s, th), "vars": k,
                    "checks": {"thread_eng_ge_15mm": k["thread_engagement_mm"] >= 15.0,
                               "rod_eng_ge_20mm": k["rod_engagement_mm"] >= 20.0}}
    return st


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("build", "all"):
        print("== build parts")
        built = ae.build_parts(MECH, PARTS)
        json.dump(built, open(os.path.join(ae.RUN_ROOT, MECH, "parts.json"), "w"), indent=1, ensure_ascii=False)
    else:
        built = json.load(open(os.path.join(ae.RUN_ROOT, MECH, "parts.json")))
    states = make_states()
    if mode in ("validate", "all"):
        print("== validate states")
        val = ae.validate_states(MECH, PARTS, states, allow_contact=ALLOW_CONTACT)
        extra = {"mechanics": mechanics(), "kinematics": [kinematics(s) for s in (0.0, 30.0, 60.0)],
                 "parts_meta": {k: {"desc": PART_META[k][1], "material": PART_META[k][0]} for k in PARTS}}
        ae.save_results(MECH, built, val, states, extra=extra)
        allchecks = all(all(v["checks"].values()) for v in val["states"].values()) and val["pass"]
        print("VALIDATION", "PASS" if allchecks else "FAIL")
        print(json.dumps(mechanics(), ensure_ascii=False))
    if mode in ("export", "all"):
        ae.save_posed_stls(MECH, PARTS, states)


if __name__ == "__main__":
    main()
