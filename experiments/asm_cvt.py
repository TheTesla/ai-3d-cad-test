"""E17-A5: Baugruppe Keilriemen-CVT (2 Kegelscheibenpaare, variabler Übersetzungsbereich).

Zwei parallele Wellen im Abstand a=180 mm (Achshöhe z=74): Eingangs-Wellenpaar mit fester
Scheibe links und verschiebbarer Scheibe rechts, Ausgangs-Wellenpaar gespiegelt (feste Scheibe
rechts, verschiebbare links), damit die Riemenebene beim Verstellen nahezu konstant bleibt.
Kegel-Halbwinkel alpha=12,4° (tan=0,22), Scheiben-Ø120, Kegel von r=32…60, Riemenbreite 8 mm,
Riemendicke 3 mm, Spaltweite auf Teilkreis 12 mm. Riemenlänge L=623,894 mm (r1=r2=42) bleibt
konstant; zu jeder Eingangsradius r1 wird r2 aus der Riemenlängengleichung gelöst
(2·sqrt(a²−(r2−r1)²)+π(r1+r2)+2(r2−r1)·asin((r2−r1)/a)).
"""
from __future__ import annotations
import json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import assembly_engine as ae

MECH = "cvt"
A_CVT = 180.0
ZAX = 74.0
TAN_A = 0.22
W_GAP = 12.0
BELT_W = 8.0
BELT_T = 3.0
R_NOM = 42.0
L_NOM = 2 * A_CVT + math.pi * 2 * R_NOM
R1_STATES = [32.0, 42.0, 50.0]


def belt_len(r1, r2):
    return (2 * math.sqrt(A_CVT ** 2 - (r2 - r1) ** 2) + math.pi * (r1 + r2)
            + 2 * (r2 - r1) * math.asin((r2 - r1) / A_CVT))


def solve_r2(r1, L=None):
    L = L or L_NOM
    lo, hi = 20.0, 70.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if belt_len(r1, mid) < L:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def T_f1():
    return -W_GAP / 2 + 2 - (60 - R_NOM) * TAN_A


def T_f2():
    return W_GAP / 2 - 2 + (60 - R_NOM) * TAN_A


def Ty_m1(r1):
    return (T_f1() + W_GAP + 2 + (60 - r1) * TAN_A)


def Ty_m2(r2):
    return (T_f2() - W_GAP - 2 - (60 - r2) * TAN_A)


def yc_belt(r1):
    return T_f1() - 2 + (60 - r1) * TAN_A + W_GAP / 2.0


def yc_belt_out(r2):
    return T_f2() + 2 - (60 - r2) * TAN_A - W_GAP / 2.0


def _arc_pts(cx, cz, R, a0, a1, step_deg=4.0):
    n = max(2, int(abs(math.degrees(a1 - a0)) / step_deg) + 1)
    return [(cx + R * math.cos(a0 + (a1 - a0) * i / (n - 1)), cz + R * math.sin(a0 + (a1 - a0) * i / (n - 1))) for i in range(n)]


def belt_polys(r1, r2, t=BELT_T / 2.0):
    beta = math.asin((r2 - r1) / A_CVT)
    n = (-math.sin(beta), math.cos(beta))
    C1 = (0.0, ZAX); C2 = (A_CVT, ZAX)
    a_top = math.pi / 2 + beta
    a_bot = -math.pi / 2 - beta

    def boundary(sign):
        off = sign * t
        p1u = (C1[0] + r1 * n[0] + off * n[0], C1[1] + r1 * n[1] + off * n[1])
        p2u = (C2[0] + r2 * n[0] + off * n[0], C2[1] + r2 * n[1] + off * n[1])
        p1l = (C1[0] - r1 * n[0] - off * n[0], C1[1] - r1 * n[1] - off * n[1])
        p2l = (C2[0] - r2 * n[0] - off * n[0], C2[1] - r2 * n[1] - off * n[1])
        arc2 = _arc_pts(C2[0], C2[1], r2 + off, a_top, a_bot)
        arc1 = _arc_pts(C1[0], C1[1], r1 + off, a_bot, a_bot - (math.pi - 2 * beta))
        return [p1u] + [p2u] + arc2[1:] + [p1l] + arc1[1:] + [p1u]

    return boundary(+1), boundary(-1)


