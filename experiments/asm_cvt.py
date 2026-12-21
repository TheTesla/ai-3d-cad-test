"""E17-A5 (parametric): Baugruppe Keilriemen-CVT (2 Kegelscheibenpaare, variabler Übersetzungsbereich).

Zwei parallele Wellen im Abstand A=180 mm (Achshöhe z=ZAX): Eingangs-Wellenpaar mit fester
Scheibe links und verschiebbarer Scheibe rechts, Ausgangs-Wellenpaar gespiegelt (feste Scheibe
rechts, verschiebbare links), damit die Riemenebene beim Verstellen nahezu konstant bleibt.
Kegel-Halbwinkel aus TAN_A (12,4°), Scheiben-Ø120, Kegel von r=32…60, Riemenbreite 8 mm,
Riemendicke 3 mm, Spaltweite auf Teilkreis 12 mm. Riemenlänge L=2A+2π·R_NOM bleibt konstant;
zu jeder Eingangsradius r1 wird r2 aus der Riemenlängengleichung gelöst.
Alle Parameter in DEFAULTS/PARAMS; `ASM_CVT_PARAMS` (JSON) überschreibt sie,
`ASM_VARIANT_SUFFIX` trennt Varianten; constraints() prüft die Auslegung vor dem Build.
"""
from __future__ import annotations
import json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import assembly_engine as ae

DEFAULTS = dict(
    A=180.0, ZAX=74.0, TAN_A=0.22, W_GAP=12.0, BELT_W=8.0, BELT_T=3.0,
    R_NOM=42.0, R_DISK=60.0, R_MIN=32.0, R_MAX=60.0, PLATE_T=2.0,
    R1_STATES=(32.0, 42.0, 50.0),
    X0=-70.0, GW=320.0, GY_HALF=85.0, BASE_T=12.0, WALL_T=10.0, WALL_H=130.0,
    BEARING_R=8.2, BEARING_L=14.0, SHAFT_R=8.0, SHAFT_L=156.0,
    COLLAR_R=22.0, COLLAR_L=6.0, COLLAR_Y=(60.0, -66.0),
    DISK_T=10.0, HUB_R=22.0, HUB_T=10.0, CONE_R_IN=32.0, CONE_H=6.16, BORE_R=8.2, BORE_L=30.0,
    SPRING_TORUS_R=10.5, SPRING_TUBE=1.8, SPRING_N=6, SPRING_PITCH=3.2,
    SPRING_END_GAP=2.8, SPRING_OUT_GAP=1.0, SPRING_END_COMP=17.8,
)
PARAMS = dict(DEFAULTS)
if os.environ.get("ASM_CVT_PARAMS"):
    PARAMS.update(json.loads(os.environ["ASM_CVT_PARAMS"]))
MECH = "cvt" + os.environ.get("ASM_VARIANT_SUFFIX", "")

P = PARAMS
A_CVT = float(P["A"])
ZAX = float(P["ZAX"])
TAN_A = float(P["TAN_A"])
W_GAP = float(P["W_GAP"])
BELT_W = float(P["BELT_W"])
BELT_T = float(P["BELT_T"])
R_NOM = float(P["R_NOM"])
R_DISK = float(P["R_DISK"])
R1_STATES = [float(v) for v in P["R1_STATES"]]
L_NOM = 2 * A_CVT + math.pi * 2 * R_NOM


def belt_len(r1, r2):
    """Flat-belt length for two pulleys of radii r1, r2 at center distance A."""
    return (2 * math.sqrt(A_CVT ** 2 - (r2 - r1) ** 2) + math.pi * (r1 + r2)
            + 2 * (r2 - r1) * math.asin((r2 - r1) / A_CVT))


def solve_r2(r1, L=None):
    """Solve belt length equation for r2 at given r1 (bisection)."""
    L = L or L_NOM
    lo, hi = 20.0, 70.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if belt_len(r1, mid) < L:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def T_f1(p=P):
    """Axial (y) center of the fixed input sheave."""
    return -float(p["W_GAP"]) / 2 + float(p["PLATE_T"]) - (float(p["R_DISK"]) - float(p["R_NOM"])) * float(p["TAN_A"])


def T_f2(p=P):
    """Axial (y) center of the fixed output sheave (mirrored)."""
    return float(p["W_GAP"]) / 2 - float(p["PLATE_T"]) + (float(p["R_DISK"]) - float(p["R_NOM"])) * float(p["TAN_A"])


def Ty_m1(r1, p=P):
    """Axial center of the movable input sheave at running radius r1."""
    return T_f1(p) + float(p["W_GAP"]) + float(p["PLATE_T"]) + (float(p["R_DISK"]) - r1) * float(p["TAN_A"])


