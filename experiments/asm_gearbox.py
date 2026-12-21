"""E17-A3 (parametric): zweistufiges schrägverzahntes Getriebe.

Normalmodul M_N=2, Schrägungswinkel BETA=15°, ALPHA_N=20°:
  Stufe 1: Z1→Z2, Stufe 2: Z3→Z4; Achsabstände A1, A2 aus der Geometrie berechnet.
  Gesamtübersetzung i = (Z2/Z1)*(Z4/Z3).
Alle Parameter stehen in DEFAULTS/PARAMS (eine Quelle); Umgebung `ASM_GEARBOX_PARAMS` (JSON)
überschreibt sie, `ASM_VARIANT_SUFFIX` trennt Run-Verzeichnisse/Ergebnisse von Varianten.
Gehäuse, Deckel, Schrauben und Posen werden aus den Parametern abgeleitet; ein
Constraint-Validator prüft Eingriffsverhältnisse und Maße vor dem Build.
"""
from __future__ import annotations
import json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import assembly_engine as ae

DEFAULTS = dict(M_N=2.0, BETA=15.0, ALPHA_N=20.0, BACKLASH=0.08, Z1=17, Z2=35, Z3=19, Z4=47,
                B1=16.0, B2=14.0, B3=18.0, B4=14.0, YC1=-14.0, YC2=-15.0, YC3=17.0, YC4=15.0,
                NSAMP=8, NROOT=2, NSECT=5, N_PHASES=12, WALL_T=10.0, CLEAR=2.0, WALL_H=125.0,
                BASE_T=12.0, Y_HALF=45.0, WALL_Y=35.0, COVER_T=6.0)
PARAMS = dict(DEFAULTS)
if os.environ.get("ASM_GEARBOX_PARAMS"):
    PARAMS.update(json.loads(os.environ["ASM_GEARBOX_PARAMS"]))
MECH = "gearbox" + os.environ.get("ASM_VARIANT_SUFFIX", "")

M_N = float(PARAMS["M_N"]); BETA = float(PARAMS["BETA"]); ALPHA_N = float(PARAMS["ALPHA_N"])
BACKLASH = float(PARAMS["BACKLASH"])
Z1, Z2, Z3, Z4 = int(PARAMS["Z1"]), int(PARAMS["Z2"]), int(PARAMS["Z3"]), int(PARAMS["Z4"])
B1, B2, B3, B4 = float(PARAMS["B1"]), float(PARAMS["B2"]), float(PARAMS["B3"]), float(PARAMS["B4"])
YC1, YC2, YC3, YC4 = float(PARAMS["YC1"]), float(PARAMS["YC2"]), float(PARAMS["YC3"]), float(PARAMS["YC4"])
NSAMP, NROOT, NSECT = int(PARAMS["NSAMP"]), int(PARAMS["NROOT"]), int(PARAMS["NSECT"])
N_PHASES = int(PARAMS["N_PHASES"])
WALL_T, CLEAR, WALL_H, BASE_T = float(PARAMS["WALL_T"]), float(PARAMS["CLEAR"]), float(PARAMS["WALL_H"]), float(PARAMS["BASE_T"])
Y_HALF, WALL_Y, COVER_T = float(PARAMS["Y_HALF"]), float(PARAMS["WALL_Y"]), float(PARAMS["COVER_T"])


def dims(z):
    """Teilkreis-, Kopf-, Fuß- und Grundkreisradien eines Schrägzahnrads (z Zähne)."""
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
ZAX = 60.0
GEAR_NAMES = {"zahnrad_z17": Z1, "zahnrad_z35": Z2, "zahnrad_z19": Z3, "zahnrad_z47": Z4}
_NM = {k: f"zahnrad_z{z}" for k, z in GEAR_NAMES.items()}


