"""E16 ambitious engineering workpiece benchmark (all 7 CAD tools).

D4 Getriebe/Zahnrad: simplified stepped spur gear (N=17, module 2.5, face 12, hub, bore,
keyway, 6 lightening holes); variant N=19. Exact same geometry in all 7 tools.
Validation reuses complex_benchmark.validate/clean_and_repair.
"""
from __future__ import annotations
import json, math, os, shutil, statistics, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import complex_benchmark as cb
from oom_guard import run_guarded

TOOLS = cb.TOOLS
RUN_DIR = os.path.join(ROOT, "experiments", "ambitious_runs")
RES = os.path.join(ROOT, "experiments", "results", "ambitious_benchmark.json")

GEAR_BASE = dict(N=17, M=2.5, T=12, H=24, HUB_R=10, BORE_R=5, KEY_W=4, KEY_EXT=7,
                 HOLE_R=2.2, HOLE_RAD=14, NHOLES=6, WR=4.6, WT=2.8)
GEAR_VAR = dict(GEAR_BASE, N=19)


def gear_dims(p):
    rp = p["M"] * p["N"] / 2.0
    rt = rp + p["M"]
    rr = rp - 1.25 * p["M"]
    return rp, rt, rr


def keyway_extra(p):
    ys = np.linspace(-p["KEY_W"] / 2, p["KEY_W"] / 2, 4001)
    return float(np.trapezoid(np.maximum(0.0, p["KEY_EXT"] - np.sqrt(np.maximum(0.0, p["BORE_R"] ** 2 - ys ** 2))), ys))


def gear_vol(p):
    rp, rt, rr = gear_dims(p)
    tooth_out = p["N"] * (3.0 * p["WR"] + max(0.0, rt - rr - 3.0) * p["WT"]) * p["T"]
    core = math.pi * rr * rr * p["T"]
    hub = math.pi * p["HUB_R"] ** 2 * (p["H"] - p["T"])
    bore = math.pi * p["BORE_R"] ** 2 * p["H"]
    key = keyway_extra(p) * p["H"]
    holes = p["NHOLES"] * math.pi * p["HOLE_R"] ** 2 * p["T"]
    return core + tooth_out + hub - bore - key - holes


def gear_bbox(p):
    _, rt, _ = gear_dims(p)
    return [2 * rt, 2 * rt, p["H"]]


PARTS = {
    "D4_getriebe": {
        "title": "D4 Getriebe — Zahnrad (Mechanik/Antriebstechnik)", "short": "D4 Zahnrad",
        "discipline": "Antriebstechnik / Verzahnung",
        "desc": "Stirnzahnrad (vereinfachte Stufenzähne): N=17, Modul 2,5, Breite 12, Nabe Ø20×24, Bohrung Ø10 mit Passfeder-Nut, 6 Leichtbaulöcher",
        "base": GEAR_BASE, "variant": GEAR_VAR,
        "bbox": gear_bbox(GEAR_BASE), "bbox_variant": gear_bbox(GEAR_VAR),
        "vol": gear_vol(GEAR_BASE), "vol_variant": gear_vol(GEAR_VAR),
        "res": 0.5, "vol_tol": 0.05,
        "probes": [
            {"p": [-7, 0, 18], "want": "solid", "note": "Nabe"},
            {"p": [22, 0, 6], "want": "solid", "note": "Zahn"},
            {"p": [14.9, 8.6, 6], "want": "solid", "note": "Radkörper"},
            {"p": [0, 0, 26], "want": "void", "note": "über Nabe"},
            {"p": [0, 0, 6], "want": "void", "note": "Bohrung"},
            {"p": [14, 0, 6], "want": "void", "note": "Leichtbauloch"},
            {"p": [6, 0, 18], "want": "void", "note": "Passfeder-Nut"},
            {"p": [21.62, 4.04, 6], "want": "void", "note": "Zahnlücke"},
            {"p": [30, 0, 6], "want": "void", "note": "außen"},
            {"p": [0, 0, -2], "want": "void", "note": "unter Bauteil"},
        ],
    },
}


KETT_BASE = dict(N=12, M=4.5, T=10, H=22, HUB_R=14, BORE_R=6, KEY_W=4, KEY_EXT=8,
                 HOLE_R=2.4, HOLE_RAD=17.5, NHOLES=6, WR=6.5, WT=4.0)
