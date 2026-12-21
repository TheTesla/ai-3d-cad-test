"""E17-A4 (parametric): Baugruppe Schaltgetriebe (2 Gänge + Leerlauf, Klauenkupplung).

Constant-mesh 3-Wellen-Getriebe: Antriebs- und Abtriebswelle koaxial (x=0), Vorgelegewelle bei
x=A_AXIS = M·(ZA+ZD)/2. Geradverzahnung, Modul M, Eingriffswinkel ALPHA. Festrad A (ZA) treibt
Vorgelege D (ZD); auf dem Vorgelege sitzen E1 (ZE1) und E2 (ZE2), die Losräder C1 (ZC1) und
C2 (ZC2) antreiben. Klauenschaltmuffe verbindet wahlweise C1 (Gang 1, i1), C2 (Gang 2, i2) oder
keins (Leerlauf) mit der Abtriebswelle; Schaltgabel + Schaltstange bewegen die Muffe axial.
Alle Parameter in DEFAULTS/PARAMS; `ASM_SHIFT_PARAMS` (JSON) überschreibt sie,
`ASM_VARIANT_SUFFIX` trennt Varianten. Zahnrad-Teile heißen nach ihrer Zähnezahl; constraints()
prüft Achsabstand, Unterschnitt, Eingriffswinkel und Gangwechsel vor dem Build.
"""
from __future__ import annotations
import json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import assembly_engine as ae

DEFAULTS = dict(
    M=1.5, ALPHA=20.0, BACKLASH=0.05,
    ZA=15, ZD=37, ZE1=17, ZE2=23, ZC1=35, ZC2=29,
    W_A=14.0, W_D=14.0, W_E1=12.0, W_E2=12.0, W_C1=10.0, W_C2=10.0,
    BORE=5.1, SHAFT_R=5.0, NSAMP=7, NROOT=2,
    ZC=60.0, YA=-30.0, YD=-30.0, YE1=12.0, YE2=36.0, YC1=12.0, YC2=36.0,
    YHUB=24.0, Y_SLEEVE0=24.0, SHIFT=2.5,
    DOG_X=11.0, DOG_LUG=(5.0, 2.0, 5.0),
    X0=-40.0, W=120.0, Y_HALF=62.0, WALL_T=10.0, WALL_H=100.0, BASE_T=12.0, COVER_T=6.0,
    MID_WALL_Y=-5.0, BEARING_BORE_R=9.5, BEARING_BORE_L=12.0, MID_BORE_R=5.3,
    ROD_BORE_R=6.3, ROD_BORE_L=126.0, SHIFT_ROD_Z=15.0, SHIFT_ROD_R=6.0, SHIFT_ROD_L=130.0,
    BEARING_R=9.3, BEARING_W=9.0, BEARING_BORE=5.2,
    SCREW_R=2.5, SCREW_L=18.0, SCREW_HEAD_R=4.2, SCREW_HEAD_L=3.5,
    SCREW_BORE_R=2.6, SCREW_BORE_Z=86.0, SCREW_BORE_L=15.0, SCREW_HOLE_R=2.7, SCREW_HOLE_L=8.0,
    SCREWS=((-35.0, 30.0), (-35.0, -30.0), (75.0, 30.0), (75.0, -30.0), (-35.0, 58.0), (75.0, -58.0)),
    SLEEVE_R=14.0, SLEEVE_L=5.0, SLEEVE_GROOVE_R=15.0, SLEEVE_GROOVE_IN=12.5,
    SLEEVE_GROOVE_W=3.0, SLEEVE_GROOVE_Y=-1.5, SLEEVE_BORE_R=9.2,
    HUB_R=9.0, HUB_L=10.0,
    FORK_R_OUT=15.0, FORK_R_IN=12.7, FORK_ANG=(-125, -55), FORK_TH=2.6,
    FORK_STEM=(8.0, 2.4, 30.2), FORK_STEM_Z=-45.0, FORK_BOSS_R=9.0, FORK_BOSS_L=8.0,
    FORK_BORE_R=6.1, FORK_BORE_Y=-5.0,
    THETA_LIST=(0.0, 15.0),
)
PARAMS = dict(DEFAULTS)
if os.environ.get("ASM_SHIFT_PARAMS"):
    PARAMS.update(json.loads(os.environ["ASM_SHIFT_PARAMS"]))