def Ty_m2(r2, p=P):
    """Axial center of the movable output sheave at running radius r2."""
    return T_f2(p) - float(p["W_GAP"]) - float(p["PLATE_T"]) - (float(p["R_DISK"]) - r2) * float(p["TAN_A"])


def yc_belt(r1, p=P):
    """Axial belt center at the input sheave pair."""
    return T_f1(p) - float(p["PLATE_T"]) + (float(p["R_DISK"]) - r1) * float(p["TAN_A"]) + float(p["W_GAP"]) / 2.0


def yc_belt_out(r2, p=P):
    """Axial belt center at the output sheave pair."""
    return T_f2(p) + float(p["PLATE_T"]) - (float(p["R_DISK"]) - r2) * float(p["TAN_A"]) - float(p["W_GAP"]) / 2.0


def _arc_pts(cx, cz, R, a0, a1, step_deg=4.0):
    n = max(2, int(abs(math.degrees(a1 - a0)) / step_deg) + 1)
    return [(cx + R * math.cos(a0 + (a1 - a0) * i / (n - 1)), cz + R * math.sin(a0 + (a1 - a0) * i / (n - 1))) for i in range(n)]


def belt_polys(r1, r2, t=None):
    """Outer and inner belt outlines (x,z) for radii r1, r2."""
    t = BELT_T / 2.0 if t is None else t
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
    """CadQuery source for a belt at running radii r1, r2 and axial offset yc."""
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


def _f(x):
    return repr(float(x))


def _src_gehaeuse(p=P):
    x0, w, yh = float(p["X0"]), float(p["GW"]), float(p["GY_HALF"])
    bt, wt, wh = float(p["BASE_T"]), float(p["WALL_T"]), float(p["WALL_H"])
    br, bl = float(p["BEARING_R"]), float(p["BEARING_L"])
    a, zax = float(p["A"]), float(p["ZAX"])
    return f'''import cadquery as cq
p = cq.Solid.makeBox({_f(w)}, {_f(2*yh)}, {_f(bt)}, cq.Vector({_f(x0)}, {_f(-yh)}, 0))
for y0 in ({_f(-yh)}, {_f(yh - wt)}):
    p = p.fuse(cq.Solid.makeBox({_f(w)}, {_f(wt)}, {_f(wh)}, cq.Vector({_f(x0)}, y0, {_f(bt)})))
for xs in (0.0, {_f(a)}):
    for ya in ({_f(-yh - 1.0)}, {_f(yh - wt - 1.0)}):
        p = p.cut(cq.Solid.makeCylinder({_f(br)}, {_f(bl)}, cq.Vector(xs, ya, {_f(zax)}), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''


def _src_welle(p=P):
    sr, sl = float(p["SHAFT_R"]), float(p["SHAFT_L"])
    cr, cl = float(p["COLLAR_R"]), float(p["COLLAR_L"])
    cy0, cy1 = float(p["COLLAR_Y"][0]), float(p["COLLAR_Y"][1])
    return f'''import cadquery as cq