KETT_VAR = dict(KETT_BASE, N=13)
PARTS["D7_kettenrad"] = {
    "title": "D7 Kettenantrieb — Kettenrad (Antriebstechnik)", "short": "D7 Kettenrad",
    "discipline": "Antriebstechnik / Kette",
    "desc": "Vereinfachtes Kettenrad mit 12 groben Zähnen (Teilkreis Ø54, Modul 4,5), Nabe Ø28×22, Bohrung Ø12 mit Nut, 6 Leichtbaulöcher",
    "base": KETT_BASE, "variant": KETT_VAR,
    "bbox": gear_bbox(KETT_BASE), "bbox_variant": gear_bbox(KETT_VAR),
    "vol": gear_vol(KETT_BASE), "vol_variant": gear_vol(KETT_VAR),
    "res": 0.5, "vol_tol": 0.05,
    "probes": [
        {"p": [-10, 0, 16], "want": "solid", "note": "Nabe"},
        {"p": [28, 0, 5], "want": "solid", "note": "Kettenzahn"},
        {"p": [10, 10, 5], "want": "solid", "note": "Radkörper"},
        {"p": [0, -28, 5], "want": "solid", "note": "Kettenzahn unten"},
        {"p": [0, 0, 10], "want": "void", "note": "Bohrung"},
        {"p": [17.5, 0, 5], "want": "void", "note": "Leichtbauloch"},
        {"p": [7, 0, 15], "want": "void", "note": "Passfeder-Nut"},
        {"p": [27.05, 7.25, 5], "want": "void", "note": "Zahnlücke"},
        {"p": [0, 0, 24], "want": "void", "note": "über Nabe"},
        {"p": [40, 0, 5], "want": "void", "note": "außen"},
    ],
}


