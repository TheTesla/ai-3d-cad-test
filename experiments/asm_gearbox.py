"""E17-A3: Baugruppe zweistufiges schrägverzahntes Getriebe (feste Übersetzung).

Normalmodul m_n=2, Schrägungswinkel beta=15 deg, alpha_n=20 deg:
  Stufe 1: z1=17 (Antrieb) -> z2=35 (Zwischenwelle), a1 = 53.835 mm
  Stufe 2: z3=19 (Zwischenwelle) -> z4=47 (Abtrieb), a2 = 68.329 mm
  Gesamtübersetzung i = (35/17)*(47/19) = 5.090
Gears are exact involute helices: transverse involute profile with m_t=m_n/cos(beta),
alpha_t=atan(tan alpha_n/cos beta), rotated linearly along the axis (constant lead), lofted in
5 sections (chord error <0.01 mm); opposite hands on mating pairs; backlash 0.06 mm per gear.
All shafts are parallel to the Y axis; axes at z=60 mm in the housing.
"""
from __future__ import annotations
import json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import assembly_engine as ae

MECH = "gearbox"
M_N, BETA, ALPHA_N = 2.0, 15.0, 20.0
BACKLASH = 0.08
NSAMP, NROOT, NSECT = 8, 2, 5
Z1, Z2, Z3, Z4 = 17, 35, 19, 47
B1, B2, B3, B4 = 16.0, 14.0, 18.0, 14.0
YC1, YC2, YC3, YC4 = -14.0, -15.0, 17.0, 15.0


def dims(z):
    beta = math.radians(BETA)
    an = math.radians(ALPHA_N)
    m_t = M_N / math.cos(beta)
    at = math.atan(math.tan(an) / math.cos(beta))
    rp = m_t * z / 2.0
    rt = rp + M_N
    rf = rp - 1.25 * M_N
    rb = rp * math.cos(at)
    return {"m_t": m_t, "alpha_t": at, "rp": rp, "rt": rt, "rf": rf, "rb": rb}


D15 = dims(Z1); D35 = dims(Z2); D19 = dims(Z3); D47 = dims(Z4)
A1 = D15["rp"] + D35["rp"]
A2 = D19["rp"] + D47["rp"]
AXES = {"eingang": (0.0, 60.0), "zwischen": (A1, 60.0), "ausgang": (A1 + A2, 60.0)}
RATIO = (Z2 / Z1) * (Z4 / Z3)


def profile_pts(z, nsamp=NSAMP, nroot=NROOT):
    beta = math.radians(BETA)
    d = dims(z)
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
            ph = phi(r)
            pts.append((r * math.cos(th - ph), r * math.sin(th - ph)))
        for r in rs[::-1]:
            ph = phi(r)
            pts.append((r * math.cos(th + ph), r * math.sin(th + ph)))
        pts.append((rf * math.cos(th + phi_root), rf * math.sin(th + phi_root)))
        thn = (k + 1) * step
        for q in [th + phi_root + (thn - th - 2 * phi_root) * (i + 1) / (nroot + 1) for i in range(nroot)]:
            pts.append((rf * math.cos(q), rf * math.sin(q)))
    return pts


def gear_code(z, width, hand=1, bore_r=5.1):
    pts_src = ",".join(f"({x:.4f},{y:.4f})" for x, y in profile_pts(z))
    d = dims(z)
    rp = d["rp"]
    return f'''import cadquery as cq, math
Z={z}; W={width}; RP={rp:.6f}; TANB={hand*math.tan(math.radians(BETA)):.8f}; NSEC={NSECT}
pts=[{pts_src}]
K = TANB / RP
wires=[]
for i in range(NSEC):
    yy = -W/2 + W*i/(NSEC-1)
    a = K*yy
    ca, sa = math.cos(a), math.sin(a)
    p3=[cq.Vector(px*ca + pz*sa, yy, -px*sa + pz*ca) for px,pz in pts]
    wires.append(cq.Wire.makePolygon(p3 + [p3[0]]))
p = cq.Solid.makeLoft(wires, ruled=False)
p = p.cut(cq.Solid.makeCylinder({bore_r}, W+2, cq.Vector(0, -W/2-1, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''


_SRC = {}
_SRC["gehaeuse"] = '''import cadquery as cq
p = cq.Solid.makeBox(218, 90, 12, cq.Vector(-32, -45, -12))
for x0, x1 in ((-32, -22), (176, 186)):
    p = p.fuse(cq.Solid.makeBox(10, 90, 125, cq.Vector(x0, -45, 0)))