p = cq.Solid.makeCylinder({_f(sr)}, {_f(sl)}, cq.Vector(0, {_f(-sl/2)}, 0), cq.Vector(0, 1, 0))
for y0 in ({_f(cy0)}, {_f(cy1)}):
    p = p.fuse(cq.Solid.makeCylinder({_f(cr)}, {_f(cl)}, cq.Vector(0, y0, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''


def _src_teller(p=P):
    dr, dt = float(p["R_DISK"]), float(p["DISK_T"])
    hr, ht = float(p["HUB_R"]), float(p["HUB_T"])
    cr, ch = float(p["CONE_R_IN"]), float(p["CONE_H"])
    br, bl = float(p["BORE_R"]), float(p["BORE_L"])
    y_disk = -float(p["PLATE_T"]) - dt
    y_hub = y_disk - ht
    return f'''import cadquery as cq
p = cq.Solid.makeCylinder({_f(dr)}, {_f(dt)}, cq.Vector(0, {_f(y_disk)}, 0), cq.Vector(0, 1, 0))
p = p.fuse(cq.Solid.makeCylinder({_f(hr)}, {_f(ht)}, cq.Vector(0, {_f(y_hub)}, 0), cq.Vector(0, 1, 0)))
p = p.fuse(cq.Solid.makeCone({_f(dr)}, {_f(cr)}, {_f(ch)}, cq.Vector(0, {_f(-float(p["PLATE_T"]))}, 0), cq.Vector(0, 1, 0)))
p = p.cut(cq.Solid.makeCylinder({_f(br)}, {_f(bl)}, cq.Vector(0, {_f(y_hub - 1.0)}, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''


def _src_feder(p=P):
    tr, tu = float(p["SPRING_TORUS_R"]), float(p["SPRING_TUBE"])
    n, sp = int(p["SPRING_N"]), float(p["SPRING_PITCH"])
    return f'''import cadquery as cq
p = None
for i in range({n}):
    t = cq.Solid.makeTorus({_f(tr)}, {_f(tu)}, cq.Vector(0, {_f(sp)} * i, 0), cq.Vector(0, 1, 0))
    p = t if p is None else p.fuse(t)
p = p.clean()
cq.exporters.export(p, "out.stl")
'''


BELTS = {}
for _r1 in R1_STATES:
    _r2 = solve_r2(_r1)
    _yc = yc_belt(_r1)
    BELTS[f"riemen_r{int(round(_r1))}"] = {"code": belt_code(_r1, _r2, _yc), "r1": _r1, "r2": _r2, "yc": _yc,
                                           "query": (Ty_m1(_r1), Ty_m2(_r2))}


def _de(v, nd=3):
    t = f"{float(v):.{nd}f}".rstrip("0").rstrip(".")
    return t.replace(".", ",")


def _meta(p=P):
    rn = float(p["R_NOM"])
    tan = float(p["TAN_A"])
    alpha = math.degrees(math.atan(tan))
    ln = 2 * float(p["A"]) + math.pi * 2 * rn
    names = ", ".join(f"r{i+1}={round(v):d}" for i, v in enumerate(p["R1_STATES"]))
    del names
    meta = {
        "gehaeuse": ("Alu", "Gehäuse: Grundplatte 320×170×12, zwei Lagerwände 10 mm mit 4 Wellenbohrungen Ø16,4", "#7c8ba1"),
        "welle": ("Stahl", "Welle Ø16×156 mit 2 Anlaufscheiben Ø44×6 (Federwiderlager)", "#c0c4c8"),
        "teller": ("Alu", f"Kegelscheibe Ø{2*float(p['R_DISK']):g}, Kegel-Halbwinkel {_de(alpha, 1)}°, Nabe Ø{2*float(p['HUB_R']):g}×{float(p['HUB_T']):g}, Bohrung Ø{_de(2*float(p['BORE_R']), 1)}; gespiegelt eingebaut", "#9fb3c8"),
        "feder": ("Federstahl", "Schraubendruckfeder (vereinfacht: 6 Tori Ø21/3,6, Länge ~19,7 mm)", "#8d99ae"),
    }
    for r1 in p["R1_STATES"]:
        r2 = solve_r2(float(r1))
        nm = f"riemen_r{int(round(float(r1)))}"
        meta[nm] = ("Gummi", f"Keilriemen {float(p['BELT_W']):g}×{float(p['BELT_T']):g} mm, L={_de(ln)} mm, r1={float(r1):g}, r2={_de(r2)}", "#3b3f44")
    return meta


_SRC = {
    "gehaeuse": _src_gehaeuse(),
    "welle": _src_welle(),
    "teller": _src_teller(),
    "feder": _src_feder(),
}
PART_META = _meta()
PARTS = {n: {"code": s, "material": PART_META[n][0], "desc": PART_META[n][1], "color": PART_META[n][2]}
         for n, s in _SRC.items()}
for nm, rec in BELTS.items():
    PARTS[nm] = {"code": rec["code"], "material": PART_META[nm][0], "desc": PART_META[nm][1], "color": PART_META[nm][2]}
for i in (1, 2):
    PARTS[f"welle_{i}"] = dict(PARTS["welle"])
for nm in ("scheibe_fest_ein", "scheibe_bew_ein", "scheibe_fest_aus", "scheibe_bew_aus"):
    PARTS[nm] = dict(PARTS["teller"])
for i in (1, 2):
    PARTS[f"feder_{i}"] = dict(PARTS["feder"])
PARTS.pop("welle"); PARTS.pop("teller"); PARTS.pop("feder")
PART_META = {k: (v["material"], v["desc"], v["color"]) for k, v in PARTS.items()}
ALLOW_CONTACT = []


def constraints(P_=None):
    """Pre-build parameter validation; returns a list of error strings (empty = OK)."""
    p = dict(PARAMS if P_ is None else P_)
    errs = []
    for k in ("A", "ZAX", "TAN_A", "W_GAP", "BELT_W", "BELT_T", "R_NOM", "R_DISK", "R_MIN", "R_MAX"):
        if float(p[k]) <= 0:
            errs.append(f"{k} muss positiv sein")
    if errs:
        return errs
    if not (float(p["R_MIN"]) < float(p["R_NOM"]) < float(p["R_MAX"])):
        errs.append("R_NOM muss zwischen R_MIN und R_MAX liegen")
    if float(p["R_MAX"]) > float(p["R_DISK"]):
        errs.append("R_MAX > Scheibenradius")
    if float(p["R_MIN"]) < float(p["CONE_R_IN"]):
        errs.append("R_MIN < Kegel-Kleinradius")
    for r1 in p["R1_STATES"]:
        r1 = float(r1)
        if not (float(p["R_MIN"]) <= r1 <= float(p["R_MAX"])):
            errs.append(f"r1={r1} außerhalb R_MIN…R_MAX")
            continue
        r2 = solve_r2(r1, L=2 * float(p["A"]) + math.pi * 2 * float(p["R_NOM"]))
        if not (float(p["R_MIN"]) <= r2 <= float(p["R_MAX"])):
            errs.append(f"r2={r2:.2f} außerhalb R_MIN…R_MAX bei r1={r1}")
    if float(p["BELT_T"]) >= float(p["W_GAP"]):
        errs.append("Riemendicke >= Spaltweite")
    return errs


def state_geometry(r1):
    """Kinematic/numeric state description at input radius r1."""
    r2 = solve_r2(r1)
    yc1, yc2 = yc_belt(r1), yc_belt_out(r2)
    return {"r1": round(r1, 3), "r2": round(r2, 3), "ratio_speed": round(r1 / r2, 4),
            "ratio_driven_over_input": round(r2 / r1, 4),
            "T_mov_in": round(Ty_m1(r1), 3), "T_mov_out": round(Ty_m2(r2), 3),
            "shift_in_mm": round(Ty_m1(r1) - Ty_m1(R_NOM), 3),
            "shift_out_mm": round(Ty_m2(r2) - Ty_m2(R_NOM), 3),
            "y_belt_in": round(yc1, 3), "y_belt_out": round(yc2, 3), "y_belt_misalign_mm": round(abs(yc1 - yc2), 3),
            "belt_len": round(belt_len(r1, r2), 3), "L_nominal": round(L_NOM, 3),
            "wrap_small_pulley_deg": round(math.degrees(math.pi - 2 * math.asin(abs(r2 - r1) / A_CVT)), 1)}


def poses(r1):
    """Rigid placements of all parts for input radius r1 and its derived geometry."""
    g = state_geometry(r1)
    belt = f"riemen_r{int(round(r1))}"
    Tmi, Tmo = Ty_m1(r1), Ty_m2(g["r2"])
    hub_end_in = Tmi + float(P["HUB_R"])
    hub_end_out = Tmo - float(P["HUB_R"])
    pos = {
        "gehaeuse": {"T": [0, 0, 0]},
        "welle_1": {"T": [0, 0, ZAX]},
        "welle_2": {"T": [A_CVT, 0, ZAX]},
        "scheibe_fest_ein": {"T": [0, T_f1(), ZAX]},
        "scheibe_bew_ein": {"T": [0, Tmi, ZAX], "R": [180, 0, 0]},
        "scheibe_fest_aus": {"T": [A_CVT, T_f2(), ZAX], "R": [180, 0, 0]},
        "scheibe_bew_aus": {"T": [A_CVT, Tmo, ZAX]},
        "feder_1": {"T": [0, hub_end_in + float(P["SPRING_END_GAP"]), ZAX]},
        "feder_2": {"T": [A_CVT, hub_end_out - float(P["SPRING_OUT_GAP"]) - float(P["SPRING_END_COMP"]), ZAX]},
        belt: {"T": [0, 0, 0]},
    }
    return pos, g


def make_states(p=P):
    """States for every input radius in R1_STATES with poses, geometry vars and checks."""
    st = {}
    for r1 in p["R1_STATES"]:
        r1 = float(r1)
        pos, g = poses(r1)
        key = f"r1_{int(round(r1))}"
        checks = {"belt_len_ok": abs(g["belt_len"] - L_NOM) < 0.01,
                  "misalign_lt_0.5mm": g["y_belt_misalign_mm"] < 0.5,
                  "wrap_ge_120deg": g["wrap_small_pulley_deg"] >= 120.0,
                  "r2_in_range": float(p["R_MIN"]) <= g["r2"] <= float(p["R_MAX"])}
        st[key] = {"poses": pos, "vars": g, "checks": checks}
    return st


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    errs = constraints()
    if errs:
        print("CONSTRAINTS FAIL:", "; ".join(errs))
        sys.exit(2)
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
                 "params": PARAMS,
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