def belt_code(r1, r2, yc):
    outer, inner = belt_polys(r1, r2)
    o = ",".join(f"({x:.4f},{-BELT_W/2:.3f},{z:.4f})" for x, z in outer[:-1])
    i_ = ",".join(f"({x:.4f},{-BELT_W/2:.3f},{z:.4f})" for x, z in inner[:-1])
    return f'''import cadquery as cq
outer=[{o}]
inner=[{i_}]
wo = cq.Wire.makePolygon([cq.Vector(*q) for q in outer] + [cq.Vector(*outer[0])])
wi = cq.Wire.makePolygon([cq.Vector(*q) for q in inner] + [cq.Vector(*inner[0])])
so = cq.Solid.extrudeLinear(wo, [], cq.Vector(0, {BELT_W}, 0))
si = cq.Solid.extrudeLinear(wi, [], cq.Vector(0, {BELT_W}, 0))
p = so.cut(si).translate(cq.Vector(0, {yc:.3f}, 0)).clean()
cq.exporters.export(p, "out.stl")
'''


_SRC = {}
_SRC["gehaeuse"] = '''import cadquery as cq
p = cq.Solid.makeBox(320, 170, 12, cq.Vector(-70, -85, 0))
for y0 in (-85, 75):
    p = p.fuse(cq.Solid.makeBox(320, 10, 130, cq.Vector(-70, y0, 12)))
for xs in (0.0, 180.0):
    for ya in (-86, 74):
        p = p.cut(cq.Solid.makeCylinder(8.2, 14, cq.Vector(xs, ya, 74), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_SRC["welle"] = '''import cadquery as cq