def code_gear(tool, p, res):
    N, M, T, H = p["N"], p["M"], p["T"], p["H"]
    rp, rt, rr = gear_dims(p)
    WR, WT = p["WR"], p["WT"]
    HUB_R, BORE_R, KEY_W, KEY_EXT = p["HUB_R"], p["BORE_R"], p["KEY_W"], p["KEY_EXT"]
    HOLE_R, HOLE_RAD, NH = p["HOLE_R"], p["HOLE_RAD"], p["NHOLES"]
    if tool == "openscad":
        code = f"""$fn = 64;
N={N}; T={T}; H={H}; rr={rr}; rt={rt}; WR={WR}; WT={WT};
HUB_R={HUB_R}; BORE_R={BORE_R}; KEY_W={KEY_W}; KEY_EXT={KEY_EXT};
HOLE_R={HOLE_R}; HOLE_RAD={HOLE_RAD}; NH={NH}; P=360/N;
difference() {{
  union() {{
    cylinder(h=T, r=rr);
    cylinder(h=H, r=HUB_R);
    for (k=[0:N-1]) rotate([0,0,k*P]) union() {{
      translate([rr-2, -WR/2, 0]) cube([5, WR, T]);
      translate([rr+2, -WT/2, 0]) cube([rt-rr-2, WT, T]);
    }}
  }}
  translate([0,0,-1]) cylinder(h=H+2, r=BORE_R);
  translate([0,-KEY_W/2,-1]) cube([KEY_EXT, KEY_W, H+2]);
  for (k=[0:NH-1]) translate([HOLE_RAD*cos(k*360/NH), HOLE_RAD*sin(k*360/NH), -1]) cylinder(h=T+2, r=HOLE_R);
}}
"""
        return "part.scad", code
    if tool == "cadquery":
        code = f"""import cadquery as cq, math
N={N}; T={T}; H={H}; rr={rr}; rt={rt}; WR={WR}; WT={WT}
HUB_R={HUB_R}; BORE_R={BORE_R}; KEY_W={KEY_W}; KEY_EXT={KEY_EXT}
HOLE_R={HOLE_R}; HOLE_RAD={HOLE_RAD}; NH={NH}; P=360.0/N
part = cq.Solid.makeCylinder(rr, T, cq.Vector(0,0,0), cq.Vector(0,0,1))
part = part.fuse(cq.Solid.makeCylinder(HUB_R, H, cq.Vector(0,0,0), cq.Vector(0,0,1)))
for k in range(N):
    b1 = cq.Solid.makeBox(5, WR, T, cq.Vector(rr-2, -WR/2, 0)).rotate(cq.Vector(0,0,0), cq.Vector(0,0,1), k*P)
    b2 = cq.Solid.makeBox(rt-rr-2, WT, T, cq.Vector(rr+2, -WT/2, 0)).rotate(cq.Vector(0,0,0), cq.Vector(0,0,1), k*P)
    part = part.fuse(b1).fuse(b2)
part = part.cut(cq.Solid.makeCylinder(BORE_R, H+2, cq.Vector(0,0,-1), cq.Vector(0,0,1)))
part = part.cut(cq.Solid.makeBox(KEY_EXT, KEY_W, H+2, cq.Vector(0, -KEY_W/2, -1)))
for k in range(NH):
    a = math.radians(k*360.0/NH)
    part = part.cut(cq.Solid.makeCylinder(HOLE_R, T+2, cq.Vector(HOLE_RAD*math.cos(a), HOLE_RAD*math.sin(a), -1), cq.Vector(0,0,1)))
part = part.clean()
cq.exporters.export(part, "out.stl")
"""
        return "part.py", code
    if tool == "build123d":
        code = f"""from build123d import *
import math
N={N}; T={T}; H={H}; rr={rr}; rt={rt}; WR={WR}; WT={WT}
HUB_R={HUB_R}; BORE_R={BORE_R}; KEY_W={KEY_W}; KEY_EXT={KEY_EXT}
HOLE_R={HOLE_R}; HOLE_RAD={HOLE_RAD}; NH={NH}; P=360.0/N
part = Cylinder(rr, T, align=(Align.CENTER,Align.CENTER,Align.MIN))
part += Cylinder(HUB_R, H, align=(Align.CENTER,Align.CENTER,Align.MIN))
for k in range(N):
    b1 = Pos(rr-2, 0, 0) * Box(5, WR, T, align=(Align.MIN,Align.CENTER,Align.MIN))
    b2 = Pos(rr+2, 0, 0) * Box(rt-rr-2, WT, T, align=(Align.MIN,Align.CENTER,Align.MIN))
    part += Rot(0,0,k*P) * (b1 + b2)
part -= Pos(0,0,-1) * Cylinder(BORE_R, H+2, align=(Align.CENTER,Align.CENTER,Align.MIN))
part -= Pos(0,0,-1) * Pos(0,-KEY_W/2,0) * Box(KEY_EXT, KEY_W, H+2, align=(Align.MIN,Align.MIN,Align.MIN))
for k in range(NH):
    a = math.radians(k*360.0/NH)
    part -= Pos(HOLE_RAD*math.cos(a), HOLE_RAD*math.sin(a), -1) * Cylinder(HOLE_R, T+2, align=(Align.CENTER,Align.CENTER,Align.MIN))
part = part.clean()
export_stl(part, "out.stl")
"""
        return "part.py", code
    if tool == "freecad":
        code = f"""import FreeCAD as App, Part, math
N={N}; T={T}; H={H}; rr={rr}; rt={rt}; WR={WR}; WT={WT}
HUB_R={HUB_R}; BORE_R={BORE_R}; KEY_W={KEY_W}; KEY_EXT={KEY_EXT}
HOLE_R={HOLE_R}; HOLE_RAD={HOLE_RAD}; NH={NH}; P=360.0/N
part = Part.makeCylinder(rr, T, App.Vector(0,0,0), App.Vector(0,0,1))
part = part.fuse(Part.makeCylinder(HUB_R, H, App.Vector(0,0,0), App.Vector(0,0,1)))
for k in range(N):
    b1 = Part.makeBox(5, WR, T, App.Vector(rr-2, -WR/2, 0)).rotate(App.Vector(0,0,0), App.Vector(0,0,1), k*P)
    b2 = Part.makeBox(rt-rr-2, WT, T, App.Vector(rr+2, -WT/2, 0)).rotate(App.Vector(0,0,0), App.Vector(0,0,1), k*P)
    part = part.fuse(b1).fuse(b2)
part = part.cut(Part.makeCylinder(BORE_R, H+2, App.Vector(0,0,-1), App.Vector(0,0,1)))
part = part.cut(Part.makeBox(KEY_EXT, KEY_W, H+2, App.Vector(0, -KEY_W/2, -1)))
for k in range(NH):
    a = math.radians(k*360.0/NH)
    part = part.cut(Part.makeCylinder(HOLE_R, T+2, App.Vector(HOLE_RAD*math.cos(a), HOLE_RAD*math.sin(a), -1), App.Vector(0,0,1)))
part = part.removeSplitter()
part.exportStl("out.stl")
"""
        return "part.py", code
    if tool == "solidcraft":
        code = f"""import os, math
import solidcraft as sc
N={N}; T={T}; H={H}; rr={rr}; rt={rt}; WR={WR}; WT={WT}
HUB_R={HUB_R}; BORE_R={BORE_R}; KEY_W={KEY_W}; KEY_EXT={KEY_EXT}
HOLE_R={HOLE_R}; HOLE_RAD={HOLE_RAD}; NH={NH}
with sc.session() as d:
    d.cmd.solid.cylinder(radius=rr, height=T, base=[0,0,0], axis="Z", body_name="Part")
    d.cmd.solid.cylinder(radius=HUB_R, height=H, base=[0,0,0], axis="Z", operation="join", targets=["Part"])
    d.cmd.solid.box(length=5, width=WR, height=T, center=[rr-2+2.5, 0, T/2], body_name="Wide")
    r1 = d.cmd.solid.pattern.circular(bodies=["Wide"], axis="Z", count=N, angle=360)
    wide_names = [b for b in r1.get("bodies", []) if str(b).startswith("Wide")]
    d.cmd.solid.combine(target="Part", tools=wide_names, operation="join", touching="one_body")
    d.cmd.solid.box(length=rt-rr-2, width=WT, height=T, center=[rr+2+(rt-rr-2)/2, 0, T/2], body_name="Narrow")
    r2 = d.cmd.solid.pattern.circular(bodies=["Narrow"], axis="Z", count=N, angle=360)
    nar_names = [b for b in r2.get("bodies", []) if str(b).startswith("Narrow")]
    d.cmd.solid.combine(target="Part", tools=nar_names, operation="join", touching="one_body")
    d.cmd.solid.cylinder(radius=BORE_R, height=H+2, base=[0,0,-1], axis="Z", operation="cut", targets=["Part"])
    d.cmd.solid.box(length=KEY_EXT, width=KEY_W, height=H+2, center=[KEY_EXT/2, 0, (H+2)/2-1], operation="cut", targets=["Part"])
    for k in range(NH):
        a = math.radians(k*360.0/NH)
        d.cmd.solid.cylinder(radius=HOLE_R, height=T+2, base=[HOLE_RAD*math.cos(a), HOLE_RAD*math.sin(a), -1], axis="Z", operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
        return "part.py", code
    if tool in ("xyzcadrs", "xyzcadrs_fuzzyometry"):
        head = "from numba import njit\n"
        if tool == "xyzcadrs_fuzzyometry":
            head += "from fuzzyometry import bodies as fzb\n"
        head += "from xyzcadrs import render_and_save\nimport math\n"
        code = head + f"""N={N}; T={T}; H={H}; rr={rr}; rt={rt}; WR={WR}; WT={WT}