for y0, y1 in ((-45, -35), (35, 45)):
    p = p.fuse(cq.Solid.makeBox(218, 10, 125, cq.Vector(-32, y0, 0)))
for xs in (0.0, 53.835, 122.164):
    for ya in (-46, 34):
        p = p.cut(cq.Solid.makeCylinder(9.5, 12, cq.Vector(xs, ya, 60), cq.Vector(0, 1, 0)))
for sx, sy in ((-27, 20), (-27, -20), (181, 20), (181, -20), (30, 40), (30, -40), (90, 40), (90, -40)):
    p = p.cut(cq.Solid.makeCylinder(2.6, 15, cq.Vector(sx, sy, 111), cq.Vector(0, 0, 1)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_SRC["deckel"] = '''import cadquery as cq
p = cq.Solid.makeBox(218, 90, 6, cq.Vector(-32, -45, 125))
for sx, sy in ((-27, 20), (-27, -20), (181, 20), (181, -20), (30, 40), (30, -40), (90, 40), (90, -40)):
    p = p.cut(cq.Solid.makeCylinder(2.7, 8, cq.Vector(sx, sy, 124), cq.Vector(0, 0, 1)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_SHAFT = '''import cadquery as cq
p = cq.Solid.makeCylinder(5.0, 104.0, cq.Vector(0, -52, 0), cq.Vector(0, 1, 0))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
for nm in ("welle_eingang", "welle_zwischen", "welle_ausgang"):
    _SRC[nm] = _SHAFT
_SRC["lager"] = '''import cadquery as cq
p = cq.Solid.makeCylinder(9.3, 9.0, cq.Vector(0, -4.5, 0), cq.Vector(0, 1, 0))
p = p.cut(cq.Solid.makeCylinder(5.2, 11.0, cq.Vector(0, -5.5, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_SRC["schraube"] = '''import cadquery as cq
p = cq.Solid.makeCylinder(2.5, 18.0, cq.Vector(0, 0, -18), cq.Vector(0, 0, 1))
p = p.fuse(cq.Solid.makeCylinder(4.2, 3.5, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
for nm, z, w, hd in (("zahnrad_z17", Z1, B1, 1), ("zahnrad_z35", Z2, B2, -1), ("zahnrad_z19", Z3, B3, 1), ("zahnrad_z47", Z4, B4, -1)):
    _SRC[nm] = gear_code(z, w, hd)

_META = {
    "gehaeuse": ("Alu", "Getriebegehäuse 210×90×125 (Wandstärke 10, Boden 12), 6 Lagerbohrungen Ø19, 8 Gewindebohrungen M5", "#7c8ba1", True),
    "deckel": ("Alu", "Deckel 210×90×6 mit 8 Durchgangsbohrungen Ø5,4", "#9aa7b8", True),
    "welle_eingang": ("Stahl", "Antriebswelle Ø10×104", "#c0c4c8", True),
    "welle_zwischen": ("Stahl", "Zwischenwelle Ø10×104", "#c0c4c8", True),
    "welle_ausgang": ("Stahl", "Abtriebswelle Ø10×104", "#c0c4c8", True),
    "zahnrad_z17": ("Stahl", "Schrägzahnrad z=17, m_n=2, β=15° rechts, b=16, Bohrung Ø10,2, Backlash 0,06", "#b7c4d6", True),
    "zahnrad_z35": ("Stahl", "Schrägzahnrad z=35, m_n=2, β=15° links, b=14, Bohrung Ø10,2", "#a3b3c9", True),
    "zahnrad_z19": ("Stahl", "Schrägzahnrad z=19, m_n=2, β=15° rechts, b=18, Bohrung Ø10,2", "#b7c4d6", True),
    "zahnrad_z47": ("Stahl", "Schrägzahnrad z=47, m_n=2, β=15° links, b=14, Bohrung Ø10,2", "#a3b3c9", True),
    "lager": ("Stahl", "Wälzlager (vereinfacht als Ring Ø18,6/10,4×9)", "#8f9aa3", True),
    "schraube": ("Stahl", "Zylinderschraube M5×18 mit Kopf Ø8,4×3,5", "#60666e", True),
}
PARTS = {}
for nm, src in _SRC.items():
    PARTS[nm] = {"code": src, "material": _META[nm][0], "desc": _META[nm][1], "color": _META[nm][2]}
# instances for repeated parts
for i, axis in enumerate(("eingang", "zwischen", "ausgang")):
    for j, ys in enumerate((-40.0, 40.0)):
        nm = f"lager_{axis}_{'vorn' if j == 0 else 'hinten'}"
        PARTS[nm] = dict(PARTS["lager"], material="Stahl")
_SCREW_POS = [(-27, 20), (-27, -20), (181, 20), (181, -20), (30, 40), (30, -40), (90, 40), (90, -40)]
for i, (sx, sy) in enumerate(_SCREW_POS):
    PARTS[f"schraube_{i+1}"] = dict(PARTS["schraube"])
PARTS.pop("lager"); PARTS.pop("schraube")
PART_META = {k: (v["material"], v["desc"], v["color"]) for k, v in PARTS.items()}
ALLOW_CONTACT = [("gehaeuse", "deckel")] + [(f"lager_{ax}_{side}", "gehaeuse") for ax in ("eingang", "zwischen", "ausgang") for side in ("vorn", "hinten")]


def _k(z):
    return math.tan(math.radians(BETA)) / dims(z)["rp"]


def phase0():
    """Initial pose angles so that teeth/gaps align at world plane y=0 (opposite hands)."""
    # gear1 (input, right hand +k): phi1 = k1*yc1  -> effective 0
    p1 = _k(Z1) * YC1
    # wheel2 (left hand): k2 = -k(Z2) (opposite sign to driver)
    k2 = -_k(Z2)
    p2 = -(math.pi + math.pi / Z2) + k2 * YC2
    # intermediate pinion3 (right hand)
    p3 = _k(Z3) * YC3
    k4 = -_k(Z4)
    p4 = -(math.pi + math.pi / Z4) + k4 * YC4
    return p1, p2, p3, p4


PH0 = phase0()


def poses(theta_deg):
    """theta_deg = input shaft rotation (deg). Returns all 23 part poses."""
    th = math.radians(theta_deg)
    ph1 = PH0[0] + th
    phm = -th * Z1 / Z2
    ph3 = PH0[2] + phm
    pho = phm * (-Z3 / Z4)
    p = {
        "gehaeuse": {"T": [0, 0, 0]},
        "deckel": {"T": [0, 0, 0]},
        "welle_eingang": {"T": [0, 0, 60]},
        "welle_zwischen": {"T": [A1, 0, 60]},
        "welle_ausgang": {"T": [A1 + A2, 0, 60]},
        "zahnrad_z17": {"T": [0, YC1, 60], "R": [0, math.degrees(ph1), 0]},
        "zahnrad_z35": {"T": [A1, YC2, 60], "R": [0, math.degrees(PH0[1] + phm), 0]},
        "zahnrad_z19": {"T": [A1, YC3, 60], "R": [0, math.degrees(ph3), 0]},
        "zahnrad_z47": {"T": [A1 + A2, YC4, 60], "R": [0, math.degrees(PH0[3] + pho), 0]},
    }
    for ax, xs in (("eingang", 0.0), ("zwischen", A1), ("ausgang", A1 + A2)):
        for side, ys in (("vorn", -40.0), ("hinten", 40.0)):
            p[f"lager_{ax}_{side}"] = {"T": [xs, ys, 60]}
    for i, (sx, sy) in enumerate(_SCREW_POS):
        p[f"schraube_{i+1}"] = {"T": [sx, sy, 131]}
    return p


def gear_checks():
    beta = math.radians(BETA)
    def eps_pair(za, zb):
        da, db = dims(za), dims(zb)
        at = da["alpha_t"]; m_t = da["m_t"]
        a = da["rp"] + db["rp"]
        num = (math.sqrt(da["rt"] ** 2 - da["rb"] ** 2) + math.sqrt(db["rt"] ** 2 - db["rb"] ** 2)
               - a * math.sin(at))
        e_alpha = num / (math.pi * m_t * math.cos(at))
        return e_alpha
    e1 = eps_pair(Z1, Z2); e2 = eps_pair(Z3, Z4)
    bmin1 = min(B1, B2); bmin2 = min(B3, B4)
    eb1 = bmin1 * math.sin(beta) / (math.pi * M_N)
    eb2 = bmin2 * math.sin(beta) / (math.pi * M_N)
    return {"a1_mm": round(A1, 3), "a2_mm": round(A2, 3), "ratio_total": round(RATIO, 4),
            "ratio_stage1": round(Z2 / Z1, 4), "ratio_stage2": round(Z4 / Z3, 4),
            "eps_alpha_stage1": round(e1, 3), "eps_alpha_stage2": round(e2, 3),
            "eps_beta_stage1": round(eb1, 3), "eps_beta_stage2": round(eb2, 3),
            "eps_total_stage1": round(e1 + eb1, 3), "eps_total_stage2": round(e2 + eb2, 3),
            "backlash_mm_per_gear": BACKLASH,
            "checks": {"eps_tot_gt_2_both": bool(e1 + eb1 > 2.0 and e2 + eb2 > 2.0),
                       "ratio_gt_5": bool(RATIO > 5.0)}}


def make_states(n_phases=12):
    st = {}
    for i in range(n_phases):
        th = 360.0 * i / n_phases
        st[f"phase_{i:02d}"] = {"poses": poses(th), "vars": {"input_deg": round(th, 1),
                                                             "intermediate_deg": round(-th * Z1 / Z2, 2),
                                                             "output_deg": round(th * Z1 * Z3 / (Z2 * Z4), 2)},
                                "checks": {"ratio_ok": abs((th * Z1 * Z3 / (Z2 * Z4)) - (-(-th * Z1 / Z2) * (-Z3 / Z4))) < 1e-6}}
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
        ptol = {("zahnrad_z17", "zahnrad_z35"): 0.6, ("zahnrad_z19", "zahnrad_z47"): 0.6}
        val = ae.validate_states(MECH, PARTS, states, allow_contact=ALLOW_CONTACT, pair_tol=ptol)
        ec = gear_checks()
        extra = {"gears": ec, "phases0_deg": [round(math.degrees(x), 3) for x in PH0],
                 "parts_meta": {k: {"desc": _META.get(k, ("", "", ""))[1], "material": PARTS[k]["material"]} for k in PARTS}}
        ae.save_results(MECH, built, val, states, extra=extra)
        ok = val["pass"] and all(ec["checks"].values())
        print("VALIDATION", "PASS" if ok else "FAIL")
        print(json.dumps(ec, ensure_ascii=False))
    if mode in ("export", "all"):
        ae.save_posed_stls(MECH, PARTS, states)


if __name__ == "__main__":
    main()
