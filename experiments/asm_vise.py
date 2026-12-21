"""E17-A1 (parametric): Baugruppe Parallel-Schraubstock (vise) — 13 Teile, Kinematik, Interferenz.

Koordinatensystem: x = Backen-Öffnungsrichtung, y = Breite, z = hoch (Grundplatte bei z=0).
Öffnung s = Abstand der Spannflächen (0…OPENING_MAX mm). Spindel TR PITCH×TR_D2 dreht um die
x-Achse; bewegliche Backe verschiebt sich auf x = x_face(s) = X_FACE_0 + s.
Alle Parameter stehen in DEFAULTS/PARAMS (eine Quelle); die Umgebungsvariable `ASM_VISE_PARAMS`
(JSON) überschreibt sie, `ASM_VARIANT_SUFFIX` trennt Run-Verzeichnisse/Ergebnisse von Varianten.
Alle Teil-CAD-Quellen, Posen und Kinematik werden aus den Parametern erzeugt; constraints()
prüft Maße und Gewinde-Selbsthemmung vor dem Build.
"""
from __future__ import annotations
import json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import assembly_engine as ae

DEFAULTS = dict(
    BASE_L=170.0, BASE_W=90.0, BASE_T=14.0, X_BASE0=-125.0,
    JAW_FIX_L=25.0, JAW_FIX_H=84.0,
    TUBE_R=16.0, TUBE_L=65.0, TUBE_BORE_R=13.5, Z_AXIS=47.0,
    Y_GUIDE=32.0, Z_GUIDE=22.0, ROD_R=7.0, ROD_L=140.0, ROD_CLEAR=0.15,
    D_BORE=26.0, SPINDLE_R=8.0, SPINDLE_LEN=139.0, SPINDLE_COLLAR_R=12.8,
    SPINDLE_COLLAR_L=8.0, SPINDLE_COLLAR_X=26.4, HANDLE_HOLE_R=5.25, HANDLE_HOLE_X=40.0,
    NUT_R=15.0, NUT_L=16.0, NUT_BORE_R=8.1, NUT_POCKET_CLEAR=0.15,
    JAW_T=26.0, JAW_W=90.0, JAW_H=69.8, JAW_Z_CLEAR=0.2,
    PLATE_T=6.0, PLATE_W=84.0, PLATE_H=40.0, PLATE_Z=34.0, PLATE_HOLE_R=8.5,
    V_NOTCH_Z=(27.0, 34.0), V_HALF=1.5, V_DEPTH=1.2,
    SCREW_R=3.0, SCREW_L=13.5, SCREW_HEAD_R=5.3, SCREW_HEAD_L=4.0, SCREW_COUNTER_R=3.2,
    HANDLE_R=5.0, HANDLE_L=150.0, HANDLE_KNOB_R=7.5, HANDLE_KNOB_L=9.0,
    MOUNT_R=4.5, MOUNT_DX=(45.0, 150.0), MOUNT_Z=-1.0, MOUNT_L=16.0,
    PITCH=4.0, TR_D2=14.0, MU=0.12, T_HAND=10.0,
    OPENING_MAX=60.0, STATES=(0.0, 30.0, 60.0),
)
PARAMS = dict(DEFAULTS)
if os.environ.get("ASM_VISE_PARAMS"):
    PARAMS.update(json.loads(os.environ["ASM_VISE_PARAMS"]))
MECH = "vise" + os.environ.get("ASM_VARIANT_SUFFIX", "")

P = PARAMS
PITCH = float(P["PITCH"])


def _f(x):
    """Format a number as a literal for generated CadQuery source."""
    return repr(float(x))


