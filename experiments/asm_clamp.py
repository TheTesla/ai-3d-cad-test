"""E17-A2 (parametric): Baugruppe Schraubzwinge (F-clamp) — 8 Mechanismusteile + 2 Prüfwerkstücke.

Rahmen: Schiene entlang x (0…BAR_L), y Breite, z hoch; Schienenoberkante z=0; Klemmflächen bei z=FACE_Z.
Öffnung s = Abstand der festen Druckplattenfläche (x=FACE_X) von der beweglichen Druckplatte (x=FACE_X+s).
Grobverstellung: Raststift des Gleitbügels (lokal x=PIN_DX) rastet in Schienenlöcher bei
HOLE_X0+HOLE_PITCH·k → X_slide(k) = HOLE_X0 − PIN_DX + HOLE_PITCH·k.
Feinspannung: Spindel TR PITCH×TR_D2 durch den Bügelboss (28 mm Umschlingung).
Alle Parameter in DEFAULTS/PARAMS; `ASM_CLAMP_PARAMS` (JSON) überschreibt, `ASM_VARIANT_SUFFIX`
trennt Varianten (Run-Verzeichnisse/Ergebnisse); constraints() prüft die Auslegung.
"""
from __future__ import annotations
import json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import assembly_engine as ae

DEFAULTS = dict(
    BAR_L=300.0, BAR_W=25.0, BAR_T=8.0, HOLE_X0=50.0, HOLE_PITCH=20.0, N_HOLES=12, HOLE_R=3.5,
    FIX_L=22.0, FIX_WID=28.0, FIX_H=136.0, FIX_Z0=-16.0,
    RIB_L=18.0, RIB_W=8.0, RIB_H=90.0, RIB_X=4.0, RIB_Y=-4.0, RIB_Z=8.0,
    SLIDE_L=30.0, SLIDE_WID=28.0, SLIDE_H=24.0, SLIDE_Z0=-16.0,
    RISER_L=14.0, RISER_WID=26.0, RISER_H=92.0, RISER_X=16.0, RISER_Y=-13.0, RISER_Z=8.0,
    BOSS_R=14.0, BOSS_L=28.0, BOSS_X=2.0, BOSS_Z=80.0,
    SLOT_DZ=0.15, PIN_HOLE_R=3.1, PIN_HOLE_L=26.5, PIN_DX=8.0, PIN_Z0=-17.0,
    BORE_R=6.15, BORE_L=34.0, BORE_X=-1.0,
    SPINDLE_BALL_R=5.2, SHAFT_R=6.0, SHAFT_L=110.0, SHAFT_X=2.0,
    HEAD_R=10.0, HEAD_L=12.0, HEAD_X=100.0,
    HANDLE_HOLE_R=4.2, HANDLE_HOLE_X=106.0,
    HANDLE_R=4.0, HANDLE_L=110.0, KNOB_R=6.5, KNOB_L=8.0,
    PAD_R=13.0, PAD_T=8.0, PAD_BALL_R=5.4, FIXPAD_R=13.0, FIXPAD_T=6.0,
    ST_PIN_R=3.0, ST_PIN_L=25.0, ST_HEAD_R=6.0, ST_HEAD_L=4.0,
    WS_L=(30.0, 80.0), WS_W=40.0, WS_H=50.0, FACE_Z=80.0,
    PITCH=3.0, TR_D2=10.5, MU=0.12, T_HAND=4.0, CLAMP_FORCE=2000.0, E_STEEL=210000.0,
    ARM_LEVER=80.0, X_SLIDE_0=42.0, MAX_OPEN=200.0,
    STATES=((30.0, 2, "werkstueck_30"), (80.0, 4, "werkstueck_80"), (200.0, 10, None)),
)
PARAMS = dict(DEFAULTS)
if os.environ.get("ASM_CLAMP_PARAMS"):
    PARAMS.update(json.loads(os.environ["ASM_CLAMP_PARAMS"]))
MECH = "clamp" + os.environ.get("ASM_VARIANT_SUFFIX", "")

