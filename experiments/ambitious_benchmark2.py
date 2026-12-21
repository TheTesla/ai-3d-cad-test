"""E16 part 2: Kreiselpumpe-Laufrad (D5) and Filtereinsatz (D6) in all 7 CAD tools.

D5 Pumpe: back disc r35 h4, hub r10 h18, bore r5, 6 radial vanes 28x3x11 (z3..14),
           6 balance holes r2.2 at radius27 angles 30+60k.
D6 Filter: inner tube r12/r10 h40, 24 pleat plates radial 15x1.4 h40 (from r11 to r26),
           top/bottom caps r28 thick 4 (z0..4 and z36..40) with bore r10.
Volumes use reference constants (set after first CadQuery run).
"""
from __future__ import annotations
import json, math, os, shutil, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import complex_benchmark as cb
from oom_guard import run_guarded

TOOLS = cb.TOOLS
RUN_DIR = os.path.join(ROOT, "experiments", "ambitious_runs")
RES = os.path.join(ROOT, "experiments", "results", "ambitious_benchmark2.json")

PUMP = dict(R=35, T=4, HUB_R=10, H=18, BORE_R=5, VX0=6, VX1=34, VW=3, VZ0=3, VZ1=14,
            NHOLE=6, HOLE_R=2.2, HOLE_RAD=27)
FILT = dict(R_OUT=28, CAP_T=4, H=40, TUBE_R=12, TUBE_IR=10, N_PLEAT=24,
            PL_X0=11, PL_X1=26, PL_W=1.4)

PARTS = {
    "D5_pumpe": {
        "title": "D5 Kreiselpumpe — Laufrad (Fluidtechnik)", "short": "D5 Laufrad",
        "discipline": "Strömungsmaschinen / Rotor",
        "desc": "Halb-offenes Pumpenlaufrad: Rückenscheibe Ø70×4, Nabe Ø20×18, Bohrung Ø10, 6 radiale Schaufeln 28×3×11, 6 Ausgleichsbohrungen Ø4,4",
        "base": PUMP, "variant": dict(PUMP, VX1=30),  # kürzere Schaufeln 34->30
        "bbox": [70, 70, 18], "bbox_variant": [70, 70, 18],
        "vol": 22338.1, "vol_variant": 21618.1, "res": 0.5, "vol_tol": 0.05,
        "probes": [
            {"p": [30, 0, 2], "want": "solid", "note": "Rückenscheibe"},
            {"p": [-10, 0, 12], "want": "solid", "note": "Nabe"},
            {"p": [20, 0, 8], "want": "solid", "note": "Schaufel 0°"},
            {"p": [10, 17.32, 8], "want": "solid", "note": "Schaufel 60°"},
            {"p": [0, 0, 8], "want": "void", "note": "Bohrung"},
            {"p": [17.32, 10, 8], "want": "void", "note": "zwischen Schaufeln"},
            {"p": [23.38, 13.5, 2], "want": "void", "note": "Ausgleichsbohrung"},
            {"p": [0, 0, 20], "want": "void", "note": "über Nabe"},
            {"p": [40, 0, 8], "want": "void", "note": "außen"},
            {"p": [0, 0, -2], "want": "void", "note": "unten"},
        ],
    },
    "D6_filter": {
        "title": "D6 Filtereinsatz — Faltenfilter (Verfahrenstechnik)", "short": "D6 Filter",
        "discipline": "Verfahrenstechnik / Filtration",
        "desc": "Faltenfilter: Innenrohr Ø24/Ø20×40, 24 radiale Faltenplatten 15×1,4×40, Endkappen Ø56×4 mit Bohrung Ø20",
        "base": FILT, "variant": dict(FILT, H=50),  # höherer Filter 40->50
        "bbox": [56, 56, 40], "bbox_variant": [56, 56, 50],
        "vol": 36672.6, "vol_variant": 42761.4, "res": 0.4, "vol_tol": 0.08,
        "probes": [
            {"p": [20, 0, 2], "want": "solid", "note": "Bodenkappe"},
            {"p": [0, 20, 38], "want": "solid", "note": "Deckelkappe"},
            {"p": [0, 11, 20], "want": "solid", "note": "Innenrohr"},
            {"p": [20, 0, 20], "want": "solid", "note": "Falte 0°"},
            {"p": [19.32, 5.18, 20], "want": "solid", "note": "Falte 15°"},
            {"p": [0, 0, 20], "want": "void", "note": "Innenbohrung"},
            {"p": [19.83, 2.61, 20], "want": "void", "note": "zwischen Falten"},
            {"p": [18.56, 2.44, 20], "want": "void", "note": "Lücke bei 7,5°"},
            {"p": [30, 0, 20], "want": "void", "note": "außen"},
            {"p": [0, 0, 42], "want": "void", "note": "oben"},
            {"p": [0, 0, -2], "want": "void", "note": "unten"},
        ],
    },
}