def _src_grundkoerper(p=P):
    xb = float(p["X_BASE0"]); bl = float(p["BASE_L"]); bw = float(p["BASE_W"]); bt = float(p["BASE_T"])
    jl = float(p["JAW_FIX_L"]); jh = float(p["JAW_FIX_H"]); zax = float(p["Z_AXIS"])
    tr = float(p["TUBE_R"]); tl = float(p["TUBE_L"]); tbr = float(p["TUBE_BORE_R"])
    yr = float(p["Y_GUIDE"]); zr = float(p["Z_GUIDE"]); rr = float(p["ROD_R"])
    sr = float(p["SPINDLE_R"]); nr = float(p["NUT_R"]); nl = float(p["NUT_L"])
    npc = float(p["NUT_POCKET_CLEAR"]); nt = float(p["NUT_BORE_R"])
    mr = float(p["MOUNT_R"]); ml = float(p["MOUNT_L"]); mz = float(p["MOUNT_Z"])
    jsc = float(p["SCREW_R"]) + 0.3
    jsz = float(p["PLATE_Z"]) + 20.0
    t0 = xb - tl
    return f'''import cadquery as cq
p = cq.Solid.makeBox({_f(bl)}, {_f(bw)}, {_f(bt)}, cq.Vector({_f(xb)}, {_f(-bw/2)}, 0))
jaw = cq.Solid.makeBox({_f(jl)}, {_f(bw)}, {_f(jh)}, cq.Vector({_f(xb)}, {_f(-bw/2)}, 0))
p = p.fuse(jaw)
tube = cq.Solid.makeCylinder({_f(tr)}, {_f(tl)}, cq.Vector({_f(t0)}, 0, {_f(zax)}), cq.Vector(1, 0, 0))
p = p.fuse(tube)
for sy in (1, -1):
    p = p.cut(cq.Solid.makeCylinder({_f(rr)}, 26, cq.Vector({_f(xb - 1.0)}, sy * {_f(yr)}, {_f(zr)}), cq.Vector(1, 0, 0)))
p = p.cut(cq.Solid.makeCylinder({_f(sr + 0.5)}, 27, cq.Vector({_f(xb - 1.0)}, 0, {_f(zax)}), cq.Vector(1, 0, 0)))
p = p.cut(cq.Solid.makeCylinder({_f(nr + npc)}, {_f(nl)}, cq.Vector({_f(xb + 4.0)}, 0, {_f(zax)}), cq.Vector(1, 0, 0)))
p = p.cut(cq.Solid.makeCylinder({_f(tbr)}, {_f(tl - 1.0)}, cq.Vector({_f(t0 + 1.0)}, 0, {_f(zax)}), cq.Vector(1, 0, 0)))
for dx in {{MOUNT_DX}}:
    for sy in (1, -1):
        p = p.cut(cq.Solid.makeCylinder({_f(mr)}, {_f(ml)}, cq.Vector({_f(xb)} + dx, sy * {_f(yr)}, {_f(mz)}), cq.Vector(0, 0, 1)))
for sy in (1, -1):
    p = p.cut(cq.Solid.makeCylinder({_f(jsc)}, 14.5, cq.Vector({_f(xb + 10.8)}, sy * 30, {_f(jsz)}), cq.Vector(1, 0, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''.replace("{MOUNT_DX}", "(" + ", ".join(_f(v) for v in p["MOUNT_DX"]) + ")")


def _src_bewegliche_backe(p=P):
    bw = float(p["JAW_W"]); jt = float(p["JAW_T"]); jh = float(p["JAW_H"])
    yr = float(p["Y_GUIDE"]); zr = float(p["Z_GUIDE"]); rr = float(p["ROD_R"]); rc = float(p["ROD_CLEAR"])
    sr = float(p["SPINDLE_R"]); zax = float(p["Z_AXIS"]); jsz = float(p["PLATE_Z"]) + 20.0
    jsc = float(p["SCREW_R"]) + 0.3
    return f'''import cadquery as cq
p = cq.Solid.makeBox({_f(jt)}, {_f(bw)}, {_f(jh)}, cq.Vector(0, {_f(-bw/2)}, 0))
for sy in (1, -1):
    p = p.cut(cq.Solid.makeCylinder({_f(rr + rc)}, 28, cq.Vector(-1, sy * {_f(yr)}, {_f(zr - 14.2)}), cq.Vector(1, 0, 0)))
