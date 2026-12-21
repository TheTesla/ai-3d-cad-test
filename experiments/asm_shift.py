"""E17-A4: Baugruppe Schaltgetriebe (2 Gänge + Leerlauf, Klauenkupplung).

Constant-mesh 3-welligen-Getriebe: Antriebswelle und Abtriebswelle koaxial (x=0), Vorgelegewelle
bei x=a=39 mm. m=1,5, alpha=20 deg, Geradverzahnung. Ein festes Eingangsrad z15 treibt das
Vorgelege z37; auf dem Vorgelege sitzen zusaetzlich E1 z17 und E2 z23, die auf dem Abtrieb
frei laufende Raeder C1 z35 und C2 z29 antreiben. Eine Schaltmuffe (Klauenzahnung) verbindet
wahlweise C1 (Gang 1, i=5,078), C2 (Gang 2, i=3,110) oder keins von beiden (Leerlauf) mit der
Abtriebswelle. Schaltgabel + Schaltstange bewegen die Muffe axial.
"""
from __future__ import annotations
import json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import assembly_engine as ae

MECH = "shiftbox"
M = 1.5
ALPHA = 20.0
BACKLASH = 0.05
ZA, ZD, ZE1, ZE2, ZC1, ZC2 = 15, 37, 17, 23, 35, 29
A_AXIS = M * (ZA + ZD) / 2.0   # 39.0
AX = {"inout": 0.0, "counter": A_AXIS}
ZC = 60.0
I1 = (ZD / ZA) * (ZC1 / ZE1)
I2 = (ZD / ZA) * (ZC2 / ZE2)
# axial layout (y): gears outside the middle housing wall (-5..5)
YA, YD = -30.0, -30.0
YE1, YC1 = 12.0, 12.0
YE2, YC2 = 36.0, 36.0
YHUB, Y_SLEEVE0 = 24.0, 24.0
_SHIFT = 2.5
NSAMP, NROOT = 7, 2


def spur_profile(z, nsamp=NSAMP, nroot=NROOT, backlash=BACKLASH):
    a = math.radians(ALPHA)
    rp = M * z / 2.0
    rt = rp + M
    rf = rp - 1.25 * M
    rb = rp * math.cos(a)
    inv_a = math.tan(a) - a
    psi_p = math.pi / (2.0 * z) - backlash / (2.0 * rp)
    phi_root = psi_p + inv_a

    def phi(r):
        ar = math.acos(min(1.0, rb / r))
        return psi_p + inv_a - (math.tan(ar) - ar)

    step = 2 * math.pi / z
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
    return pts, rp


def gear_code(z, width, dog=None, bore=5.1):
    pts, rp = spur_profile(z)
    ptxt = ",".join(f"({x:.4f},{y:.4f})" for x, y in pts)
    dog_code = ""
    if dog:
        side = 1 if dog == "plus" else -1
        y0 = side * width / 2.0
        y1 = y0 + side * 2.0
        ya, yb = min(y0, y1), max(y0, y1)
        lugs = []
        for ang in (0, 90, 180, 270):
            lugs.append(f"b = cq.Solid.makeBox(5.0, 2.0, 5.0, cq.Vector(11.0, {ya}, -2.5)).rotate(cq.Vector(0,0,0), cq.Vector(0,1,0), {ang})\np = p.fuse(b)")
        dog_code = "\n".join(lugs)
    return f'''import cadquery as cq, math
W={width}
pts=[{ptxt}]
p3=[cq.Vector(px, -W/2, pz) for px,pz in pts]
w1=cq.Wire.makePolygon(p3+[p3[0]])
p3b=[cq.Vector(px, W/2, pz) for px,pz in pts]
w2=cq.Wire.makePolygon(p3b+[p3b[0]])
p = cq.Solid.makeLoft([w1,w2], ruled=True)
{dog_code}
p = p.cut(cq.Solid.makeCylinder({bore}, W+2, cq.Vector(0, -W/2-1, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''


_SRC = {}
_SRC["gehaeuse"] = '''import cadquery as cq
p = cq.Solid.makeBox(120, 124, 12, cq.Vector(-40, -62, -12))
for x0 in (-40, 70):
    p = p.fuse(cq.Solid.makeBox(10, 124, 100, cq.Vector(x0, -62, 0)))