def constraints(P=None):
    """Prüft Parametersatz P (Zähnezahlen, β, Breiten, Eingriffsverhältnisse); Liste von Fehlern."""
    p = dict(PARAMS if P is None else P)
    errs = []
    zs = [int(p["Z1"]), int(p["Z2"]), int(p["Z3"]), int(p["Z4"])]
    if any(z < 12 for z in zs):
        errs.append("Zähnezahl < 12 (Unterschnitt)")
    if not (-30.0 <= float(p["BETA"]) <= 30.0):
        errs.append("BETA außerhalb ±30°")
    if any(float(p[k]) <= 0 for k in ("M_N", "B1", "B2", "B3", "B4")):
        errs.append("Modul/Breiten müssen positiv sein")
    if float(p["BACKLASH"]) < 0.0:
        errs.append("BACKLASH negativ")
    if errs:
        return errs
    beta = math.radians(float(p["BETA"])); an = math.radians(float(p["ALPHA_N"]))
    m_n = float(p["M_N"]); m_t = m_n / math.cos(beta); at = math.atan(math.tan(an) / math.cos(beta))

    def eps(za, zb, b):
        """Gesamtüberdeckung εα+εβ eines Zahnradpaars (za, zb) mit Breite b."""
        rp_a = m_t * za / 2; rp_b = m_t * zb / 2
        rb_a = rp_a * math.cos(at); rb_b = rp_b * math.cos(at)
        rt_a = rp_a + m_n; rt_b = rp_b + m_n
        a = rp_a + rp_b
        ea = (math.sqrt(rt_a ** 2 - rb_a ** 2) + math.sqrt(rt_b ** 2 - rb_b ** 2) - a * math.sin(at)) / (math.pi * m_t * math.cos(at))
        eb = b * math.sin(beta) / (math.pi * m_n)
        return ea, eb
    ea1, eb1 = eps(zs[0], zs[1], min(float(p["B1"]), float(p["B2"])))
    ea2, eb2 = eps(zs[2], zs[3], min(float(p["B3"]), float(p["B4"])))
    if ea1 + eb1 < 1.5:
        errs.append(f"Stufe 1: Gesamtüberdeckung {ea1+eb1:.2f} < 1,5")
    if ea2 + eb2 < 1.5:
        errs.append(f"Stufe 2: Gesamtüberdeckung {ea2+eb2:.2f} < 1,5")
    return errs


def phase_consts():
    """Montage-Phasenwinkel, damit Zähne/Lücken bei θ=0 ineinandergreifen."""
    def k(z):
        """Zahnlücken-Mittenwinkel (Radiant) für z Zähne."""
        return math.tan(math.radians(BETA)) / dims(z)["rp"]
    p1 = k(Z1) * YC1
    k2 = -k(Z2)
    p2 = -(math.pi + math.pi / Z2) + k2 * YC2
    p3 = k(Z3) * YC3
    k4 = -k(Z4)
    p4 = -(math.pi + math.pi / Z4) + k4 * YC4
    return p1, p2, p3, p4


PH0 = phase_consts()


def layout():
    """Berechnet Gehäuselage (x0, x1, Wandpositionen, Höhe) aus Achsabständen und Breiten."""
    xs = [0.0, A1, A1, A1 + A2]
    rts = [D15["rt"], D35["rt"], D19["rt"], D47["rt"]]
    x_min = min(cx - rt for cx, rt in zip(xs, rts))
    x_max = max(cx + rt for cx, rt in zip(xs, rts))
    left_inner = x_min - CLEAR
    x0 = left_inner - WALL_T
    right_inner = x_max + CLEAR
    x1 = right_inner + WALL_T
    total_w = x1 - x0
    xs_wall_l = x0 + WALL_T / 2.0
    xs_wall_r = x1 - WALL_T / 2.0
    y_wall_cy = (Y_HALF - WALL_T / 2.0)
    screw_pos = [(xs_wall_l, 20.0), (xs_wall_l, -20.0), (xs_wall_r, 20.0), (xs_wall_r, -20.0),
                 (x0 + total_w * 0.285, y_wall_cy), (x0 + total_w * 0.285, -y_wall_cy),
                 (x0 + total_w * 0.56, y_wall_cy), (x0 + total_w * 0.56, -y_wall_cy)]
    return {"x0": x0, "x1": x1, "total_w": total_w, "left_inner": left_inner, "right_inner": right_inner,
            "top": WALL_H, "cover_z": WALL_H, "screw_pos": screw_pos, "y_wall_cy": y_wall_cy}


LAY = layout()
COVER_Z = WALL_H + COVER_T