HUB_R={HUB_R}; BORE_R={BORE_R}; KEY_W={KEY_W}; KEY_EXT={KEY_EXT}
HOLE_R={HOLE_R}; HOLE_RAD={HOLE_RAD}; NH={NH}
@njit
def field(p):
    x,y,z,par = p
    if x < -rt-2 or x > rt+2 or y < -rt-2 or y > rt+2 or z < -2 or z > H+2:
        return 0
    r2 = x*x + y*y
    solid = (r2 <= HUB_R*HUB_R) and (0 <= z <= H)
    if (not solid) and (0 <= z <= T):
        solid = r2 <= rr*rr
        if not solid:
            for k in range(N):
                a = k * 6.283185307179586 / N
                ca = math.cos(a); sa = math.sin(a)
                xr = x*ca + y*sa
                yr = -x*sa + y*ca
                if (rr-2 <= xr <= rr+3) and abs(yr) <= WR/2:
                    solid = True
                    break
                if (rr+2 <= xr <= rt) and abs(yr) <= WT/2:
                    solid = True
                    break
    if not solid:
        return 0
    if (r2 <= BORE_R*BORE_R) and (-1 <= z <= H+1):
        return 0
    if (0 <= x <= KEY_EXT) and abs(y) <= KEY_W/2 and (-1 <= z <= H+1):
        return 0
    for k in range(NH):
        a = k * 6.283185307179586 / NH
        cx = HOLE_RAD * math.cos(a); cy = HOLE_RAD * math.sin(a)
        if ((x-cx)*(x-cx) + (y-cy)*(y-cy) <= HOLE_R*HOLE_R) and (-1 <= z <= T+1):
            return 0
    return 1
render_and_save(field, "out.stl", {res})
"""
        return "part.py", code
    raise ValueError(tool)


CODE_FUN = {"D4_getriebe": code_gear, "D7_kettenrad": code_gear}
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
                print(f"  base_{i}: exit={r['exit_code']} t={r['time_s']} rss={r['peak_rss_mb']} "
                      f"wt={v.get('watertight')} comp={v.get('components')} probe={v.get('probe_acc')} "
                      f"vol={v.get('volume_err_rel')} bbox={v.get('bbox_err_mm')}", flush=True)
            print(f"  variant: exit={rv['exit_code']} wt={rv['val'].get('watertight')} "
                  f"bbox={rv['val'].get('bbox_err_mm')} vol={rv['val'].get('volume_err_rel')}", flush=True)
            results.append({"part": part_id, "tool": tool, "base": recs, "variant": rv})
    tag = "" if (len(only_parts) == len(PARTS) and len(only_tools) == len(TOOLS)) else "_partial"
    out = RES if not tag else RES.replace(".json", f"{tag}.json")
    json.dump({"generated": __import__("datetime").datetime.now().isoformat(timespec="seconds"),
               "records": results}, open(out, "w"), indent=2, ensure_ascii=False)
    print("saved", out)


if __name__ == "__main__":
    main(sys.argv[1:])