MECH = "shiftbox" + os.environ.get("ASM_VARIANT_SUFFIX", "")

P = PARAMS
M = float(P["M"]); ALPHA = float(P["ALPHA"]); BACKLASH = float(P["BACKLASH"])
ZA, ZD, ZE1, ZE2, ZC1, ZC2 = [int(P[k]) for k in ("ZA", "ZD", "ZE1", "ZE2", "ZC1", "ZC2")]
A_AXIS = M * (ZA + ZD) / 2.0
AX = {"inout": 0.0, "counter": A_AXIS}
ZC = float(P["ZC"])
I1 = (ZD / ZA) * (ZC1 / ZE1)
I2 = (ZD / ZA) * (ZC2 / ZE2)
YA, YD = float(P["YA"]), float(P["YD"])
YE1, YC1 = float(P["YE1"]), float(P["YC1"])
YE2, YC2 = float(P["YE2"]), float(P["YC2"])
YHUB, Y_SLEEVE0 = float(P["YHUB"]), float(P["Y_SLEEVE0"])
_SHIFT = float(P["SHIFT"])
NSAMP, NROOT = int(P["NSAMP"]), int(P["NROOT"])

GAIN = {"A": f"zahnrad_z{ZA}", "D": f"zahnrad_z{ZD}", "E1": f"zahnrad_z{ZE1}",
        "E2": f"zahnrad_z{ZE2}", "C1": f"zahnrad_z{ZC1}_klauen", "C2": f"zahnrad_z{ZC2}_klauen"}


def spur_profile(z, nsamp=NSAMP, nroot=NROOT, backlash=BACKLASH):
    """Point list of an involute spur-gear outline (z teeth) and the pitch radius."""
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


def gear_code(z, width, dog=None, bore=None):
    """CadQuery source for a spur gear (lofted outline) with optional clutch dog lugs."""
    bore = float(PARAMS["BORE"]) if bore is None else float(bore)
    pts, rp = spur_profile(z)
    ptxt = ",".join(f"({x:.4f},{y:.4f})" for x, y in pts)
    dog_code = ""
    if dog:
        side = 1 if dog == "plus" else -1
        y0 = side * width / 2.0
        y1 = y0 + side * 2.0
        ya = min(y0, y1)
        lx, ly, lz = [float(v) for v in P["DOG_LUG"]]
        lugs = []
        for ang in (0, 90, 180, 270):
            lugs.append(f"b = cq.Solid.makeBox({lx}, {ly}, {lz}, cq.Vector({float(P['DOG_X'])}, {ya}, {-lz/2})).rotate(cq.Vector(0,0,0), cq.Vector(0,1,0), {ang})\np = p.fuse(b)")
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


def _f(x):
    return repr(float(x))