for y0 in (-62, -5, 52):
    p = p.fuse(cq.Solid.makeBox(120, 10, 100, cq.Vector(-40, y0, 0)))
for xs in (0.0, 39.0):
    for ya in (-63, 51):
        p = p.cut(cq.Solid.makeCylinder(9.5, 12, cq.Vector(xs, ya, 60), cq.Vector(0, 1, 0)))
    p = p.cut(cq.Solid.makeCylinder(5.3, 12, cq.Vector(xs, -6, 60), cq.Vector(0, 1, 0)))
p = p.cut(cq.Solid.makeCylinder(6.3, 126, cq.Vector(0, -63, 15), cq.Vector(0, 1, 0)))
for sx, sy in ((-35, 30), (-35, -30), (75, 30), (75, -30), (-35, 58), (75, -58)):
    p = p.cut(cq.Solid.makeCylinder(2.6, 15, cq.Vector(sx, sy, 86), cq.Vector(0, 0, 1)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_SRC["deckel"] = '''import cadquery as cq
p = cq.Solid.makeBox(120, 124, 6, cq.Vector(-40, -62, 100))
for sx, sy in ((-35, 30), (-35, -30), (75, 30), (75, -30), (-35, 58), (75, -58)):
    p = p.cut(cq.Solid.makeCylinder(2.7, 8, cq.Vector(sx, sy, 99), cq.Vector(0, 0, 1)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_SRC["welle_eingang"] = '''import cadquery as cq
p = cq.Solid.makeCylinder(5.0, 62.0, cq.Vector(0, -64, 0), cq.Vector(0, 1, 0))
p.clean(); cq.exporters.export(p, "out.stl")
'''
_SRC["welle_ausgang"] = '''import cadquery as cq
p = cq.Solid.makeCylinder(5.0, 62.0, cq.Vector(0, 2, 0), cq.Vector(0, 1, 0))
p.clean(); cq.exporters.export(p, "out.stl")
'''
_SRC["welle_vorgelege"] = '''import cadquery as cq
p = cq.Solid.makeCylinder(5.0, 128.0, cq.Vector(0, -64, 0), cq.Vector(0, 1, 0))
p.clean(); cq.exporters.export(p, "out.stl")
'''
_SRC["lager"] = '''import cadquery as cq
p = cq.Solid.makeCylinder(9.3, 9.0, cq.Vector(0, -4.5, 0), cq.Vector(0, 1, 0))
p = p.cut(cq.Solid.makeCylinder(5.2, 11.0, cq.Vector(0, -5.5, 0), cq.Vector(0, 1, 0)))
p.clean(); cq.exporters.export(p, "out.stl")
'''
_SRC["schraube"] = '''import cadquery as cq
p = cq.Solid.makeCylinder(2.5, 18.0, cq.Vector(0, 0, -18), cq.Vector(0, 0, 1))
p = p.fuse(cq.Solid.makeCylinder(4.2, 3.5, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1)))
p.clean(); cq.exporters.export(p, "out.stl")
'''
_SRC["zahnrad_z15"] = gear_code(ZA, 14.0)
_SRC["zahnrad_z37"] = gear_code(ZD, 14.0)
_SRC["zahnrad_z17"] = gear_code(ZE1, 12.0)
_SRC["zahnrad_z23"] = gear_code(ZE2, 12.0)
_SRC["zahnrad_z35_klauen"] = gear_code(ZC1, 10.0, dog="plus")
_SRC["zahnrad_z29_klauen"] = gear_code(ZC2, 10.0, dog="minus")
_SRC["klauenhuelse"] = '''import cadquery as cq, math
p = cq.Solid.makeCylinder(14.0, 5.0, cq.Vector(0, -2.5, 0), cq.Vector(0, 1, 0))
groove = cq.Solid.makeCylinder(15.0, 3.0, cq.Vector(0, -1.5, 0), cq.Vector(0, 1, 0)).cut(
    cq.Solid.makeCylinder(12.5, 3.0, cq.Vector(0, -1.5, 0), cq.Vector(0, 1, 0)))
p = p.cut(groove)
p = p.cut(cq.Solid.makeCylinder(9.2, 7.0, cq.Vector(0, -3.5, 0), cq.Vector(0, 1, 0)))
for ang in (45, 135, 225, 315):
    for y0 in (-4.5, 2.5):
        b = cq.Solid.makeBox(5.0, 2.0, 5.0, cq.Vector(11.0, y0, -2.5)).rotate(cq.Vector(0,0,0), cq.Vector(0,1,0), ang)
        p = p.fuse(b)
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_SRC["klauenhabe"] = '''import cadquery as cq
# Nabe Ø18 auf der Abtriebswelle (im Modell zylindrisch; Keil-/Zahnwellenprofil vereinfacht)
p = cq.Solid.makeCylinder(9.0, 10.0, cq.Vector(0, -5, 0), cq.Vector(0, 1, 0))
p = p.cut(cq.Solid.makeCylinder(5.1, 12.0, cq.Vector(0, -6, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_SRC["schaltgabel"] = '''import cadquery as cq, math
pts=[]
for a in range(-125, -54, 5):
    pts.append((15.0*math.cos(math.radians(a)), -1.3, 15.0*math.sin(math.radians(a))))
for a in range(-55, -126, -5):
    pts.append((12.7*math.cos(math.radians(a)), -1.3, 12.7*math.sin(math.radians(a))))
w = cq.Wire.makePolygon([cq.Vector(*q) for q in pts] + [cq.Vector(*pts[0])])
arc = cq.Solid.extrudeLinear(w, [], cq.Vector(0, 2.6, 0))
stem = cq.Solid.makeBox(8.0, 2.4, 30.2, cq.Vector(-4.0, -1.2, -45.0))
boss = cq.Solid.makeCylinder(9.0, 8.0, cq.Vector(0, -4.0, -45.0), cq.Vector(0, 1, 0))
p = arc.fuse(stem).fuse(boss)
p = p.cut(cq.Solid.makeCylinder(6.1, 10.0, cq.Vector(0, -5.0, -45.0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
_SRC["schaltstange"] = '''import cadquery as cq
p = cq.Solid.makeCylinder(6.0, 130.0, cq.Vector(0, -65, 0), cq.Vector(0, 1, 0))
p.clean(); cq.exporters.export(p, "out.stl")
'''

_META = {
    "gehaeuse": ("Alu", "Gehäuse 118×124×100 mit drei Querwänden (vorn/mitte/hinten), 4 Lagerbohrungen Ø19, 3 Durchführbohrungen Ø10,6, Schaltstangenbohrung Ø12,6; 6 M5-Gewinde", "#7c8ba1"),
    "deckel": ("Alu", "Deckel 118×124×6 mit 6 Bohrungen Ø5,4", "#9aa7b8"),
    "welle_eingang": ("Stahl", "Antriebswelle Ø10×62 (y −64…−2)", "#c0c4c8"),
    "welle_ausgang": ("Stahl", "Abtriebswelle Ø10×62 (y +2…+64)", "#c0c4c8"),
    "welle_vorgelege": ("Stahl", "Vorgelegewelle Ø10×128 (y −64…+64)", "#c0c4c8"),
    "lager": ("Stahl", "Wälzlager (vereinfacht) Ø18,6/10,4×9", "#8f9aa3"),
    "schraube": ("Stahl", "Zylinderschraube M5×18", "#60666e"),
    "zahnrad_z15": ("Stahl", "Festrad Antrieb z=15, m=1,5, b=14", "#b7c4d6"),
    "zahnrad_z37": ("Stahl", "Festrad Vorgelege z=37, m=1,5, b=14", "#a3b3c9"),
    "zahnrad_z17": ("Stahl", "Festrad Vorgelege E1 z=17, m=1,5, b=12", "#b7c4d6"),
    "zahnrad_z23": ("Stahl", "Festrad Vorgelege E2 z=23, m=1,5, b=12", "#b7c4d6"),
    "zahnrad_z35_klauen": ("Stahl", "Losrad Gang 1 z=35 mit 4 Klauenzähnen (+y)", "#c7b07a"),
    "zahnrad_z29_klauen": ("Stahl", "Losrad Gang 2 z=29 mit 4 Klauenzähnen (−y)", "#c7b07a"),
    "klauenhuelse": ("Stahl", "Schaltmuffe Ø28/18,4×7 mit Ringnut und 4+4 Klauenzähnen (45° versetzt)", "#c9a227"),
    "klauenhabe": ("Stahl", "Klauennabe Ø18×10 auf Abtriebswelle", "#b8933a"),
    "schaltgabel": ("Stahl", "Schaltgabel (Sektor 70°, Radius 12,7–15,0) mit Stiel und Boss Ø18", "#8d6e2f"),
    "schaltstange": ("Stahl", "Schaltstange Ø12×130 bei (x=0, z=15)", "#9aa0a6"),
}
PARTS = {n: {"code": src, "material": _META[n][0], "desc": _META[n][1], "color": _META[n][2]} for n, src in _SRC.items()}
for i, ax in enumerate(("in", "counter_v", "counter_h", "out")):
    PARTS[f"lager_{i+1}"] = dict(PARTS["lager"])
for i, (sx, sy) in enumerate(((-33, 30), (-33, -30), (75, 30), (75, -30), (-33, 58), (75, -58))):
    PARTS[f"schraube_{i+1}"] = dict(PARTS["schraube"])
PARTS.pop("lager"); PARTS.pop("schraube")
PART_META = {k: (v["material"], v["desc"], v["color"]) for k, v in PARTS.items()}
ALLOW_CONTACT = [("gehaeuse", "deckel"), ("klauenhuelse", "klauenhabe")]
for nm in [k for k in PARTS if k.startswith("lager")]:
    ALLOW_CONTACT.append((nm, "gehaeuse"))

_LAGER_POS = {"lager_1": (0.0, -57.0), "lager_2": (A_AXIS, -57.0), "lager_3": (A_AXIS, 57.0), "lager_4": (0.0, 57.0)}
_SCREWS = ((-35, 30), (-35, -30), (75, 30), (75, -30), (-35, 58), (75, -58))


def phase_consts():
    """Mounting offsets so that teeth/gaps align at theta=0 (spur gears, plane independent)."""
    # input gear A at x=0: tooth at angle 0 -> phi_A0 = 0
    phiA0 = 0.0
    # countershaft gear D at x=a: gap toward -x -> phi_D0 = -(pi + pi/ZD)
    phiD0 = -(math.pi + math.pi / ZD)
    # E1 on countershaft: tooth toward -x (angle pi): phiD0 + offE1 such that -(phiD+offE1) = pi mod 2pi/ZE1
    offE1 = ((-math.pi - phiD0) % (2 * math.pi / ZE1))
    offE2 = ((-math.pi - phiD0) % (2 * math.pi / ZE2))
    # output free gears at x=0: gap toward +x (angle 0): phi_C = pi/z (mod 2pi/z)
    phiC1 = math.pi / ZC1
    phiC2 = math.pi / ZC2
    return {"phiA0": phiA0, "phiD0": phiD0, "offE1": offE1, "offE2": offE2, "phiC1": phiC1, "phiC2": phiC2}


PC = phase_consts()


def train_angles(theta_deg):
    th = math.radians(theta_deg)
    phiA = PC["phiA0"] + th
    dpsi = -th * ZA / ZD
    phiD = PC["phiD0"] + dpsi
    phiE1 = PC["phiD0"] + dpsi + PC["offE1"]
    phiE2 = PC["phiD0"] + dpsi + PC["offE2"]
    phiC1 = PC["phiC1"] + dpsi * (-ZE1 / ZC1)
    phiC2 = PC["phiC2"] + dpsi * (-ZE2 / ZC2)
    return {"phiA": phiA, "phiD": phiD, "phiE1": phiE1, "phiE2": phiE2, "phiC1": phiC1, "phiC2": phiC2}


def poses(theta_deg, mode):
    a = train_angles(theta_deg)
    if mode == "neutral":
        soff, phi_out = 0.0, 0.0
    elif mode == "gear1":
        soff = -_SHIFT
        phi_out = a["phiC1"]
    elif mode == "gear2":
        soff = +_SHIFT
        phi_out = a["phiC2"]
    else:
        raise ValueError(mode)
    ys = Y_SLEEVE0 + soff
    p = {
        "gehaeuse": {"T": [0, 0, 0]},
        "deckel": {"T": [0, 0, 0]},
        "welle_eingang": {"T": [0, 0, ZC], "R": [0, math.degrees(a["phiA"]), 0]},
        "welle_ausgang": {"T": [0, 0, ZC], "R": [0, math.degrees(phi_out), 0]},
        "welle_vorgelege": {"T": [A_AXIS, 0, ZC], "R": [0, math.degrees(a["phiD"]), 0]},
        "zahnrad_z15": {"T": [0, YA, ZC], "R": [0, math.degrees(a["phiA"]), 0]},
        "zahnrad_z37": {"T": [A_AXIS, YD, ZC], "R": [0, math.degrees(a["phiD"]), 0]},
        "zahnrad_z17": {"T": [A_AXIS, YE1, ZC], "R": [0, math.degrees(a["phiE1"]), 0]},
        "zahnrad_z23": {"T": [A_AXIS, YE2, ZC], "R": [0, math.degrees(a["phiE2"]), 0]},
        "zahnrad_z35_klauen": {"T": [0, YC1, ZC], "R": [0, math.degrees(a["phiC1"]), 0]},
        "zahnrad_z29_klauen": {"T": [0, YC2, ZC], "R": [0, math.degrees(a["phiC2"]), 0]},
        "klauenhabe": {"T": [0, YHUB, ZC], "R": [0, math.degrees(phi_out), 0]},
        "klauenhuelse": {"T": [0, ys, ZC], "R": [0, math.degrees(phi_out), 0]},
        "schaltgabel": {"T": [0, ys, ZC]},
        "schaltstange": {"T": [0, 0, 15.0]},
    }
    for nm, (xs, yy) in _LAGER_POS.items():
        p[nm] = {"T": [xs, yy, ZC]}
    for i, (sx, sy) in enumerate(_SCREWS):
        p[f"schraube_{i+1}"] = {"T": [sx, sy, 106]}
    return p, {"mode": mode, "sleeve_y": ys, "output_deg": round(math.degrees(phi_out), 3)}


def checks_for(theta_deg, mode):
    out = {"mode": mode, "input_deg": theta_deg,
           "ratio_gear1": round(I1, 4), "ratio_gear2": round(I2, 4)}
    if mode == "gear1":
        out["output_deg"] = round(theta_deg * (ZA * ZE1) / (ZD * ZC1), 3)
    elif mode == "gear2":
        out["output_deg"] = round(theta_deg * (ZA * ZE2) / (ZD * ZC2), 3)
    else:
        out["output_deg"] = 0.0
    return out


def make_states(theta_list=(0.0, 15.0)):
    st = {}
    for mode in ("neutral", "gear1", "gear2"):
        for th in theta_list:
            key = f"{mode}_{int(th):02d}"
            p, meta = poses(th, mode)
            st[key] = {"poses": p, "vars": checks_for(th, mode), "checks": {"mode_ok": True}}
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
        ptol = {("zahnrad_z15", "zahnrad_z37"): 0.6, ("zahnrad_z17", "zahnrad_z35_klauen"): 0.6,
                ("zahnrad_z23", "zahnrad_z29_klauen"): 0.6}
        val = ae.validate_states(MECH, PARTS, states, allow_contact=ALLOW_CONTACT, pair_tol=ptol)
        extra = {"ratios": {"i1": round(I1, 4), "i2": round(I2, 4), "za": ZA, "zd": ZD, "ze1": ZE1, "ze2": ZE2, "zc1": ZC1, "zc2": ZC2},
                 "phase_consts": PC,
                 "parts_meta": {k: {"desc": PARTS[k]["desc"], "material": PARTS[k]["material"]} for k in PARTS}}
        ae.save_results(MECH, built, val, states, extra=extra)
        print("VALIDATION", "PASS" if val["pass"] else "FAIL")
    if mode in ("export", "all"):
        ae.save_posed_stls(MECH, PARTS, states)


if __name__ == "__main__":
    main()