P = PARAMS
PITCH = float(P["PITCH"])
HOLE_X0, HOLE_PITCH, N_HOLES = float(P["HOLE_X0"]), float(P["HOLE_PITCH"]), int(P["N_HOLES"])


def _f(x):
    return repr(float(x))


def _src_schiene(p=P):
    bl, bw, bt = float(p["BAR_L"]), float(p["BAR_W"]), float(p["BAR_T"])
    h0, hp, nh, hr = float(p["HOLE_X0"]), float(p["HOLE_PITCH"]), int(p["N_HOLES"]), float(p["HOLE_R"])
    return f'''import cadquery as cq
p = cq.Solid.makeBox({_f(bl)}, {_f(bw)}, {_f(bt)}, cq.Vector(0, {_f(-bw/2)}, {_f(-bt)}))
for k in range({nh}):
    p = p.cut(cq.Solid.makeCylinder({_f(hr)}, {_f(bt + 2.0)}, cq.Vector({_f(h0)} + {_f(hp)} * k, 0, {_f(-bt - 1.0)}), cq.Vector(0, 0, 1)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''


def _src_festbuegel(p=P):
    fl, fw, fh, fz = float(p["FIX_L"]), float(p["FIX_WID"]), float(p["FIX_H"]), float(p["FIX_Z0"])
    rl, rw, rh = float(p["RIB_L"]), float(p["RIB_W"]), float(p["RIB_H"])
    rx, ry, rz = float(p["RIB_X"]), float(p["RIB_Y"]), float(p["RIB_Z"])
    return f'''import cadquery as cq
p = cq.Solid.makeBox({_f(fl)}, {_f(fw)}, {_f(fh)}, cq.Vector(0, {_f(-fw/2)}, {_f(fz)}))
rib = cq.Solid.makeBox({_f(rl)}, {_f(rw)}, {_f(rh)}, cq.Vector({_f(rx)}, {_f(ry)}, {_f(rz)}))
p = p.fuse(rib)
p = p.clean()
cq.exporters.export(p, "out.stl")
'''


def _src_gleitbuegel(p=P):
    sl, sw, sh, sz = float(p["SLIDE_L"]), float(p["SLIDE_WID"]), float(p["SLIDE_H"]), float(p["SLIDE_Z0"])
    rl, rw, rh = float(p["RISER_L"]), float(p["RISER_WID"]), float(p["RISER_H"])
    rx, ry, rz = float(p["RISER_X"]), float(p["RISER_Y"]), float(p["RISER_Z"])
    br, bl, bx, bz = float(p["BOSS_R"]), float(p["BOSS_L"]), float(p["BOSS_X"]), float(p["BOSS_Z"])
    bt, bw = float(p["BAR_T"]), float(p["BAR_W"])
    sdz = float(p["SLOT_DZ"])
    phr, phl, pdx, pz0 = float(p["PIN_HOLE_R"]), float(p["PIN_HOLE_L"]), float(p["PIN_DX"]), float(p["PIN_Z0"])
    bor, bol, box = float(p["BORE_R"]), float(p["BORE_L"]), float(p["BORE_X"])
    return f'''import cadquery as cq