def code_pump(tool, p, res):
    R, T, HUB_R, H, BORE_R = p["R"], p["T"], p["HUB_R"], p["H"], p["BORE_R"]
    VX0, VX1, VW, VZ0, VZ1 = p["VX0"], p["VX1"], p["VW"], p["VZ0"], p["VZ1"]
    NH, HR, HRAD = p["NHOLE"], p["HOLE_R"], p["HOLE_RAD"]
    L = VX1 - VX0
    if tool == "openscad":
        return "part.scad", f"""$fn=64;
difference() {{
  union() {{
    cylinder(h={T}, r={R});
    cylinder(h={H}, r={HUB_R});
    for (k=[0:5]) rotate([0,0,k*60]) translate([{VX0}, -{VW}/2, {VZ0}]) cube([{L}, {VW}, {VZ1-VZ0}]);
  }}
  translate([0,0,-1]) cylinder(h={H}+2, r={BORE_R});
  for (k=[0:{NH}-1]) translate([{HRAD}*cos(30+k*360/{NH}), {HRAD}*sin(30+k*360/{NH}), -1]) cylinder(h={T}+2, r={HR});
}}
"""
    if tool == "cadquery":
        return "part.py", f"""import cadquery as cq, math
part = cq.Solid.makeCylinder({R},{T},cq.Vector(0,0,0),cq.Vector(0,0,1))
part = part.fuse(cq.Solid.makeCylinder({HUB_R},{H},cq.Vector(0,0,0),cq.Vector(0,0,1)))
for k in range(6):
    b = cq.Solid.makeBox({L},{VW},{VZ1-VZ0},cq.Vector({VX0},-{VW}/2,{VZ0})).rotate(cq.Vector(0,0,0),cq.Vector(0,0,1),k*60)
    part = part.fuse(b)
part = part.cut(cq.Solid.makeCylinder({BORE_R},{H}+2,cq.Vector(0,0,-1),cq.Vector(0,0,1)))
for k in range({NH}):
    a = math.radians(30+k*360.0/{NH})
    part = part.cut(cq.Solid.makeCylinder({HR},{T}+2,cq.Vector({HRAD}*math.cos(a),{HRAD}*math.sin(a),-1),cq.Vector(0,0,1)))
part = part.clean()
cq.exporters.export(part,"out.stl")
"""
    if tool == "build123d":
        return "part.py", f"""from build123d import *
import math
part = Cylinder({R},{T},align=(Align.CENTER,Align.CENTER,Align.MIN))
part += Cylinder({HUB_R},{H},align=(Align.CENTER,Align.CENTER,Align.MIN))
for k in range(6):
    b = Pos({VX0},0,{VZ0}) * Box({L},{VW},{VZ1-VZ0},align=(Align.MIN,Align.CENTER,Align.MIN))
    part += Rot(0,0,k*60) * b
part -= Pos(0,0,-1) * Cylinder({BORE_R},{H}+2,align=(Align.CENTER,Align.CENTER,Align.MIN))
for k in range({NH}):
    a = math.radians(30+k*360.0/{NH})
    part -= Pos({HRAD}*math.cos(a),{HRAD}*math.sin(a),-1) * Cylinder({HR},{T}+2,align=(Align.CENTER,Align.CENTER,Align.MIN))
part = part.clean()
export_stl(part,"out.stl")
"""
    if tool == "freecad":
        return "part.py", f"""import FreeCAD as App, Part, math
part = Part.makeCylinder({R},{T},App.Vector(0,0,0),App.Vector(0,0,1))
part = part.fuse(Part.makeCylinder({HUB_R},{H},App.Vector(0,0,0),App.Vector(0,0,1)))
for k in range(6):
    b = Part.makeBox({L},{VW},{VZ1-VZ0},App.Vector({VX0},-{VW}/2,{VZ0})).rotate(App.Vector(0,0,0),App.Vector(0,0,1),k*60)
    part = part.fuse(b)
part = part.cut(Part.makeCylinder({BORE_R},{H}+2,App.Vector(0,0,-1),App.Vector(0,0,1)))
for k in range({NH}):
    a = math.radians(30+k*360.0/{NH})
    part = part.cut(Part.makeCylinder({HR},{T}+2,App.Vector({HRAD}*math.cos(a),{HRAD}*math.sin(a),-1),App.Vector(0,0,1)))
part = part.removeSplitter()
part.exportStl("out.stl")
"""
    if tool == "solidcraft":
        return "part.py", f"""import os, math
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.cylinder(radius={R}, height={T}, base=[0,0,0], axis="Z", body_name="Part")
    d.cmd.solid.cylinder(radius={HUB_R}, height={H}, base=[0,0,0], axis="Z", operation="join", targets=["Part"])
    d.cmd.solid.box(length={L}, width={VW}, height={VZ1-VZ0}, center=[{VX0}+{L}/2, 0, ({VZ0}+{VZ1})/2], body_name="Vane")
    r = d.cmd.solid.pattern.circular(bodies=["Vane"], axis="Z", count=6, angle=360)
    names = [b for b in r.get("bodies", []) if str(b).startswith("Vane")]
    d.cmd.solid.combine(target="Part", tools=names, operation="join", touching="one_body")
    d.cmd.solid.cylinder(radius={BORE_R}, height={H}+2, base=[0,0,-1], axis="Z", operation="cut", targets=["Part"])
    for k in range({NH}):
        a = math.radians(30+k*360.0/{NH})
        d.cmd.solid.cylinder(radius={HR}, height={T}+2, base=[{HRAD}*math.cos(a),{HRAD}*math.sin(a),-1], axis="Z", operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
    if tool in ("xyzcadrs", "xyzcadrs_fuzzyometry"):
        head = "from numba import njit\n" + ("from fuzzyometry import bodies as fzb\n" if tool.endswith("fuzzyometry") else "") + "from xyzcadrs import render_and_save\nimport math\n"
        return "part.py", head + f"""R={R}; T={T}; HUB_R={HUB_R}; H={H}; BORE_R={BORE_R}