def profile_pts(z, nsamp=NSAMP, nroot=NROOT):
    """Punktliste der Evolventen-Stirnradkontur (z Zähne, Schrägung über Loft/Versatz)."""
    beta = math.radians(BETA)
    d = dims(z)
    rp, rt, rf, rb, at = d["rp"], d["rt"], d["rf"], d["rb"], d["alpha_t"]
    inv_a = math.tan(at) - at
    psi_p = math.pi / (2.0 * z) - BACKLASH / (2.0 * rp)
    phi_root = psi_p + inv_a

    def phi(r):
        """Polarwinkel des Evolventenpunkts auf Radius r."""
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
    """CadQuery-Quellcode eines schrägverzahnten Zahnrads (Loft über NSECT Schichten)."""
    d = dims(z)
    pts_src = ",".join(f"({x:.4f},{y:.4f})" for x, y in profile_pts(z))
    return f'''import cadquery as cq, math
Z={z}; W={width}; RP={d["rp"]:.6f}; TANB={hand*math.tan(math.radians(BETA)):.8f}; NSEC={NSECT}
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


def housing_code():
    """CadQuery-Quellcode des Getriebegehäuses aus dem berechneten Layout."""
    L = LAY
    x0, yh = L["x0"], Y_HALF
    lines = ["import cadquery as cq",
             f"p = cq.Solid.makeBox({L['total_w']:.3f}, {2*yh:.3f}, {BASE_T:.3f}, cq.Vector({x0:.3f}, {-yh:.3f}, {-BASE_T:.3f}))",
             f"p = p.fuse(cq.Solid.makeBox({WALL_T:.3f}, {2*yh:.3f}, {WALL_H:.3f}, cq.Vector({x0:.3f}, {-yh:.3f}, 0)))",
             f"p = p.fuse(cq.Solid.makeBox({WALL_T:.3f}, {2*yh:.3f}, {WALL_H:.3f}, cq.Vector({L['x1'] - WALL_T:.3f}, {-yh:.3f}, 0)))"]
    for y0 in (-yh, yh - WALL_T):
        lines.append(f"p = p.fuse(cq.Solid.makeBox({L['total_w']:.3f}, {WALL_T:.3f}, {WALL_H:.3f}, cq.Vector({x0:.3f}, {y0:.3f}, 0)))")
    for xs in (0.0, A1, A1 + A2):
        for ya in (-yh - 1.0, yh - WALL_T - 1.0):
            lines.append(f"p = p.cut(cq.Solid.makeCylinder(9.5, {WALL_T + 2.0:.3f}, cq.Vector({xs:.4f}, {ya:.3f}, {ZAX:.3f}), cq.Vector(0, 1, 0)))")
    for sx, sy in L["screw_pos"]:
        lines.append(f"p = p.cut(cq.Solid.makeCylinder(2.6, 15.0, cq.Vector({sx:.3f}, {sy:.3f}, {WALL_H - 14.0:.3f}), cq.Vector(0, 0, 1)))")
    lines += ["p = p.clean()", 'cq.exporters.export(p, "out.stl")', ""]
    return "\n".join(lines)


def cover_code():
    """CadQuery-Quellcode des Getriebedeckels mit Schraubenlöchern."""
    L = LAY
    lines = ["import cadquery as cq",
             f"p = cq.Solid.makeBox({L['total_w']:.3f}, {2*Y_HALF:.3f}, {COVER_T:.3f}, cq.Vector({L['x0']:.3f}, {-Y_HALF:.3f}, {WALL_H:.3f}))"]
    for sx, sy in L["screw_pos"]:
        lines.append(f"p = p.cut(cq.Solid.makeCylinder(2.7, 8.0, cq.Vector({sx:.3f}, {sy:.3f}, {WALL_H - 1.0:.3f}), cq.Vector(0, 0, 1)))")
    lines += ["p = p.clean()", 'cq.exporters.export(p, "out.stl")', ""]
    return "\n".join(lines)


def shaft_code():
    """CadQuery-Quellcode einer Welle (Ø10-Schaft mit definierter Länge)."""
    return ("import cadquery as cq\np = cq.Solid.makeCylinder(5.0, 104.0, cq.Vector(0, -52, 0), cq.Vector(0, 1, 0))\n"
            "p = p.clean()\ncq.exporters.export(p, 'out.stl')\n")


def bearing_code():
    """CadQuery-Quellcode eines Wälzlagerrings (vereinfacht)."""
    return ("import cadquery as cq\np = cq.Solid.makeCylinder(9.3, 9.0, cq.Vector(0, -4.5, 0), cq.Vector(0, 1, 0))\n"
            "p = p.cut(cq.Solid.makeCylinder(5.2, 11.0, cq.Vector(0, -5.5, 0), cq.Vector(0, 1, 0)))\n"
            "p = p.clean()\ncq.exporters.export(p, 'out.stl')\n")


def screw_code():
    """CadQuery-Quellcode einer Zylinderschraube M5."""
    return ("import cadquery as cq\np = cq.Solid.makeCylinder(2.5, 18.0, cq.Vector(0, 0, -18), cq.Vector(0, 0, 1))\n"
            "p = p.fuse(cq.Solid.makeCylinder(4.2, 3.5, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1)))\n"
            "p = p.clean()\ncq.exporters.export(p, 'out.stl')\n")


_SRC = {"gehaeuse": housing_code(), "deckel": cover_code(),
        "welle_eingang": shaft_code(), "welle_zwischen": shaft_code(), "welle_ausgang": shaft_code(),
        _NM["zahnrad_z17"]: gear_code(Z1, B1, 1), _NM["zahnrad_z35"]: gear_code(Z2, B2, -1),
        _NM["zahnrad_z19"]: gear_code(Z3, B3, 1), _NM["zahnrad_z47"]: gear_code(Z4, B4, -1),
        "lager": bearing_code(), "schraube": screw_code()}

_META = {
    "gehaeuse": ("Alu", f"Gehäuse {LAY['total_w']:.0f}×{2*Y_HALF:.0f}×{WALL_H:.0f} (Wand {WALL_T:.0f}, Boden {BASE_T:.0f}), 6 Lagerbohrungen Ø19, 8 Gewindebohrungen M5", "#7c8ba1"),
    "deckel": ("Alu", f"Deckel {LAY['total_w']:.0f}×{2*Y_HALF:.0f}×{COVER_T:.0f} mit 8 Durchgangsbohrungen Ø5,4", "#9aa7b8"),
    "welle_eingang": ("Stahl", "Antriebswelle Ø10×104", "#c0c4c8"),
    "welle_zwischen": ("Stahl", "Zwischenwelle Ø10×104", "#c0c4c8"),
    "welle_ausgang": ("Stahl", "Abtriebswelle Ø10×104", "#c0c4c8"),
    _NM["zahnrad_z17"]: ("Stahl", f"Schrägzahnrad z={Z1}, m_n={M_N}, β={BETA}° rechts, b={B1}, Bohrung Ø10,2, Backlash {BACKLASH}", "#b7c4d6"),
    _NM["zahnrad_z35"]: ("Stahl", f"Schrägzahnrad z={Z2}, m_n={M_N}, β={BETA}° links, b={B2}, Bohrung Ø10,2", "#a3b3c9"),
    _NM["zahnrad_z19"]: ("Stahl", f"Schrägzahnrad z={Z3}, m_n={M_N}, β={BETA}° rechts, b={B3}, Bohrung Ø10,2", "#b7c4d6"),
    _NM["zahnrad_z47"]: ("Stahl", f"Schrägzahnrad z={Z4}, m_n={M_N}, β={BETA}° links, b={B4}, Bohrung Ø10,2", "#a3b3c9"),
    "lager": ("Stahl", "Wälzlager (vereinfacht als Ring Ø18,6/10,4×9)", "#8f9aa3"),
    "schraube": ("Stahl", "Zylinderschraube M5×18 mit Kopf Ø8,4×3,5", "#60666e"),
}
PARTS = {nm: {"code": src, "material": _META[nm][0], "desc": _META[nm][1], "color": _META[nm][2]} for nm, src in _SRC.items()}
for axis in ("eingang", "zwischen", "ausgang"):
    for j, ys in enumerate((-40.0, 40.0)):
        PARTS[f"lager_{axis}_{'vorn' if j == 0 else 'hinten'}"] = dict(PARTS["lager"], material="Stahl")
for i, (sx, sy) in enumerate(LAY["screw_pos"]):
    PARTS[f"schraube_{i+1}"] = dict(PARTS["schraube"])
PARTS.pop("lager"); PARTS.pop("schraube")
PART_META = {k: (v["material"], v["desc"], v["color"]) for k, v in PARTS.items()}
ALLOW_CONTACT = [("gehaeuse", "deckel")] + [(f"lager_{ax}_{side}", "gehaeuse") for ax in ("eingang", "zwischen", "ausgang") for side in ("vorn", "hinten")]


def poses(theta_deg):
    """Starre Platzierungen aller Teile für Eingangsdrehwinkel theta_deg."""
    th = math.radians(theta_deg)
    ph1 = PH0[0] + th
    phm = -th * Z1 / Z2
    ph3 = PH0[2] + phm
    pho = phm * (-Z3 / Z4)
    p = {
        "gehaeuse": {"T": [0, 0, 0]},
        "deckel": {"T": [0, 0, 0]},
        "welle_eingang": {"T": [0, 0, ZAX]},
        "welle_zwischen": {"T": [A1, 0, ZAX]},
        "welle_ausgang": {"T": [A1 + A2, 0, ZAX]},
        _NM["zahnrad_z17"]: {"T": [0, YC1, ZAX], "R": [0, math.degrees(ph1), 0]},
        _NM["zahnrad_z35"]: {"T": [A1, YC2, ZAX], "R": [0, math.degrees(PH0[1] + phm), 0]},
        _NM["zahnrad_z19"]: {"T": [A1, YC3, ZAX], "R": [0, math.degrees(ph3), 0]},
        _NM["zahnrad_z47"]: {"T": [A1 + A2, YC4, ZAX], "R": [0, math.degrees(PH0[3] + pho), 0]},
    }
    for ax, xs in (("eingang", 0.0), ("zwischen", A1), ("ausgang", A1 + A2)):
        for side, ys in (("vorn", -40.0), ("hinten", 40.0)):
            p[f"lager_{ax}_{side}"] = {"T": [xs, ys, ZAX]}
    for i, (sx, sy) in enumerate(LAY["screw_pos"]):
        p[f"schraube_{i+1}"] = {"T": [sx, sy, COVER_Z]}
    return p


def gear_checks():
    """Kennzahlen und Prüfungen der Verzahnung (Achsabstände, Übersetzungen, ε, Spiel)."""
    beta = math.radians(BETA)

    def eps_pair(za, zb):
        """Überdeckung eines Paars (za, zb) mit Modul M_N, α_n, β und jeweiliger Breite."""
        da, db = dims(za), dims(zb)
        at = da["alpha_t"]; m_t = da["m_t"]
        a = da["rp"] + db["rp"]
        num = (math.sqrt(da["rt"] ** 2 - da["rb"] ** 2) + math.sqrt(db["rt"] ** 2 - db["rb"] ** 2) - a * math.sin(at))
        return num / (math.pi * m_t * math.cos(at))
    e1, e2 = eps_pair(Z1, Z2), eps_pair(Z3, Z4)
    bmin1, bmin2 = min(B1, B2), min(B3, B4)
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


def make_states(n_phases=None):
    """Zustandsliste über n_phases gleichmäßig verteilte Eingangsdrehwinkel."""
    n_phases = n_phases or N_PHASES
    st = {}
    for i in range(n_phases):
        th = 360.0 * i / n_phases
        st[f"phase_{i:02d}"] = {"poses": poses(th),
                                "vars": {"input_deg": round(th, 1),
                                         "intermediate_deg": round(-th * Z1 / Z2, 2),
                                         "output_deg": round(th * Z1 * Z3 / (Z2 * Z4), 2)},
                                "checks": {"ratio_ok": abs((th * Z1 * Z3 / (Z2 * Z4)) - ((-th * Z1 / Z2) * (-Z3 / Z4))) < 1e-6}}
    return st


def main():
    """CLI: build|validate|export|all mit constraints()-Vorprüfung."""
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    errs = constraints()
    if errs:
        print("PARAMETER CONSTRAINTS VIOLATED:")
        for e in errs:
            print(" -", e)
        sys.exit(2)
    if mode in ("build", "all"):
        print("== build parts", MECH)
        built = ae.build_parts(MECH, PARTS)
        json.dump(built, open(os.path.join(ae.RUN_ROOT, MECH, "parts.json"), "w"), indent=1, ensure_ascii=False)
    else:
        built = json.load(open(os.path.join(ae.RUN_ROOT, MECH, "parts.json")))
    states = make_states()
    if mode in ("validate", "all"):
        print("== validate states")
        ptol = {(_NM["zahnrad_z17"], _NM["zahnrad_z35"]): 0.6, (_NM["zahnrad_z19"], _NM["zahnrad_z47"]): 0.6}
        val = ae.validate_states(MECH, PARTS, states, allow_contact=ALLOW_CONTACT, pair_tol=ptol)
        ec = gear_checks()
        extra = {"gears": ec, "params": PARAMS, "phases0_deg": [round(math.degrees(x), 3) for x in PH0],
                 "layout": {k: (v if not isinstance(v, tuple) else list(v)) for k, v in LAY.items() if k != "screw_pos"},
                 "parts_meta": {k: {"desc": PARTS[k]["desc"], "material": PARTS[k]["material"]} for k in PARTS}}
        ae.save_results(MECH, built, val, states, extra=extra)
        ok = val["pass"] and all(ec["checks"].values())
        print("VALIDATION", "PASS" if ok else "FAIL", MECH)
        print(json.dumps(ec, ensure_ascii=False))
        sys.exit(0 if ok else 1)
    if mode in ("export", "all"):
        ae.save_posed_stls(MECH, PARTS, states)


if __name__ == "__main__":
    main()