p = cq.Solid.makeBox({_f(sl)}, {_f(sw)}, {_f(sh)}, cq.Vector(0, {_f(-sw/2)}, {_f(sz)}))
riser = cq.Solid.makeBox({_f(rl)}, {_f(rw)}, {_f(rh)}, cq.Vector({_f(rx)}, {_f(ry)}, {_f(rz)}))
p = p.fuse(riser)
boss = cq.Solid.makeCylinder({_f(br)}, {_f(bl)}, cq.Vector({_f(bx)}, 0, {_f(bz)}), cq.Vector(1, 0, 0))
p = p.fuse(boss)
p = p.cut(cq.Solid.makeBox({_f(sl + 4.0)}, {_f(bw + 0.5)}, {_f(bt + 0.3)}, cq.Vector({_f((sl - (sl + 4.0)) / 2.0)}, {_f(-(bw + 0.5) / 2.0)}, {_f(-bt - sdz)})))
p = p.cut(cq.Solid.makeCylinder({_f(phr)}, {_f(phl)}, cq.Vector({_f(pdx)}, 0, {_f(pz0)}), cq.Vector(0, 0, 1)))
p = p.cut(cq.Solid.makeCylinder({_f(bor)}, {_f(bol)}, cq.Vector({_f(box)}, 0, {_f(bz)}), cq.Vector(1, 0, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''


def _src_spindel(p=P):
    brt = float(p["SPINDLE_BALL_R"]); sr = float(p["SHAFT_R"]); sl = float(p["SHAFT_L"]); sx = float(p["SHAFT_X"])
    hr = float(p["HEAD_R"]); hl = float(p["HEAD_L"]); hx = float(p["HEAD_X"])
    hhr = float(p["HANDLE_HOLE_R"]); hhx = float(p["HANDLE_HOLE_X"])
    return f'''import cadquery as cq
ball = cq.Solid.makeSphere({_f(brt)}, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), -90, 90, 360)
shaft = cq.Solid.makeCylinder({_f(sr)}, {_f(sl)}, cq.Vector({_f(sx)}, 0, 0), cq.Vector(1, 0, 0))
head = cq.Solid.makeCylinder({_f(hr)}, {_f(hl)}, cq.Vector({_f(hx)}, 0, 0), cq.Vector(1, 0, 0))
p = ball.fuse(shaft).fuse(head)
p = p.cut(cq.Solid.makeCylinder({_f(hhr)}, 24.0, cq.Vector({_f(hhx)}, -12, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''


def _src_handgriff(p=P):
    hr = float(p["HANDLE_R"]); hl = float(p["HANDLE_L"])
    kr = float(p["KNOB_R"]); kl = float(p["KNOB_L"])
    return f'''import cadquery as cq
p = cq.Solid.makeCylinder({_f(hr)}, {_f(hl)}, cq.Vector(0, {_f(-hl/2)}, 0), cq.Vector(0, 1, 0))
for y0 in ({_f(hl/2 - kl)}, {_f(-hl/2)}):
    p = p.fuse(cq.Solid.makeCylinder({_f(kr)}, {_f(kl)}, cq.Vector(0, y0, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''


def _src_druckplatte(p=P):
    pr = float(p["PAD_R"]); pt = float(p["PAD_T"]); br = float(p["PAD_BALL_R"])
    return f'''import cadquery as cq
p = cq.Solid.makeCylinder({_f(pr)}, {_f(pt)}, cq.Vector(0, 0, 0), cq.Vector(1, 0, 0))
p = p.cut(cq.Solid.makeSphere({_f(br)}, cq.Vector({_f(pt)}, 0, 0), cq.Vector(0, 0, 1), -90, 90, 360))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''


def _src_fixpad(p=P):
    return f'''import cadquery as cq
p = cq.Solid.makeCylinder({_f(p["FIXPAD_R"])}, {_f(p["FIXPAD_T"])}, cq.Vector(0, 0, 0), cq.Vector(1, 0, 0))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''


def _src_steckstift(p=P):
    r = float(p["ST_PIN_R"]); l = float(p["ST_PIN_L"]); hr = float(p["ST_HEAD_R"]); hl = float(p["ST_HEAD_L"])
    return f'''import cadquery as cq
p = cq.Solid.makeCylinder({_f(r)}, {_f(l)}, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1))
p = p.fuse(cq.Solid.makeCylinder({_f(hr)}, {_f(hl)}, cq.Vector(0, 0, {_f(l)}), cq.Vector(0, 0, 1)))
p = p.clean()
cq.exporters.export(p, "out.stl")
'''


def _src_ws(p, length):
    ww, wh = float(p["WS_W"]), float(p["WS_H"])
    return f'''import cadquery as cq
p = cq.Solid.makeBox({_f(length)}, {_f(ww)}, {_f(wh)}, cq.Vector(0, {_f(-ww/2)}, {_f(-wh/2)}))
p.clean()
cq.exporters.export(p, "out.stl")
'''


def _meta(p=P):
    bl, bw, bt = float(p["BAR_L"]), float(p["BAR_W"]), float(p["BAR_T"])
    h0, hp, nh, hr = float(p["HOLE_X0"]), float(p["HOLE_PITCH"]), int(p["N_HOLES"]), float(p["HOLE_R"])
    pitch = float(p["PITCH"]); sr2 = float(p["SHAFT_R"]) * 2.0
    ws = p["WS_L"]
    return {
        "schiene": ("Stahl", f"Führungsschiene {bl:g}×{bw:g}×{bt:g} mit {nh} Rastlöchern Ø{2*hr:g} (Teilung {hp:g} mm)", "#8d99ae", True),
        "festbuegel": ("Stahl", "Festbügel 22×28×136 mit Verstärkungsrippe unter dem Arm", "#6c7a8c", True),
        "gleitbuegel": ("Stahl", "Gleitbügel: Hülse 30×28×24 mit Schienenslot, Riser 14×26×92, Spindelboss Ø28×28, Stiftbohrung Ø6,2, Gewindebohrung TR12", "#4f7096", True),
        "spindel": ("Stahl", f"Spindel TR{sr2:g}×{pitch:g}: Kugelkopf Ø10,4, Schaft Ø12×110, Kopf Ø20×12, Handgriffbohrung Ø8,4", "#b0b3b8", True),
        "handgriff": ("Stahl", "Handgriff Ø8×110 mit Endknäufen Ø13", "#9aa0a6", True),
        "druckplatte": ("Stahl", "Druckplatte Ø26×8 mit Kugelpfanne Ø10,8 (Schwenkbacke)", "#7f8c9a", True),
        "backe_fest": ("Stahl", "Feste Druckplatte Ø26×6", "#7f8c9a", True),
        "steckstift": ("Stahl", "Raststift Ø6×25 mit Kopf Ø12×4", "#c9a227", True),
        "werkstueck_30": ("Alu", f"Prüf-Werkstück {ws[0]:g}×{p['WS_W']:g}×{p['WS_H']:g} (Testteil, nicht Teil der Baugruppe)", "#db7f67", False),
        "werkstueck_80": ("Alu", f"Prüf-Werkstück {ws[1]:g}×{p['WS_W']:g}×{p['WS_H']:g} (Testteil, nicht Teil der Baugruppe)", "#db7f67", False),
    }


def part_sources(p=P):
    """Generate the CadQuery sources of all 10 parts (8 mechanism + 2 test workpieces)."""
    src = {
        "schiene": _src_schiene(p),
        "festbuegel": _src_festbuegel(p),
        "gleitbuegel": _src_gleitbuegel(p),
        "spindel": _src_spindel(p),
        "handgriff": _src_handgriff(p),
        "druckplatte": _src_druckplatte(p),
        "backe_fest": _src_fixpad(p),
        "steckstift": _src_steckstift(p),
        "werkstueck_30": _src_ws(p, float(p["WS_L"][0])),
        "werkstueck_80": _src_ws(p, float(p["WS_L"][1])),
    }
    return src


PART_META = _meta()
PARTS = {n: {"code": src, "material": PART_META[n][0], "desc": PART_META[n][1],
             "color": PART_META[n][2]} for n, src in part_sources().items()}
ALLOW_CONTACT = [("schiene", "festbuegel"), ("backe_fest", "festbuegel"),
                 ("werkstueck_30", "backe_fest"), ("werkstueck_30", "druckplatte"),
                 ("werkstueck_80", "backe_fest"), ("werkstueck_80", "druckplatte")]


def constraints(P_=None):
    """Pre-build parameter validation; returns a list of error strings (empty = OK)."""
    p = dict(PARAMS if P_ is None else P_)
    errs = []
    for k in ("BAR_L", "BAR_W", "BAR_T", "HOLE_PITCH", "N_HOLES", "HOLE_R", "FIX_L", "FIX_WID",
              "FIX_H", "SLIDE_L", "BOSS_R", "BOSS_L", "SHAFT_L", "PAD_R", "PAD_T", "PITCH", "TR_D2"):
        if float(p[k]) <= 0:
            errs.append(f"{k} muss positiv sein")
    if errs:
        return errs
    if float(p["HOLE_R"]) * 2 >= float(p["BAR_W"]):
        errs.append("Rastloch-Durchmesser >= Schienenbreite")
    if int(p["N_HOLES"]) < 2:
        errs.append("mindestens 2 Rastlöcher")
    if float(p["HOLE_X0"]) + float(p["HOLE_PITCH"]) * (int(p["N_HOLES"]) - 1) + float(p["HOLE_R"]) >= float(p["BAR_L"]):
        errs.append("Rastlochreihe ragt über die Schiene")
    if float(p["PAD_R"]) <= float(p["PAD_BALL_R"]):
        errs.append("Druckplattenradius <= Kugelpfanne")
    if float(p["BOSS_R"]) <= float(p["BORE_R"]):
        errs.append("Boss-Radius <= Spindelbohrung")
    lead = math.degrees(math.atan(float(p["PITCH"]) / (math.pi * float(p["TR_D2"]))))
    fr = math.degrees(math.atan(float(p["MU"])))
    if lead >= fr:
        errs.append(f"Gewinde nicht selbsthemmend (lead {lead:.2f}° >= friction {fr:.2f}°)")
    for s, k, _ws in p["STATES"]:
        pin_x = x_slide(int(k), p) + float(p["PIN_DX"])
        idx = (pin_x - float(p["HOLE_X0"])) / float(p["HOLE_PITCH"])
        if abs(idx - round(idx)) > 1e-6 or not (0 <= round(idx) < int(p["N_HOLES"])):
            errs.append(f"Raststift nicht im Raster bei s={s}")
        if kinematics(float(s), int(k), p)["thread_engagement_mm"] < 24.0:
            errs.append(f"Gewindeumschlingung < 24 mm bei s={s}")
        if float(s) > float(p["MAX_OPEN"]) + 1e-9:
            errs.append(f"Öffnung s={s} > MAX_OPEN={p['MAX_OPEN']}")
    if float(p["SHAFT_L"]) <= float(p["BOSS_L"]):
        errs.append("Spindelschaft kürzer als der Boss")
    return errs


def x_slide(k, p=P):
    return float(p["X_SLIDE_0"]) + float(p["HOLE_PITCH"]) * k


def poses(s, k, theta_deg, ws=None, p=P):
    """Rigid placements of all mechanism parts (+ optional workpiece) for opening s, hole index k."""
    xs = x_slide(k, p)
    fz = float(p["FACE_Z"])
    face_x = float(p["FIX_L"]) + float(p["FIXPAD_T"])
    spin_off = face_x + float(p["PAD_T"])
    pos = {
        "schiene": {"T": [0, 0, 0]},
        "festbuegel": {"T": [0, 0, 0]},
        "backe_fest": {"T": [float(p["FIX_L"]), 0, fz]},
        "gleitbuegel": {"T": [xs, 0, 0]},
        "spindel": {"T": [spin_off + s, 0, fz], "R": [theta_deg, 0, 0]},
        "handgriff": {"T": [spin_off + s + float(p["HANDLE_HOLE_X"]), 0, fz], "R": [theta_deg, 0, 0]},
        "druckplatte": {"T": [face_x + s, 0, fz]},
        "steckstift": {"T": [xs + float(p["PIN_DX"]), 0, float(p["PIN_Z0"])]},
    }
    if ws:
        pos[ws] = {"T": [face_x, 0, fz]}
    return pos


def kinematics(s, k, p=P):
    """Spindle engagement, hole alignment and extension for opening s with slide hole index k."""
    xs = x_slide(k, p)
    face_x = float(p["FIX_L"]) + float(p["FIXPAD_T"])
    spin_off = face_x + float(p["PAD_T"])
    boss0, boss1 = xs + float(p["BOSS_X"]), xs + float(p["BOSS_X"]) + float(p["BOSS_L"])
    shaft0, shaft1 = s + spin_off + float(p["SHAFT_X"]), s + spin_off + float(p["SHAFT_X"]) + float(p["SHAFT_L"])
    eng = max(0.0, min(shaft1, boss1) - max(shaft0, boss0))
    pin_x = xs + float(p["PIN_DX"])
    hole_idx = (pin_x - float(p["HOLE_X0"])) / float(p["HOLE_PITCH"])
    nh = int(p["N_HOLES"])
    aligned = abs(hole_idx - round(hole_idx)) < 1e-6 and 0 <= round(hole_idx) < nh
    return {"opening_mm": s, "slide_x_mm": xs, "pin_x_mm": pin_x, "pin_hole_index": int(round(hole_idx)),
            "pin_aligned": bool(aligned), "thread_engagement_mm": round(eng, 2),
            "spindle_angle_deg": 360.0 * s / float(p["PITCH"]),
            "extended_mm": round(max(0.0, s - (xs - spin_off)), 1),
            "mesh_ok": bool(eng >= 24.0 and aligned)}


def mechanics(p=P):
    """Stress/deflection and screw estimates ([ANNAHME] for F, mu, S235, E)."""
    F = float(p["CLAMP_FORCE"])
    A_bar = float(p["BAR_W"]) * float(p["BAR_T"])
    sigma_bar = F / A_bar
    W_arm = float(p["FIX_WID"]) * float(p["FIX_L"]) ** 2 / 6.0
    sigma_arm = F * float(p["ARM_LEVER"]) / W_arm
    I_arm = float(p["FIX_WID"]) * float(p["FIX_L"]) ** 3 / 12.0
    f_arm = F * float(p["ARM_LEVER"]) ** 3 / (3 * float(p["E_STEEL"]) * I_arm)
    lead = math.degrees(math.atan(float(p["PITCH"]) / (math.pi * float(p["TR_D2"]))))
    fr = math.degrees(math.atan(float(p["MU"])))
    eta = math.tan(math.radians(lead)) / math.tan(math.radians(lead + fr))
    F_screw = 2 * math.pi * float(p["T_HAND"]) * eta / (float(p["PITCH"]) * 1e-3)
    return {"clamp_force_N": F, "bar_tension_MPa": round(sigma_bar, 1),
            "arm_bending_MPa": round(sigma_arm, 1), "arm_deflection_mm": round(f_arm, 3),
            "yield_S235_MPa": 235, "thread_lead_angle_deg": round(lead, 2),
            "friction_angle_deg": round(fr, 2), "self_locking": bool(lead < fr),
            "efficiency_eta": round(eta, 3), "screw_force_N_at_4Nm": round(F_screw, 0),
            "assumption": "F=2000 N, mu=0.12, S235, E=210 GPa [ANNAHME]"}


def make_states(p=P):
    """States: clamping a 30 mm and an 80 mm workpiece, and maximum opening."""
    st = {}
    names = ("werkstueck_30mm", "werkstueck_80mm", "max_open_200mm")
    for name, (s, k, ws) in zip(names, p["STATES"]):
        s, k = float(s), int(k)
        kk = kinematics(s, k, p)
        th = kk["spindle_angle_deg"]
        st[name] = {"poses": poses(s, k, th, ws, p), "vars": kk,
                    "checks": {"pin_aligned": kk["pin_aligned"],
                               "thread_eng_ge_24mm": kk["thread_engagement_mm"] >= 24.0}}
    return st


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    errs = constraints()
    if errs:
        print("CONSTRAINTS FAIL:", "; ".join(errs))
        sys.exit(2)
    parts_mech = {n: v for n, v in PARTS.items() if PART_META[n][3]}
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
        specs = [(float(s), int(k)) for s, k, _ in PARAMS["STATES"]]
        extra = {"mechanics": mechanics(), "params": PARAMS,
                 "kinematics": [kinematics(s, k) for s, k in specs],
                 "bom_parts": [n for n in parts_mech],
                 "parts_meta": {k: {"desc": PART_META[k][1], "material": PART_META[k][0]} for k in parts_all}}
        ae.save_results(MECH, built, val, states, extra=extra)
        print("VALIDATION", "PASS" if val["pass"] and all(all(v["checks"].values()) for v in val["states"].values()) else "FAIL")
        print(json.dumps(mechanics(), ensure_ascii=False))
    if mode in ("export", "all"):
        ae.save_posed_stls(MECH, parts_all, states)


if __name__ == "__main__":
    main()