VX0={VX0}; VX1={VX1}; VW={VW}; VZ0={VZ0}; VZ1={VZ1}; NH={NH}; HR={HR}; HRAD={HRAD}
@njit
def field(p):
    x,y,z,par = p
    if x < -R-2 or x > R+2 or y < -R-2 or y > R+2 or z < -2 or z > H+2:
        return 0
    r2 = x*x + y*y
    solid = ((r2 <= R*R) and (0 <= z <= T)) or ((r2 <= HUB_R*HUB_R) and (0 <= z <= H))
    if (not solid) and ({VZ0} <= z <= {VZ1}):
        for k in range(6):
            a = k * 6.283185307179586 / 6.0
            ca = math.cos(a); sa = math.sin(a)
            xr = x*ca + y*sa; yr = -x*sa + y*ca
            if ({VX0} <= xr <= {VX1}) and abs(yr) <= {VW}/2:
                solid = True; break
    if not solid:
        return 0
    if (r2 <= BORE_R*BORE_R) and (-1 <= z <= H+1):
        return 0
    for k in range(NH):
        a = (30.0 + k*360.0/NH) * 0.017453292519943295
        cx = HRAD*math.cos(a); cy = HRAD*math.sin(a)
        if ((x-cx)*(x-cx)+(y-cy)*(y-cy) <= HR*HR) and (-1 <= z <= T+1):
            return 0
    return 1
render_and_save(field, "out.stl", {res})
"""
    raise ValueError(tool)


def code_filter(tool, p, res):
    RO, CT, H, TR, TIR, NP = p["R_OUT"], p["CAP_T"], p["H"], p["TUBE_R"], p["TUBE_IR"], p["N_PLEAT"]
    PX0, PX1, PW = p["PL_X0"], p["PL_X1"], p["PL_W"]
    L = PX1 - PX0
    if tool == "openscad":
        return "part.scad", f"""$fn=64;