p = cq.Solid.makeCylinder(8.0, 156.0, cq.Vector(0, -78, 0), cq.Vector(0, 1, 0))
for y0 in (60, -66):
    p = p.fuse(cq.Solid.makeCylinder(22.0, 6.0, cq.Vector(0, y0, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_SRC["teller"] = '''import cadquery as cq
p = cq.Solid.makeCylinder(60.0, 10.0, cq.Vector(0, -12, 0), cq.Vector(0, 1, 0))
p = p.fuse(cq.Solid.makeCylinder(22.0, 10.0, cq.Vector(0, -22, 0), cq.Vector(0, 1, 0)))
p = p.fuse(cq.Solid.makeCone(60.0, 32.0, 6.16, cq.Vector(0, -2, 0), cq.Vector(0, 1, 0)))
p = p.cut(cq.Solid.makeCylinder(8.2, 30.0, cq.Vector(0, -23, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_SPRING = '''import cadquery as cq
p = None
for i in range(6):
    t = cq.Solid.makeTorus(10.5, 1.8, cq.Vector(0, 3.2 * i, 0), cq.Vector(0, 1, 0))
    p = t if p is None else p.fuse(t)
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_SRC["feder"] = _SPRING

BELTS = {}
for r1 in R1_STATES:
    r2 = solve_r2(r1)
    yc = yc_belt(r1)
    BELTS[f"riemen_r{int(round(r1))}"] = {"code": belt_code(r1, r2, yc), "r1": r1, "r2": r2, "yc": yc,
                                           "query": (Ty_m1(r1), Ty_m2(r2))}

_META = {
    "gehaeuse": ("Alu", "Gehäuse: Grundplatte 320×170×12, zwei Lagerwände 10 mm mit 4 Wellenbohrungen Ø16,4", "#7c8ba1"),
    "welle": ("Stahl", "Welle Ø16×156 mit 2 Anlaufscheiben Ø44×6 (Federwiderlager)", "#c0c4c8"),
    "teller": ("Alu", "Kegelscheibe Ø120, Kegel-Halbwinkel 12,4°, Nabe Ø44×10, Bohrung Ø16,4; gespiegelt eingebaut", "#9fb3c8"),
    "feder": ("Federstahl", "Schraubendruckfeder (vereinfacht: 6 Tori Ø21/3,6, Länge ~19,7 mm)", "#8d99ae"),
    "riemen_r32": ("Gummi", "Keilriemen 8×3 mm, L=623,894 mm, r1=32, r2 siehe Tabelle", "#3b3f44"),
    "riemen_r42": ("Gummi", "Keilriemen 8×3 mm, L=623,894 mm, r1=42, r2=42", "#3b3f44"),
    "riemen_r50": ("Gummi", "Keilriemen 8×3 mm, L=623,894 mm, r1=50, r2 siehe Tabelle", "#3b3f44"),
}
PARTS = {n: {"code": s, "material": _META[n][0], "desc": _META[n][1], "color": _META[n][2]} for n, s in _SRC.items()}
for nm in ("riemen_r32", "riemen_r42", "riemen_r50"):
    PARTS[nm] = {"code": BELTS[nm]["code"], "material": _META[nm][0], "desc": _META[nm][1], "color": _META[nm][2]}
for i in (1, 2):
    PARTS[f"welle_{i}"] = dict(PARTS["welle"])
for nm in ("scheibe_fest_ein", "scheibe_bew_ein", "scheibe_fest_aus", "scheibe_bew_aus"):
    PARTS[nm] = dict(PARTS["teller"])
for i in (1, 2):
    PARTS[f"feder_{i}"] = dict(PARTS["feder"])
PARTS.pop("welle"); PARTS.pop("teller"); PARTS.pop("feder")
PART_META = {k: (v["material"], v["desc"], v["color"]) for k, v in PARTS.items()}
ALLOW_CONTACT = []


def state_geometry(r1):
    r2 = solve_r2(r1)
    yc1, yc2 = yc_belt(r1), yc_belt_out(r2)
    yc = 0.5 * (yc1 + yc2)
    return {"r1": round(r1, 3), "r2": round(r2, 3), "ratio_speed": round(r1 / r2, 4),
            "ratio_driven_over_input": round(r2 / r1, 4),
            "T_mov_in": round(Ty_m1(r1), 3), "T_mov_out": round(Ty_m2(r2), 3),
            "shift_in_mm": round(Ty_m1(r1) - Ty_m1(R_NOM), 3),
            "shift_out_mm": round(Ty_m2(r2) - Ty_m2(R_NOM), 3),
            "y_belt_in": round(yc1, 3), "y_belt_out": round(yc2, 3), "y_belt_misalign_mm": round(abs(yc1 - yc2), 3),
            "belt_len": round(belt_len(r1, r2), 3), "L_nominal": round(L_NOM, 3),
            "wrap_small_pulley_deg": round(math.degrees(math.pi - 2 * math.asin(abs(r2 - r1) / A_CVT)), 1)}


def poses(r1):
    g = state_geometry(r1)
    belt = f"riemen_r{int(round(r1))}"
    Tmi, Tmo = Ty_m1(r1), Ty_m2(g["r2"])
    hub_end_in = Tmi + 22.0
    hub_end_out = Tmo - 22.0
    p = {
        "gehaeuse": {"T": [0, 0, 0]},
        "welle_1": {"T": [0, 0, ZAX]},
        "welle_2": {"T": [A_CVT, 0, ZAX]},
        "scheibe_fest_ein": {"T": [0, T_f1(), ZAX]},
        "scheibe_bew_ein": {"T": [0, Tmi, ZAX], "R": [180, 0, 0]},
        "scheibe_fest_aus": {"T": [A_CVT, T_f2(), ZAX], "R": [180, 0, 0]},
        "scheibe_bew_aus": {"T": [A_CVT, Tmo, ZAX]},
        "feder_1": {"T": [0, hub_end_in + 2.8, ZAX]},
        "feder_2": {"T": [A_CVT, hub_end_out - 1.0 - 17.8, ZAX]},
        belt: {"T": [0, 0, 0]},
    }
    return p, g


def make_states():
    st = {}
    for r1 in R1_STATES:
        p, g = poses(r1)
        key = f"r1_{int(round(r1))}"
        checks = {"belt_len_ok": abs(g["belt_len"] - L_NOM) < 0.01,
                  "misalign_lt_0.5mm": g["y_belt_misalign_mm"] < 0.5,
                  "wrap_ge_120deg": g["wrap_small_pulley_deg"] >= 120.0,
                  "r2_in_range_32_60": 32.0 <= g["r2"] <= 60.0}
        st[key] = {"poses": p, "vars": g, "checks": checks}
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
        val = ae.validate_states(MECH, PARTS, states)
        extra = {"states_geo": [state_geometry(r) for r in R1_STATES],
                 "parts_meta": {k: {"desc": PARTS[k]["desc"], "material": PARTS[k]["material"]} for k in PARTS}}
        ae.save_results(MECH, built, val, states, extra=extra)
        ok = val["pass"] and all(all(v["checks"].values()) for v in val["states"].values())
        print("VALIDATION", "PASS" if ok else "FAIL")
        for r in R1_STATES:
            print(json.dumps(state_geometry(r), ensure_ascii=False))
    if mode in ("export", "all"):
        ae.save_posed_stls(MECH, PARTS, states)


if __name__ == "__main__":
    main()