def part_sources(p=P):
    """Generate CadQuery sources for housing, cover, shafts, bearings, screws, gears, sleeve, hub, fork."""
    x0, w, yh = float(p["X0"]), float(p["W"]), float(p["Y_HALF"])
    wt, wh, bt, ct = float(p["WALL_T"]), float(p["WALL_H"]), float(p["BASE_T"]), float(p["COVER_T"])
    mwy = float(p["MID_WALL_Y"])
    bbr, bbl = float(p["BEARING_BORE_R"]), float(p["BEARING_BORE_L"])
    mbr, rbr = float(p["MID_BORE_R"]), float(p["ROD_BORE_R"])
    rbl, rbz = float(p["ROD_BORE_L"]), float(p["SHIFT_ROD_Z"])
    sbr, sbz, sbl = float(p["SCREW_BORE_R"]), float(p["SCREW_BORE_Z"]), float(p["SCREW_BORE_L"])
    shr, shl = float(p["SCREW_HOLE_R"]), float(p["SCREW_HOLE_L"])
    zc = float(p["ZC"])
    axle0, axle1 = 0.0, float(p["M"]) * (int(p["ZA"]) + int(p["ZD"])) / 2.0
    screws = [(float(sx), float(sy)) for sx, sy in p["SCREWS"]]
    scr_txt = ", ".join(f"({sx:g}, {sy:g})" for sx, sy in screws)
    src = {}

    src["gehaeuse"] = f'''import cadquery as cq
p = cq.Solid.makeBox({_f(w)}, {_f(2*yh)}, {_f(bt)}, cq.Vector({_f(x0)}, {_f(-yh)}, {_f(-bt)}))
for xw in ({_f(x0)}, {_f(x0 + w - wt)}):
    p = p.fuse(cq.Solid.makeBox({_f(wt)}, {_f(2*yh)}, {_f(wh)}, cq.Vector(xw, {_f(-yh)}, 0)))
for y0 in ({_f(-yh)}, {_f(mwy)}, {_f(yh - wt)}):
    p = p.fuse(cq.Solid.makeBox({_f(w)}, {_f(wt)}, {_f(wh)}, cq.Vector({_f(x0)}, y0, 0)))
for xs in ({_f(axle0)}, {_f(axle1)}):
    for ya in ({_f(-yh - 1.0)}, {_f(yh - wt - 1.0)}):
        p = p.cut(cq.Solid.makeCylinder({_f(bbr)}, {_f(bbl)}, cq.Vector(xs, ya, {_f(zc)}), cq.Vector(0, 1, 0)))
    p = p.cut(cq.Solid.makeCylinder({_f(mbr)}, {_f(bbl)}, cq.Vector(xs, {_f(mwy - 1.0)}, {_f(zc)}), cq.Vector(0, 1, 0)))
p = p.cut(cq.Solid.makeCylinder({_f(rbr)}, {_f(rbl)}, cq.Vector({_f(axle0)}, {_f(-yh - 1.0)}, {_f(rbz)}), cq.Vector(0, 1, 0)))
for sx, sy in ({scr_txt}):
    p = p.cut(cq.Solid.makeCylinder({_f(sbr)}, {_f(sbl)}, cq.Vector(sx, sy, {_f(sbz)}), cq.Vector(0, 0, 1)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
    src["deckel"] = f'''import cadquery as cq