difference() {{
  union() {{
    cylinder(h={H}, r={TR});
    translate([0,0,{H-CT}]) cylinder(h={CT}, r={RO});
    cylinder(h={CT}, r={RO});
    for (k=[0:{NP}-1]) rotate([0,0,k*360/{NP}]) translate([{PX0}, -{PW}/2, 0]) cube([{L}, {PW}, {H}]);
  }}
  translate([0,0,-1]) cylinder(h={H}+2, r={TIR});
}}
"""
    if tool == "cadquery":
        return "part.py", f"""import cadquery as cq
part = cq.Solid.makeCylinder({TR},{H},cq.Vector(0,0,0),cq.Vector(0,0,1))
part = part.fuse(cq.Solid.makeCylinder({RO},{CT},cq.Vector(0,0,0),cq.Vector(0,0,1)))
part = part.fuse(cq.Solid.makeCylinder({RO},{CT},cq.Vector(0,0,{H-CT}),cq.Vector(0,0,1)))
for k in range({NP}):
    b = cq.Solid.makeBox({L},{PW},{H},cq.Vector({PX0},-{PW}/2,0)).rotate(cq.Vector(0,0,0),cq.Vector(0,0,1),k*360.0/{NP})
    part = part.fuse(b)
part = part.cut(cq.Solid.makeCylinder({TIR},{H}+2,cq.Vector(0,0,-1),cq.Vector(0,0,1)))
part = part.clean()
cq.exporters.export(part,"out.stl")
"""
    if tool == "build123d":
        return "part.py", f"""from build123d import *
part = Cylinder({TR},{H},align=(Align.CENTER,Align.CENTER,Align.MIN))
part += Cylinder({RO},{CT},align=(Align.CENTER,Align.CENTER,Align.MIN))
part += Pos(0,0,{H-CT}) * Cylinder({RO},{CT},align=(Align.CENTER,Align.CENTER,Align.MIN))
for k in range({NP}):
    b = Pos({PX0},0,0) * Box({L},{PW},{H},align=(Align.MIN,Align.CENTER,Align.MIN))
    part += Rot(0,0,k*360.0/{NP}) * b
part -= Pos(0,0,-1) * Cylinder({TIR},{H}+2,align=(Align.CENTER,Align.CENTER,Align.MIN))
part = part.clean()
export_stl(part,"out.stl")
"""
    if tool == "freecad":
        return "part.py", f"""import FreeCAD as App, Part
part = Part.makeCylinder({TR},{H},App.Vector(0,0,0),App.Vector(0,0,1))
part = part.fuse(Part.makeCylinder({RO},{CT},App.Vector(0,0,0),App.Vector(0,0,1)))
part = part.fuse(Part.makeCylinder({RO},{CT},App.Vector(0,0,{H-CT}),App.Vector(0,0,1)))
for k in range({NP}):
    b = Part.makeBox({L},{PW},{H},App.Vector({PX0},-{PW}/2,0)).rotate(App.Vector(0,0,0),App.Vector(0,0,1),k*360.0/{NP})
    part = part.fuse(b)