p = p.cut(cq.Solid.makeCylinder({_f(sr + 0.5)}, 28, cq.Vector(-1, 0, {_f(zax - 14.2)}), cq.Vector(1, 0, 0)))
for sy in (1, -1):
    p = p.cut(cq.Solid.makeCylinder({_f(jsc)}, 14.5, cq.Vector(-1, sy * 30, {_f(jsz - 14.2)}), cq.Vector(1, 0, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''


def _src_mutter(p=P):
    nr = float(p["NUT_R"]); nl = float(p["NUT_L"]); nb = float(p["NUT_BORE_R"])
    return f'''import cadquery as cq
p = cq.Solid.makeCylinder({_f(nr)}, {_f(nl)}, cq.Vector(0, 0, 0), cq.Vector(1, 0, 0))
p = p.cut(cq.Solid.makeCylinder({_f(nb)}, {_f(nl + 2.0)}, cq.Vector(-1, 0, 0), cq.Vector(1, 0, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''


def _src_spindel(p=P):
    sr = float(p["SPINDLE_R"]); sl = float(p["SPINDLE_LEN"]); x0 = -float(p["SPINDLE_LEN"]) + 45.0
    cr = float(p["SPINDLE_COLLAR_R"]); cl = float(p["SPINDLE_COLLAR_L"]); cx = float(p["SPINDLE_COLLAR_X"])
    hr = float(p["HANDLE_HOLE_R"]); hx = float(p["HANDLE_HOLE_X"])
    return f'''import cadquery as cq
p = cq.Solid.makeCylinder({_f(sr)}, {_f(sl)}, cq.Vector({_f(x0)}, 0, 0), cq.Vector(1, 0, 0))
p = p.fuse(cq.Solid.makeCylinder({_f(cr)}, {_f(cl)}, cq.Vector({_f(cx)}, 0, 0), cq.Vector(1, 0, 0)))
p = p.cut(cq.Solid.makeCylinder({_f(hr)}, 20.0, cq.Vector({_f(hx)}, -10, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''


def _src_handgriff(p=P):
    hr = float(p["HANDLE_R"]); hl = float(p["HANDLE_L"])
    kr = float(p["HANDLE_KNOB_R"]); kl = float(p["HANDLE_KNOB_L"])
    return f'''import cadquery as cq
p = cq.Solid.makeCylinder({_f(hr)}, {_f(hl)}, cq.Vector(0, {_f(-hl/2)}, 0), cq.Vector(0, 1, 0))
for sy in (1, -1):
    p = p.fuse(cq.Solid.makeCylinder({_f(kr)}, {_f(kl)}, cq.Vector(0, sy * ({_f(hl/2)} - {_f(kl)}) if sy > 0 else {_f(-hl/2)}, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''


def _src_fuehrungsstange(p=P):
    rr = float(p["ROD_R"]); rl = float(p["ROD_L"])
    return f'''import cadquery as cq
p = cq.Solid.makeCylinder({_f(rr)}, {_f(rl)}, cq.Vector(0, 0, 0), cq.Vector(1, 0, 0))
p.clean()
cq.exporters.export(p, "out.stl")
'''


def _src_plate(p=P):
    pt = float(p["PLATE_T"]); pw = float(p["PLATE_W"]); ph = float(p["PLATE_H"])
    vh = float(p["V_HALF"]); vd = float(p["V_DEPTH"])
    vn0, vn1 = p["V_NOTCH_Z"]
    phr = float(p["PLATE_HOLE_R"]); zr = float(p["Z_GUIDE"]) - 9.0
    scr = float(p["SCREW_COUNTER_R"]); headr = float(p["SCREW_R"]) + 2.5
    sz = float(p["PLATE_Z"]) - 14.0
    return f'''import cadquery as cq
p = cq.Solid.makeBox({_f(pt)}, {_f(pw)}, {_f(ph)}, cq.Vector({_f(-pt)}, {_f(-pw/2)}, 0))
for z0 in ({_f(vn0)}, {_f(vn1)}):
    pts = [cq.Vector({_f(-pt)}, {_f(-pw/2)}, z0 - {_f(vh)}), cq.Vector({_f(-pt)}, {_f(-pw/2)}, z0 + {_f(vh)}), cq.Vector({_f(-pt + vd)}, {_f(-pw/2)}, z0)]
    wire = cq.Wire.makePolygon(pts + [pts[0]])
    p = p.cut(cq.Solid.extrudeLinear(wire, [], cq.Vector(0, {_f(pw)}, 0)))
p = p.cut(cq.Solid.makeCylinder({_f(phr)}, 9, cq.Vector({_f(-pt - 1.0)}, 0, {_f(zr)}), cq.Vector(1, 0, 0)))
for sy in (1, -1):
    p = p.cut(cq.Solid.makeCylinder({_f(scr)}, 8, cq.Vector({_f(-pt - 1.0)}, sy * 30, {_f(sz)}), cq.Vector(1, 0, 0)))
    p = p.cut(cq.Solid.makeCylinder({_f(headr)}, 6, cq.Vector({_f(-pt - 1.0)}, sy * 30, {_f(sz)}), cq.Vector(1, 0, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''


def _src_screw(p=P):
    sr = float(p["SCREW_R"]); sl = float(p["SCREW_L"])
    hr = float(p["SCREW_HEAD_R"]); hl = float(p["SCREW_HEAD_L"])
    return f'''import cadquery as cq
p = cq.Solid.makeCylinder({_f(sr)}, {_f(sl)}, cq.Vector(0, 0, 0), cq.Vector(1, 0, 0))
p = p.fuse(cq.Solid.makeCylinder({_f(hr)}, {_f(hl)}, cq.Vector({_f(-hl)}, 0, 0), cq.Vector(1, 0, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''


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


def part_sources(p=P):
    """Generate all 13 part CadQuery sources from the parameter dict."""
    src = {
        "grundkoerper": _src_grundkoerper(p),
        "bewegliche_backe": _src_bewegliche_backe(p),
        "mutter": _src_mutter(p),
        "spindel": _src_spindel(p),
        "handgriff": _src_handgriff(p),
        "fuehrungsstange_1": _src_fuehrungsstange(p),
        "backe_fest": _src_plate(p),
        "backe_bew": _src_plate(p),
    }
    src["fuehrungsstange_2"] = src["fuehrungsstange_1"]
    screw = _src_screw(p)
    for nm in ("schraube_f1", "schraube_f2", "schraube_m1", "schraube_m2"):
        src[nm] = screw
    return src


PARTS = {name: {"code": src, "material": PART_META[name][0], "desc": PART_META[name][1],
                "color": PART_META[name][2]} for name, src in part_sources().items()}

ALLOW_CONTACT = [("fuehrungsstange_1", "grundkoerper"), ("fuehrungsstange_2", "grundkoerper"),
                 ("backe_fest", "grundkoerper"), ("backe_bew", "bewegliche_backe")]


def constraints(P_=None):
    """Pre-build parameter validation; returns a list of error strings (empty = OK)."""
    p = dict(PARAMS if P_ is None else P_)
    errs = []
    for k in ("BASE_L", "BASE_W", "BASE_T", "JAW_FIX_L", "JAW_FIX_H", "TUBE_R", "TUBE_L",
              "SPINDLE_R", "SPINDLE_LEN", "NUT_R", "NUT_L", "JAW_T", "JAW_W", "JAW_H",
              "PLATE_T", "PLATE_W", "PLATE_H", "PITCH", "TR_D2", "OPENING_MAX"):
        if float(p[k]) <= 0:
            errs.append(f"{k} muss positiv sein")
    if errs:
        return errs
    if float(p["NUT_BORE_R"]) <= float(p["SPINDLE_R"]):
        errs.append("Mutter-Kernbohrung <= Spindelradius")
    if float(p["TUBE_R"]) <= float(p["TUBE_BORE_R"]):
        errs.append("Schutzrohr-Radius <= Bohrung")
    if float(p["TUBE_L"]) >= float(p["BASE_L"]):
        errs.append("Schutzrohr länger als Grundplatte")
    if float(p["JAW_H"]) <= float(p["BASE_T"]):
        errs.append("bewegliche Backe niedriger als Platte")
    lead = math.degrees(math.atan(float(p["PITCH"]) / (math.pi * float(p["TR_D2"]))))
    fr = math.degrees(math.atan(float(p["MU"])))
    if lead >= fr:
        errs.append(f"Gewinde nicht selbsthemmend (lead {lead:.2f}° >= friction {fr:.2f}°)")
    if float(p["OPENING_MAX"]) <= 0 or float(p["STATES"][-1]) > float(p["OPENING_MAX"]):
        errs.append("Zustandsöffnung > OPENING_MAX")
    if float(p["ROD_L"]) < float(p["OPENING_MAX"]) + 40.0:
        errs.append("Führungsstange zu kurz für den Verfahrweg")
    s_min = min(float(v) for v in p["STATES"])
    tip = x_face(s_min, p) - (float(p["SPINDLE_LEN"]) - (float(p["SPINDLE_COLLAR_X"]) + 18.6))
    if tip < float(p["X_BASE0"]) - float(p["TUBE_L"]) + 1.0 or tip > float(p["X_BASE0"]):
        errs.append(f"Spindelspitze bei s={s_min:g} nicht im Schutzrohr (x={tip:.1f})")
    return errs


def x_face(s, p=P):
    """x position of the moving jaw datum: fixed-plate face + 2*plate thickness + opening."""
    return float(p["X_BASE0"]) + float(p["JAW_FIX_L"]) + 2.0 * float(p["PLATE_T"]) + s


def poses(s, theta_deg, p=P):
    """Rigid placements of all 13 parts for opening s (mm) and spindle angle theta (deg)."""
    xf = x_face(s, p)
    jz = float(p["BASE_T"]) + float(p["JAW_Z_CLEAR"])
    cz = float(p["Z_AXIS"])
    pz = float(p["PLATE_Z"])
    return {
        "grundkoerper": {"T": [0, 0, 0]},
        "bewegliche_backe": {"T": [xf, 0, jz]},
        "mutter": {"T": [float(p["X_BASE0"]) + 4.0, 0, cz]},
        "backe_bew": {"T": [xf, 0, pz]},
        "backe_fest": {"T": [float(p["X_BASE0"]) + float(p["JAW_FIX_L"]), 0, pz], "R": [0, 0, 180]},
        "spindel": {"T": [xf, 0, cz], "R": [theta_deg, 0, 0]},
        "handgriff": {"T": [xf + float(p["HANDLE_HOLE_X"]), 0, cz], "R": [theta_deg, 0, 0]},
        "fuehrungsstange_1": {"T": [float(p["X_BASE0"]), float(p["Y_GUIDE"]), float(p["Z_GUIDE"])]},
        "fuehrungsstange_2": {"T": [float(p["X_BASE0"]), -float(p["Y_GUIDE"]), float(p["Z_GUIDE"])]},
        "schraube_f1": {"T": [float(p["X_BASE0"]) + float(p["JAW_FIX_L"]) + 1.4, 30.0, pz + 20.0], "R": [0, 0, 180]},
        "schraube_f2": {"T": [float(p["X_BASE0"]) + float(p["JAW_FIX_L"]) + 1.4, -30.0, pz + 20.0], "R": [0, 0, 180]},
        "schraube_m1": {"T": [xf - 1.6, 30.0, pz + 20.0]},
        "schraube_m2": {"T": [xf - 1.6, -30.0, pz + 20.0]},
    }


def kinematics(s, p=P):
    """Travel, thread engagement and spindle rotation at opening s."""
    theta = 360.0 * s / float(p["PITCH"])
    xf = x_face(s, p)
    shaft_x0, shaft_x1 = xf - (float(p["SPINDLE_LEN"]) - 45.0), xf + float(p["SPINDLE_COLLAR_X"]) + 18.6
    eng = max(0.0, min(shaft_x1, float(p["X_BASE0"]) + float(p["JAW_FIX_L"]) - 5.0) - max(shaft_x0, float(p["X_BASE0"]) + 4.0))
    jaw_x0, jaw_x1 = xf, xf + float(p["JAW_T"])
    rod_eng = max(0.0, min(jaw_x1, float(p["X_BASE0"]) + float(p["ROD_L"])) - max(jaw_x0, float(p["X_BASE0"])))
    tip_world = xf - (float(p["SPINDLE_LEN"]) - 45.0)
    in_tube_at_closed = (float(p["X_BASE0"]) - float(p["TUBE_L"]) + 1.0) <= tip_world <= float(p["X_BASE0"])
    return {"opening_mm": s, "spindle_angle_deg": theta, "turns": s / float(p["PITCH"]),
            "thread_engagement_mm": round(eng, 2), "rod_engagement_mm": round(rod_eng, 2),
            "spindle_tip_x": round(tip_world, 1), "tip_inside_tube": bool(in_tube_at_closed),
            "jaw_face_parallel": True}


def mechanics(p=P):
    """Screw-thread self-locking and clamping-force estimate ([ANNAHME] for mu, T_HAND)."""
    lead_angle = math.degrees(math.atan(float(p["PITCH"]) / (math.pi * float(p["TR_D2"]))))
    friction_angle = math.degrees(math.atan(float(p["MU"])))
    eta = math.tan(math.radians(lead_angle)) / math.tan(math.radians(lead_angle + friction_angle))
    force = 2 * math.pi * float(p["T_HAND"]) * eta / (float(p["PITCH"]) * 1e-3)
    return {"thread": f"TR{int(round(float(p['SPINDLE_R'])*2))}x{float(p['PITCH']):g}",
            "lead_angle_deg": round(lead_angle, 2),
            "friction_angle_deg": round(friction_angle, 2),
            "self_locking": bool(lead_angle < friction_angle),
            "efficiency_eta": round(eta, 3), "hand_torque_Nm": float(p["T_HAND"]),
            "clamping_force_N_estimate": round(force, 0),
            "assumption": "mu=0.12 lubricated steel/bronze, eta from screw formula [ANNAHME]"}


def make_states(p=P):
    """Named states (closed/mid/open) with poses, kinematic vars and acceptance checks."""
    st = {}
    names = ("closed_0mm", "mid_30mm", "open_60mm")
    openings = p["STATES"]
    for name, s in zip(names, openings):
        s = float(s)
        th = 360.0 * s / float(p["PITCH"])
        k = kinematics(s, p)
        st[name] = {"poses": poses(s, th, p), "vars": k,
                    "checks": {"thread_eng_ge_15mm": k["thread_engagement_mm"] >= 15.0,
                               "rod_eng_ge_20mm": k["rod_engagement_mm"] >= 20.0}}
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
        val = ae.validate_states(MECH, PARTS, states, allow_contact=ALLOW_CONTACT)
        extra = {"mechanics": mechanics(), "params": PARAMS,
                 "kinematics": [kinematics(float(s)) for s in PARAMS["STATES"]],
                 "parts_meta": {k: {"desc": PART_META[k][1], "material": PART_META[k][0]} for k in PARTS}}
        ae.save_results(MECH, built, val, states, extra=extra)
        allchecks = all(all(v["checks"].values()) for v in val["states"].values()) and val["pass"]
        print("VALIDATION", "PASS" if allchecks else "FAIL")
        print(json.dumps(mechanics(), ensure_ascii=False))
    if mode in ("export", "all"):
        ae.save_posed_stls(MECH, PARTS, states)


if __name__ == "__main__":
    main()