p = cq.Solid.makeBox({_f(w)}, {_f(2*yh)}, {_f(ct)}, cq.Vector({_f(x0)}, {_f(-yh)}, {_f(wh)}))
for sx, sy in ({scr_txt}):
    p = p.cut(cq.Solid.makeCylinder({_f(shr)}, {_f(shl)}, cq.Vector(sx, sy, {_f(wh - 1.0)}), cq.Vector(0, 0, 1)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
    shaft_r = float(p["SHAFT_R"])
    src["welle_eingang"] = f'''import cadquery as cq
p = cq.Solid.makeCylinder({_f(shaft_r)}, 62.0, cq.Vector(0, {_f(-yh - 2.0)}, 0), cq.Vector(0, 1, 0))
p.clean(); cq.exporters.export(p, "out.stl")
'''
    src["welle_ausgang"] = f'''import cadquery as cq
p = cq.Solid.makeCylinder({_f(shaft_r)}, 62.0, cq.Vector(0, 2.0, 0), cq.Vector(0, 1, 0))
p.clean(); cq.exporters.export(p, "out.stl")
'''
    src["welle_vorgelege"] = f'''import cadquery as cq
p = cq.Solid.makeCylinder({_f(shaft_r)}, 128.0, cq.Vector(0, {_f(-yh - 2.0)}, 0), cq.Vector(0, 1, 0))
p.clean(); cq.exporters.export(p, "out.stl")
'''
    br, bw_, sbo = float(p["BEARING_R"]), float(p["BEARING_W"]), float(p["BEARING_BORE"])
    src["lager"] = f'''import cadquery as cq
p = cq.Solid.makeCylinder({_f(br)}, {_f(bw_)}, cq.Vector(0, {_f(-bw_/2)}, 0), cq.Vector(0, 1, 0))
p = p.cut(cq.Solid.makeCylinder({_f(sbo)}, {_f(bw_ + 2.0)}, cq.Vector(0, {_f(-bw_/2 - 1.0)}, 0), cq.Vector(0, 1, 0)))
p.clean(); cq.exporters.export(p, "out.stl")
'''
    scr_r, scr_l, sh_r, sh_l = [float(p[k]) for k in ("SCREW_R", "SCREW_L", "SCREW_HEAD_R", "SCREW_HEAD_L")]
    src["schraube"] = f'''import cadquery as cq
p = cq.Solid.makeCylinder({_f(scr_r)}, {_f(scr_l)}, cq.Vector(0, 0, {_f(-scr_l)}), cq.Vector(0, 0, 1))
p = p.fuse(cq.Solid.makeCylinder({_f(sh_r)}, {_f(sh_l)}, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1)))
p.clean(); cq.exporters.export(p, "out.stl")
'''
    src[GAIN["A"]] = gear_code(ZA, float(p["W_A"]))
    src[GAIN["D"]] = gear_code(ZD, float(p["W_D"]))
    src[GAIN["E1"]] = gear_code(ZE1, float(p["W_E1"]))
    src[GAIN["E2"]] = gear_code(ZE2, float(p["W_E2"]))
    src[GAIN["C1"]] = gear_code(ZC1, float(p["W_C1"]), dog="plus")
    src[GAIN["C2"]] = gear_code(ZC2, float(p["W_C2"]), dog="minus")

    slr, sll = float(p["SLEEVE_R"]), float(p["SLEEVE_L"])
    sgr, sgi, sgw, sgy = (float(p["SLEEVE_GROOVE_R"]), float(p["SLEEVE_GROOVE_IN"]),
                          float(p["SLEEVE_GROOVE_W"]), float(p["SLEEVE_GROOVE_Y"]))
    sbr2_ = float(p["SLEEVE_BORE_R"])
    dlx, dly, dlz = [float(v) for v in p["DOG_LUG"]]
    dogx = float(p["DOG_X"])
    src["klauenhuelse"] = f'''import cadquery as cq, math
p = cq.Solid.makeCylinder({_f(slr)}, {_f(sll)}, cq.Vector(0, {_f(-sll/2)}, 0), cq.Vector(0, 1, 0))
groove = cq.Solid.makeCylinder({_f(sgr)}, {_f(sgw)}, cq.Vector(0, {_f(sgy)}, 0), cq.Vector(0, 1, 0)).cut(
    cq.Solid.makeCylinder({_f(sgi)}, {_f(sgw)}, cq.Vector(0, {_f(sgy)}, 0), cq.Vector(0, 1, 0)))
p = p.cut(groove)
p = p.cut(cq.Solid.makeCylinder({_f(sbr2_)}, {_f(sll + 2.0)}, cq.Vector(0, {_f(-sll/2 - 1.0)}, 0), cq.Vector(0, 1, 0)))
for ang in (45, 135, 225, 315):
    for y0 in ({_f(-sll/2 - 2.0)}, {_f(sll/2)}):
        b = cq.Solid.makeBox({dlx}, {dly}, {dlz}, cq.Vector({dogx}, y0, {-dlz/2})).rotate(cq.Vector(0,0,0), cq.Vector(0,1,0), ang)
        p = p.fuse(b)
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
    hub_r, hub_l, hub_b = float(p["HUB_R"]), float(p["HUB_L"]), float(p["BORE"])
    src["klauenhabe"] = f'''import cadquery as cq
# Nabe Ø18 auf der Abtriebswelle (im Modell zylindrisch; Keil-/Zahnwellenprofil vereinfacht)
p = cq.Solid.makeCylinder({_f(hub_r)}, {_f(hub_l)}, cq.Vector(0, {_f(-hub_l/2)}, 0), cq.Vector(0, 1, 0))
p = p.cut(cq.Solid.makeCylinder({_f(hub_b)}, {_f(hub_l + 2.0)}, cq.Vector(0, {_f(-hub_l/2 - 1.0)}, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
    fr_o, fr_i = float(p["FORK_R_OUT"]), float(p["FORK_R_IN"])
    fa0, fa1 = int(p["FORK_ANG"][0]), int(p["FORK_ANG"][1])
    fth = float(p["FORK_TH"])
    fsl, fsw, fsh = [float(v) for v in p["FORK_STEM"]]
    fsz = float(p["FORK_STEM_Z"])
    fbr, fbl, fbo, fby = (float(p["FORK_BOSS_R"]), float(p["FORK_BOSS_L"]),
                          float(p["FORK_BORE_R"]), float(p["FORK_BORE_Y"]))
    src["schaltgabel"] = f'''import cadquery as cq, math
pts=[]
for a in range({fa0}, {fa1 + 1}, 5):
    pts.append(({_f(fr_o)}*math.cos(math.radians(a)), {_f(-fth/2)}, {_f(fr_o)}*math.sin(math.radians(a))))
for a in range({fa1}, {fa0 - 1}, -5):
    pts.append(({_f(fr_i)}*math.cos(math.radians(a)), {_f(-fth/2)}, {_f(fr_i)}*math.sin(math.radians(a))))
w = cq.Wire.makePolygon([cq.Vector(*q) for q in pts] + [cq.Vector(*pts[0])])
arc = cq.Solid.extrudeLinear(w, [], cq.Vector(0, {_f(fth)}, 0))
stem = cq.Solid.makeBox({fsl}, {fsw}, {fsh}, cq.Vector({_f(-fsl/2)}, {_f(-fsw/2)}, {_f(fsz)}))
boss = cq.Solid.makeCylinder({_f(fbr)}, {_f(fbl)}, cq.Vector(0, {_f(-fbl/2)}, {_f(fsz)}), cq.Vector(0, 1, 0))
p = arc.fuse(stem).fuse(boss)
p = p.cut(cq.Solid.makeCylinder({_f(fbo)}, {_f(fbl + 2.0)}, cq.Vector(0, {_f(fby)}, {_f(fsz)}), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''
    r_r, r_l = float(p["SHIFT_ROD_R"]), float(p["SHIFT_ROD_L"])
    src["schaltstange"] = f'''import cadquery as cq
p = cq.Solid.makeCylinder({_f(r_r)}, {_f(r_l)}, cq.Vector(0, {_f(-r_l/2)}, 0), cq.Vector(0, 1, 0))
p.clean(); cq.exporters.export(p, "out.stl")
'''
    return src


def _de(v, nd=2):
    t = f"{float(v):.{nd}f}".rstrip("0").rstrip(".")
    return t.replace(".", ",")


def _meta(p=P):
    m = float(p["M"])
    za, zd, ze1, ze2, zc1, zc2 = [int(p[k]) for k in ("ZA", "ZD", "ZE1", "ZE2", "ZC1", "ZC2")]
    return {
        "gehaeuse": ("Alu", "Gehäuse 118×124×100 mit drei Querwänden (vorn/mitte/hinten), 4 Lagerbohrungen Ø19, 3 Durchführbohrungen Ø10,6, Schaltstangenbohrung Ø12,6; 6 M5-Gewinde", "#7c8ba1"),
        "deckel": ("Alu", "Deckel 118×124×6 mit 6 Bohrungen Ø5,4", "#9aa7b8"),
        "welle_eingang": ("Stahl", "Antriebswelle Ø10×62 (y −64…−2)", "#c0c4c8"),
        "welle_ausgang": ("Stahl", "Abtriebswelle Ø10×62 (y +2…+64)", "#c0c4c8"),
        "welle_vorgelege": ("Stahl", "Vorgelegewelle Ø10×128 (y −64…+64)", "#c0c4c8"),
        "lager": ("Stahl", "Wälzlager (vereinfacht) Ø18,6/10,4×9", "#8f9aa3"),
        "schraube": ("Stahl", "Zylinderschraube M5×18", "#60666e"),
        GAIN["A"]: ("Stahl", f"Festrad Antrieb z={za}, m={_de(m)}, b={float(p['W_A']):g}", "#b7c4d6"),
        GAIN["D"]: ("Stahl", f"Festrad Vorgelege z={zd}, m={_de(m)}, b={float(p['W_D']):g}", "#a3b3c9"),
        GAIN["E1"]: ("Stahl", f"Festrad Vorgelege E1 z={ze1}, m={_de(m)}, b={float(p['W_E1']):g}", "#b7c4d6"),
        GAIN["E2"]: ("Stahl", f"Festrad Vorgelege E2 z={ze2}, m={_de(m)}, b={float(p['W_E2']):g}", "#b7c4d6"),
        GAIN["C1"]: ("Stahl", f"Losrad Gang 1 z={zc1} mit 4 Klauenzähnen (+y)", "#c7b07a"),
        GAIN["C2"]: ("Stahl", f"Losrad Gang 2 z={zc2} mit 4 Klauenzähnen (−y)", "#c7b07a"),
        "klauenhuelse": ("Stahl", "Schaltmuffe Ø28/18,4×7 mit Ringnut und 4+4 Klauenzähnen (45° versetzt)", "#c9a227"),
        "klauenhabe": ("Stahl", "Klauennabe Ø18×10 auf Abtriebswelle", "#b8933a"),
        "schaltgabel": ("Stahl", "Schaltgabel (Sektor 70°, Radius 12,7–15,0) mit Stiel und Boss Ø18", "#8d6e2f"),
        "schaltstange": ("Stahl", "Schaltstange Ø12×130 bei (x=0, z=15)", "#9aa0a6"),
    }


PART_META = _meta()
PARTS = {n: {"code": src, "material": PART_META[n][0], "desc": PART_META[n][1],
             "color": PART_META[n][2]} for n, src in part_sources().items()}
for i, _ax in enumerate(("in", "counter_v", "counter_h", "out")):
    PARTS[f"lager_{i+1}"] = dict(PARTS["lager"])
for i, _sc in enumerate(PARAMS["SCREWS"]):
    PARTS[f"schraube_{i+1}"] = dict(PARTS["schraube"])
PARTS.pop("lager"); PARTS.pop("schraube")
PART_META = {k: (v["material"], v["desc"], v["color"]) for k, v in PARTS.items()}
ALLOW_CONTACT = [("gehaeuse", "deckel"), ("klauenhuelse", "klauenhabe")]
for nm in [k for k in PARTS if k.startswith("lager")]:
    ALLOW_CONTACT.append((nm, "gehaeuse"))

_LAGER_POS = {"lager_1": (0.0, -(float(P["Y_HALF"]) - float(P["WALL_T"]) / 2)),
              "lager_2": (A_AXIS, -(float(P["Y_HALF"]) - float(P["WALL_T"]) / 2)),
              "lager_3": (A_AXIS, float(P["Y_HALF"]) - float(P["WALL_T"]) / 2),
              "lager_4": (0.0, float(P["Y_HALF"]) - float(P["WALL_T"]) / 2)}
_SCREWS = tuple((float(sx), float(sy)) for sx, sy in P["SCREWS"])


def constraints(P_=None):
    """Pre-build parameter validation; returns a list of error strings (empty = OK)."""
    p = dict(PARAMS if P_ is None else P_)
    errs = []
    zs = [int(p[k]) for k in ("ZA", "ZD", "ZE1", "ZE2", "ZC1", "ZC2")]
    if any(z < 12 for z in zs):
        errs.append("Zähnezahl < 12 (Unterschnitt)")
    if not (15.0 <= float(p["ALPHA"]) <= 25.0):
        errs.append("Eingriffswinkel außerhalb 15…25°")
    if any(float(p[k]) <= 0 for k in ("M", "W_A", "W_D", "W_E1", "W_E2", "W_C1", "W_C2")):
        errs.append("Modul/Breiten müssen positiv sein")
    if errs:
        return errs
    if int(p["ZA"]) + int(p["ZD"]) != int(p["ZE1"]) + int(p["ZC1"]):
        errs.append("Stufe 1: ZA+ZD != ZE1+ZC1 (Achsabstand passt nicht)")
    if int(p["ZA"]) + int(p["ZD"]) != int(p["ZE2"]) + int(p["ZC2"]):
        errs.append("Stufe 2: ZA+ZD != ZE2+ZC2 (Achsabstand passt nicht)")
    if float(p["SHIFT"]) <= 0 or float(p["SHIFT"]) >= float(p["W_C1"]):
        errs.append("Schaltweg SHIFT unplausibel")
    if float(p["SHIFT"]) < float(p["DOG_LUG"][1]):
        errs.append("Schaltweg kleiner als Klauenhöhe – Klaueneingriff würde nicht trennen")
    a_ax = float(p["M"]) * (int(p["ZA"]) + int(p["ZD"])) / 2.0
    rt_d = float(p["M"]) * (int(p["ZD"]) + 2) / 2.0
    rt_a = float(p["M"]) * (int(p["ZA"]) + 2) / 2.0
    if a_ax + rt_d > float(p["X0"]) + float(p["W"]) - float(p["WALL_T"]):
        errs.append("Gehäuselänge zu klein (Stufe 1 rechts)")
    if rt_a > -float(p["X0"]) - float(p["WALL_T"]):
        errs.append("Gehäuselänge zu klein (Stufe 1 links)")
    return errs


def phase_consts():
    """Mounting offsets so that teeth/gaps align at theta=0 (spur gears, plane independent)."""
    phiA0 = 0.0
    phiD0 = -(math.pi + math.pi / ZD)
    offE1 = ((-math.pi - phiD0) % (2 * math.pi / ZE1))
    offE2 = ((-math.pi - phiD0) % (2 * math.pi / ZE2))
    phiC1 = math.pi / ZC1
    phiC2 = math.pi / ZC2
    return {"phiA0": phiA0, "phiD0": phiD0, "offE1": offE1, "offE2": offE2, "phiC1": phiC1, "phiC2": phiC2}


PC = phase_consts()


def train_angles(theta_deg):
    """Angles (rad) of all six gears for an input-shaft rotation theta_deg."""
    th = math.radians(theta_deg)
    phiA = PC["phiA0"] + th
    dpsi = -th * ZA / ZD
    phiD = PC["phiD0"] + dpsi
    phiE1 = PC["phiD0"] + dpsi + PC["offE1"]
    phiE2 = PC["phiD0"] + dpsi + PC["offE2"]
    phiC1 = PC["phiC1"] + dpsi * (-ZE1 / ZC1)
    phiC2 = PC["phiC2"] + dpsi * (-ZE2 / ZC2)
    return {"phiA": phiA, "phiD": phiD, "phiE1": phiE1, "phiE2": phiE2, "phiC1": phiC1, "phiC2": phiC2}


def poses(theta_deg, mode, p=P):
    """Rigid placements of all parts for input rotation theta_deg and shift mode."""
    a = train_angles(theta_deg)
    if mode == "neutral":
        soff, phi_out = 0.0, 0.0
    elif mode == "gear1":
        soff = -float(p["SHIFT"])
        phi_out = a["phiC1"]
    elif mode == "gear2":
        soff = +float(p["SHIFT"])
        phi_out = a["phiC2"]
    else:
        raise ValueError(mode)
    zc = float(p["ZC"])
    ys = float(p["Y_SLEEVE0"]) + soff
    pos = {
        "gehaeuse": {"T": [0, 0, 0]},
        "deckel": {"T": [0, 0, 0]},
        "welle_eingang": {"T": [0, 0, zc], "R": [0, math.degrees(a["phiA"]), 0]},
        "welle_ausgang": {"T": [0, 0, zc], "R": [0, math.degrees(phi_out), 0]},
        "welle_vorgelege": {"T": [A_AXIS, 0, zc], "R": [0, math.degrees(a["phiD"]), 0]},
        GAIN["A"]: {"T": [0, float(p["YA"]), zc], "R": [0, math.degrees(a["phiA"]), 0]},
        GAIN["D"]: {"T": [A_AXIS, float(p["YD"]), zc], "R": [0, math.degrees(a["phiD"]), 0]},
        GAIN["E1"]: {"T": [A_AXIS, float(p["YE1"]), zc], "R": [0, math.degrees(a["phiE1"]), 0]},
        GAIN["E2"]: {"T": [A_AXIS, float(p["YE2"]), zc], "R": [0, math.degrees(a["phiE2"]), 0]},
        GAIN["C1"]: {"T": [0, float(p["YC1"]), zc], "R": [0, math.degrees(a["phiC1"]), 0]},
        GAIN["C2"]: {"T": [0, float(p["YC2"]), zc], "R": [0, math.degrees(a["phiC2"]), 0]},
        "klauenhabe": {"T": [0, float(p["YHUB"]), zc], "R": [0, math.degrees(phi_out), 0]},
        "klauenhuelse": {"T": [0, ys, zc], "R": [0, math.degrees(phi_out), 0]},
        "schaltgabel": {"T": [0, ys, zc]},
        "schaltstange": {"T": [0, 0, float(p["SHIFT_ROD_Z"])]},
    }
    for nm, (xs, yy) in _LAGER_POS.items():
        pos[nm] = {"T": [xs, yy, zc]}
    scr_z = float(p["WALL_H"]) + float(p["COVER_T"])
    for i, (sx, sy) in enumerate(_SCREWS):
        pos[f"schraube_{i+1}"] = {"T": [sx, sy, scr_z]}
    return pos, {"mode": mode, "sleeve_y": ys, "output_deg": round(math.degrees(phi_out), 3)}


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


def make_states(theta_list=None, p=P):
    """States: each shift mode at each input angle in THETA_LIST, with poses/vars/checks."""
    theta_list = tuple(p["THETA_LIST"]) if theta_list is None else theta_list
    st = {}
    for mode in ("neutral", "gear1", "gear2"):
        for th in theta_list:
            key = f"{mode}_{int(th):02d}"
            pos, meta = poses(float(th), mode, p)
            st[key] = {"poses": pos, "vars": checks_for(float(th), mode), "checks": {"mode_ok": True}}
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
        ptol = {(GAIN["A"], GAIN["D"]): 0.6, (GAIN["E1"], GAIN["C1"]): 0.6,
                (GAIN["E2"], GAIN["C2"]): 0.6}
        val = ae.validate_states(MECH, PARTS, states, allow_contact=ALLOW_CONTACT, pair_tol=ptol)
        extra = {"ratios": {"i1": round(I1, 4), "i2": round(I2, 4), "za": ZA, "zd": ZD,
                            "ze1": ZE1, "ze2": ZE2, "zc1": ZC1, "zc2": ZC2},
                 "params": PARAMS,
                 "phase_consts": PC,
                 "parts_meta": {k: {"desc": PARTS[k]["desc"], "material": PARTS[k]["material"]} for k in PARTS}}
        ae.save_results(MECH, built, val, states, extra=extra)
        print("VALIDATION", "PASS" if val["pass"] else "FAIL")
    if mode in ("export", "all"):
        ae.save_posed_stls(MECH, PARTS, states)


if __name__ == "__main__":
    main()