part = part.cut(Part.makeCylinder({TIR},{H}+2,App.Vector(0,0,-1),App.Vector(0,0,1)))
part = part.removeSplitter()
part.exportStl("out.stl")
"""
    if tool == "solidcraft":
        return "part.py", f"""import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.cylinder(radius={TR}, height={H}, base=[0,0,0], axis="Z", body_name="Part")
    d.cmd.solid.cylinder(radius={RO}, height={CT}, base=[0,0,0], axis="Z", operation="join", targets=["Part"])
    d.cmd.solid.cylinder(radius={RO}, height={CT}, base=[0,0,{H-CT}], axis="Z", operation="join", targets=["Part"])
    d.cmd.solid.box(length={L}, width={PW}, height={H}, center=[{PX0}+{L}/2, 0, {H}/2], body_name="Pleat")
    r = d.cmd.solid.pattern.circular(bodies=["Pleat"], axis="Z", count={NP}, angle=360)
    names = [b for b in r.get("bodies", []) if str(b).startswith("Pleat")]
    d.cmd.solid.combine(target="Part", tools=names, operation="join", touching="one_body")
    d.cmd.solid.cylinder(radius={TIR}, height={H}+2, base=[0,0,-1], axis="Z", operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
    if tool in ("xyzcadrs", "xyzcadrs_fuzzyometry"):
        head = "from numba import njit\n" + ("from fuzzyometry import bodies as fzb\n" if tool.endswith("fuzzyometry") else "") + "from xyzcadrs import render_and_save\nimport math\n"
        return "part.py", head + f"""RO={RO}; CT={CT}; H={H}; TR={TR}; TIR={TIR}; NP={NP}; PX0={PX0}; PX1={PX1}; PW={PW}
@njit
def field(p):
    x,y,z,par = p
    if x < -RO-2 or x > RO+2 or y < -RO-2 or y > RO+2 or z < -2 or z > H+2:
        return 0
    r2 = x*x + y*y
    if (r2 <= TIR*TIR) and (-1 <= z <= H+1):
        return 0
    if (r2 <= TR*TR) and (0 <= z <= H):
        return 1
    if (r2 <= RO*RO) and (0 <= z <= CT):
        return 1
    if (r2 <= RO*RO) and (H-CT <= z <= H):
        return 1
    if 0 <= z <= H:
        for k in range(NP):
            a = k * 6.283185307179586 / NP
            ca = math.cos(a); sa = math.sin(a)
            xr = x*ca + y*sa; yr = -x*sa + y*ca
            if (PX0 <= xr <= PX1) and abs(yr) <= PW/2:
                return 1
    return 0
render_and_save(field, "out.stl", {res})
"""
    raise ValueError(tool)


CODE_FUN = {"D5_pumpe": code_pump, "D6_filter": code_filter}
ENV_EXTRA = {"freecad": {"QT_QPA_PLATFORM": "offscreen"}}


def cmd_for(tool, fn):
    if tool == "openscad":
        return ["tools/squashfs-root/AppRun", "-o", "out.stl", fn]
    if tool == "freecad":
        return ["tools/conda-cad/bin/freecadcmd", fn]
    return [".venv/bin/python", fn]


def run_one(part_id, tool, variant, tag, timeout=300):
    spec = PARTS[part_id]
    p = spec["variant"] if variant else spec["base"]
    fn, code = CODE_FUN[part_id](tool, p, spec["res"])
    wdir = os.path.join(RUN_DIR, part_id, tool, tag)
    if os.path.exists(wdir):
        shutil.rmtree(wdir)
    os.makedirs(wdir, exist_ok=True)
    open(os.path.join(wdir, fn), "w").write(code)
    cmd = cmd_for(tool, fn)
    cmd = [os.path.join(ROOT, cmd[0]) if os.path.exists(os.path.join(ROOT, cmd[0])) else cmd[0]] + cmd[1:]
    env = os.environ.copy(); env.update(ENV_EXTRA.get(tool, {}))
    r = run_guarded(cmd, cwd=wdir, env=env, timeout_s=timeout, max_rss_mb=3200)
    stl = os.path.join(wdir, "out.stl")
    val = cb.validate(stl, spec, variant)
    return {"part": part_id, "tool": tool, "variant": variant, "tag": tag,
            "exit_code": r.get("exit_code"), "time_s": r.get("time_s"),
            "peak_rss_mb": r.get("peak_rss_mb"), "guard": r.get("guard"),
            "loc": len([l for l in code.splitlines() if l.strip()]), "val": val}


def main(argv):
    only_parts = [a for a in argv if a in PARTS] or list(PARTS)
    only_tools = [a for a in argv if a in TOOLS] or TOOLS
    results = []
    for part_id in only_parts:
        for tool in only_tools:
            print(f"=== {part_id} / {tool}", flush=True)
            recs = [run_one(part_id, tool, False, f"base_{i}") for i in range(2)]
            rv = run_one(part_id, tool, True, "variant")
            for i, r in enumerate(recs):
                v = r["val"]
                print(f"  base_{i}: exit={r['exit_code']} t={r['time_s']} rss={r['peak_rss_mb']} wt={v.get('watertight')} "
                      f"comp={v.get('components')} probe={v.get('probe_acc')} vol={v.get('volume_err_rel')} bbox={v.get('bbox_err_mm')}", flush=True)
            print(f"  variant: exit={rv['exit_code']} wt={rv['val'].get('watertight')} bbox={rv['val'].get('bbox_err_mm')} vol={rv['val'].get('volume_err_rel')}", flush=True)
            results.append({"part": part_id, "tool": tool, "base": recs, "variant": rv})
    json.dump({"generated": __import__("datetime").datetime.now().isoformat(timespec="seconds"), "records": results},
              open(RES, "w"), indent=2, ensure_ascii=False)
    print("saved", RES)


if __name__ == "__main__":
    main(sys.argv[1:])
