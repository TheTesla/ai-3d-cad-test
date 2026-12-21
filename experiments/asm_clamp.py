"""E17-A2: Baugruppe Schraubzwinge (F-clamp) — 9 mechanism parts + 2 test workpieces.

Frame: bar along x (0..300), y width, z up; bar top z=0; clamping faces at z=80.
Opening s = distance between the fixed pad face (x=28) and the swivel pad face (x=28+s).
Coarse positioning: sliding arm pin at local x=8 engages bar holes at x=50+20k -> X_slide=42+20k.
Continuous clamping: spindle TR12x3 through the arm boss (28 mm engagement).
"""
from __future__ import annotations
import json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import assembly_engine as ae

MECH = "clamp"
PITCH = 3.0
HOLE_X0, HOLE_PITCH, N_HOLES = 50.0, 20.0, 12

_SRC = {}
_SRC["schiene"] = '''import cadquery as cq
p = cq.Solid.makeBox(300, 25, 8, cq.Vector(0, -12.5, -8))
for k in range(12):
    p = p.cut(cq.Solid.makeCylinder(3.5, 10, cq.Vector(50 + 20 * k, 0, -9), cq.Vector(0, 0, 1)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_SRC["festbuegel"] = '''import cadquery as cq
p = cq.Solid.makeBox(22, 28, 136, cq.Vector(0, -14, -16))
# Verstaerkungsrippe unter dem Arm
rib = cq.Solid.makeBox(18, 8, 90, cq.Vector(4, -4, 8))
p = p.fuse(rib)
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_SRC["gleitbuegel"] = '''import cadquery as cq
p = cq.Solid.makeBox(30, 28, 24, cq.Vector(0, -14, -16))
riser = cq.Solid.makeBox(14, 26, 92, cq.Vector(16, -13, 8))
p = p.fuse(riser)
boss = cq.Solid.makeCylinder(14.0, 28.0, cq.Vector(2, 0, 80), cq.Vector(1, 0, 0))
p = p.fuse(boss)
p = p.cut(cq.Solid.makeBox(34, 25.5, 8.3, cq.Vector(-2, -12.75, -8.15)))
p = p.cut(cq.Solid.makeCylinder(3.1, 26.5, cq.Vector(8, 0, -17), cq.Vector(0, 0, 1)))
p = p.cut(cq.Solid.makeCylinder(6.15, 34.0, cq.Vector(-1, 0, 80), cq.Vector(1, 0, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_SRC["spindel"] = '''import cadquery as cq
ball = cq.Solid.makeSphere(5.2, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), -90, 90, 360)
shaft = cq.Solid.makeCylinder(6.0, 110.0, cq.Vector(2, 0, 0), cq.Vector(1, 0, 0))
head = cq.Solid.makeCylinder(10.0, 12.0, cq.Vector(100, 0, 0), cq.Vector(1, 0, 0))
p = ball.fuse(shaft).fuse(head)
p = p.cut(cq.Solid.makeCylinder(4.2, 24.0, cq.Vector(106, -12, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_SRC["handgriff"] = '''import cadquery as cq
p = cq.Solid.makeCylinder(4.0, 110.0, cq.Vector(0, -55, 0), cq.Vector(0, 1, 0))
for y0 in (47, -55):
    p = p.fuse(cq.Solid.makeCylinder(6.5, 8.0, cq.Vector(0, y0, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_SRC["druckplatte"] = '''import cadquery as cq
p = cq.Solid.makeCylinder(13.0, 8.0, cq.Vector(0, 0, 0), cq.Vector(1, 0, 0))
p = p.cut(cq.Solid.makeSphere(5.4, cq.Vector(8, 0, 0), cq.Vector(0, 0, 1), -90, 90, 360))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_SRC["backe_fest"] = '''import cadquery as cq
p = cq.Solid.makeCylinder(13.0, 6.0, cq.Vector(0, 0, 0), cq.Vector(1, 0, 0))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_SRC["steckstift"] = '''import cadquery as cq
p = cq.Solid.makeCylinder(3.0, 25.0, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1))
p = p.fuse(cq.Solid.makeCylinder(6.0, 4.0, cq.Vector(0, 0, 25), cq.Vector(0, 0, 1)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_SRC["werkstueck_30"] = '''import cadquery as cq
p = cq.Solid.makeBox(30, 40, 50, cq.Vector(0, -20, -25))
p.clean()
cq.exporters.export(p, "out.stl")
'''
_SRC["werkstueck_80"] = '''import cadquery as cq
p = cq.Solid.makeBox(80, 40, 50, cq.Vector(0, -20, -25))
p.clean()
cq.exporters.export(p, "out.stl")
'''

_META = {
    "schiene": ("Stahl", "Führungsschiene 300×25×8 mit 12 Rastlöchern Ø7 (Teilung 20 mm)", "#8d99ae", True),
    "festbuegel": ("Stahl", "Festbügel 22×28×136 mit Verstärkungsrippe unter dem Arm", "#6c7a8c", True),
    "gleitbuegel": ("Stahl", "Gleitbügel: Hülse 30×28×24 mit Schienenslot, Riser 14×26×92, Spindelboss Ø28×28, Stiftbohrung Ø6,2, Gewindebohrung TR12", "#4f7096", True),
    "spindel": ("Stahl", "Spindel TR12×3: Kugelkopf Ø10,4, Schaft Ø12×110, Kopf Ø20×12, Handgriffbohrung Ø8,4", "#b0b3b8", True),
    "handgriff": ("Stahl", "Handgriff Ø8×110 mit Endknäufen Ø13", "#9aa0a6", True),
    "druckplatte": ("Stahl", "Druckplatte Ø26×8 mit Kugelpfanne Ø10,8 (Schwenkbacke)", "#7f8c9a", True),
    "backe_fest": ("Stahl", "Feste Druckplatte Ø26×6", "#7f8c9a", True),
    "steckstift": ("Stahl", "Raststift Ø6×25 mit Kopf Ø12×4", "#c9a227", True),
    "werkstueck_30": ("Alu", "Prüf-Werkstück 30×40×50 (Testteil, nicht Teil der Baugruppe)", "#db7f67", False),
    "werkstueck_80": ("Alu", "Prüf-Werkstück 80×40×50 (Testteil, nicht Teil der Baugruppe)", "#db7f67", False),
}
PARTS = {n: {"code": src, "material": _META[n][0], "desc": _META[n][1], "color": _META[n][2]} for n, src in _SRC.items()}
PART_META = _META
ALLOW_CONTACT = [("schiene", "festbuegel"), ("backe_fest", "festbuegel"),
                 ("werkstueck_30", "backe_fest"), ("werkstueck_30", "druckplatte"),
                 ("werkstueck_80", "backe_fest"), ("werkstueck_80", "druckplatte")]

CLAMP_FORCE = 2000.0   # N [ANNAHME]
T_HAND = 4.0           # Nm [ANNAHME]
TR_D2 = 10.5


def x_slide(k):
    return 42.0 + 20.0 * k


def poses(s, k, theta_deg, ws=None):
    xs = x_slide(k)
    p = {
        "schiene": {"T": [0, 0, 0]},
        "festbuegel": {"T": [0, 0, 0]},
        "backe_fest": {"T": [22.0, 0, 80.0]},
        "gleitbuegel": {"T": [xs, 0, 0]},
        "spindel": {"T": [36.0 + s, 0, 80.0], "R": [theta_deg, 0, 0]},
        "handgriff": {"T": [142.0 + s, 0, 80.0], "R": [theta_deg, 0, 0]},
        "druckplatte": {"T": [28.0 + s, 0, 80.0]},
        "steckstift": {"T": [xs + 8.0, 0, -17.0]},
    }
    if ws:
        p[ws] = {"T": [28.0, 0, 80.0]}
    return p


def kinematics(s, k):
    xs = x_slide(k)
    boss0, boss1 = xs + 2.0, xs + 30.0
    shaft0, shaft1 = s + 38.0, s + 148.0
    eng = max(0.0, min(shaft1, boss1) - max(shaft0, boss0))
    pin_x = xs + 8.0
    hole_idx = (pin_x - HOLE_X0) / HOLE_PITCH
    aligned = abs(hole_idx - round(hole_idx)) < 1e-6 and 0 <= round(hole_idx) < N_HOLES
    return {"opening_mm": s, "slide_x_mm": xs, "pin_x_mm": pin_x, "pin_hole_index": int(round(hole_idx)),
            "pin_aligned": bool(aligned), "thread_engagement_mm": round(eng, 2),
            "spindle_angle_deg": 360.0 * s / PITCH, "extended_mm": round(max(0.0, s - (xs - 36.0)), 1),
            "mesh_ok": bool(eng >= 24.0 and aligned)}


def mechanics():
    A_bar = 25 * 8
    sigma_bar = CLAMP_FORCE / A_bar
    W_arm = 28 * 22 ** 2 / 6.0
    sigma_arm = CLAMP_FORCE * 80.0 / W_arm
    I_arm = 28 * 22 ** 3 / 12.0
    f_arm = CLAMP_FORCE * 80.0 ** 3 / (3 * 210000.0 * I_arm)
    lead = math.degrees(math.atan(PITCH / (math.pi * TR_D2)))
    fr = math.degrees(math.atan(0.12))
    eta = math.tan(math.radians(lead)) / math.tan(math.radians(lead + fr))
    F_screw = 2 * math.pi * T_HAND * eta / (PITCH * 1e-3)
    return {"clamp_force_N": CLAMP_FORCE, "bar_tension_MPa": round(sigma_bar, 1),
            "arm_bending_MPa": round(sigma_arm, 1), "arm_deflection_mm": round(f_arm, 3),
            "yield_S235_MPa": 235, "thread_lead_angle_deg": round(lead, 2),
            "friction_angle_deg": round(fr, 2), "self_locking": bool(lead < fr),
            "efficiency_eta": round(eta, 3), "screw_force_N_at_4Nm": round(F_screw, 0),
            "assumption": "F=2000 N, mu=0.12, S235, E=210 GPa [ANNAHME]"}


def make_states():
    specs = [("werkstueck_30mm", 30.0, 2, "werkstueck_30"),
             ("werkstueck_80mm", 80.0, 4, "werkstueck_80"),
             ("max_open_200mm", 200.0, 10, None)]
    st = {}
    for name, s, k, ws in specs:
        kk = kinematics(s, k)
        th = kk["spindle_angle_deg"]
        st[name] = {"poses": poses(s, k, th, ws), "vars": kk,
                    "checks": {"pin_aligned": kk["pin_aligned"], "thread_eng_ge_24mm": kk["thread_engagement_mm"] >= 24.0}}
    return st


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    parts_mech = {n: v for n, v in PARTS.items() if _META[n][3]}
    parts_all = PARTS
    if mode in ("build", "all"):
        print("== build parts")
        built = ae.build_parts(MECH, parts_all)
        json.dump(built, open(os.path.join(ae.RUN_ROOT, MECH, "parts.json"), "w"), indent=1, ensure_ascii=False)
    else:
        built = json.load(open(os.path.join(ae.RUN_ROOT, MECH, "parts.json")))
    states = make_states()
    if mode in ("validate", "all"):
        print("== validate states")
        val = ae.validate_states(MECH, parts_all, states, allow_contact=ALLOW_CONTACT)
        extra = {"mechanics": mechanics(),
                 "kinematics": [kinematics(30, 2), kinematics(80, 4), kinematics(200, 10)],
                 "bom_parts": [n for n in parts_mech],
                 "parts_meta": {k: {"desc": _META[k][1], "material": _META[k][0]} for k in parts_all}}
        ae.save_results(MECH, built, val, states, extra=extra)
        print("VALIDATION", "PASS" if val["pass"] and all(all(v["checks"].values()) for v in val["states"].values()) else "FAIL")
        print(json.dumps(mechanics(), ensure_ascii=False))
    if mode in ("export", "all"):
        ae.save_posed_stls(MECH, parts_all, states)


if __name__ == "__main__":
    main()
