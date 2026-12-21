"""E7 tool micro-benchmark: identical reference geometry in every CAD tool.

Geometry: box L x 10 x 5 (corner at origin) with through hole d=3 at (L/2, 5).
Base L=20, parametric variant L=30. 3 runs base, 1 run variant.
Measures build time, mesh quality, volume error vs analytic, determinism, LOC.
"""
import json, os, re, shutil, statistics, sys, tempfile, time
import numpy as np
import trimesh

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from oom_guard import run_guarded
from harness import execute_and_validate  # noqa

BASE = os.path.join(ROOT, "experiments", "microbench")
OUT = os.path.join(ROOT, "experiments", "reference_runs", "microbench")

FILES = {
    "openscad": ("part.scad", """$fn = 64;
L = 20;
difference() {
    cube([L, 10, 5]);
    translate([L/2, 5, -1]) cylinder(h = 7, d = 3);
}
""", ["tools/squashfs-root/AppRun", "-o", "out.stl", "part.scad"]),
    "cadquery": ("part.py", """import cadquery as cq
L = 20
res = cq.Workplane("XY").box(L, 10, 5, centered=(False, True, False))
res = res.faces(">Z").workplane().center(L/2, 0).hole(3)
cq.exporters.export(res, "out.stl")
""", [".venv/bin/python", "part.py"]),
    "build123d": ("part.py", """from build123d import *
L = 20
with BuildPart() as p:
    Box(L, 10, 5, align=(Align.MIN, Align.CENTER, Align.MIN))
    with Locations((L/2, 0, 5)):
        Cylinder(1.5, 5, align=(Align.CENTER, Align.CENTER, Align.MAX), mode=Mode.SUBTRACT)
export_stl(p.part, "out.stl")
""", [".venv/bin/python", "part.py"]),
    "freecad": ("part.py", """import FreeCAD as App
import Part
L = 20
shape = Part.makeBox(L, 10, 5).cut(Part.makeCylinder(1.5, 5, App.Vector(L/2, 5, 0), App.Vector(0, 0, 1)))
shape.exportStl("out.stl")
""", ["tools/conda-cad/bin/freecadcmd", "part.py"]),
    "solidcraft": ("part.py", """import os
import solidcraft as sc
L = 20
with sc.session() as d:
    d.cmd.solid.box(length=L, width=10, height=5, corner=[0, 0, 0], body_name="Part")
    d.cmd.solid.cylinder(radius=1.5, height=5, base=[L/2, 5, 0], axis="Z", operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
""", [".venv/bin/python", "part.py"]),
    "xyzcadrs": ("part.py", """from numba import njit
from xyzcadrs import render_and_save
L = 20.0
@njit
def field(p):
    x, y, z, par = p
    if abs(x) > 40 or abs(y) > 10 or abs(z) > 10:
        return 0
    box = (0 <= x < L) and (-5 < y < 5) and (0 <= z < 5)
    hole = ((x - L/2) ** 2 + (y - 5) ** 2) < 1.5 ** 2
    return 1 if (box and not hole) else 0
render_and_save(field, "out.stl", 0.5)
""", [".venv/bin/python", "part.py"]),
    "xyzcadrs_fuzzyometry": ("part.py", """from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb
from fuzzyometry import combinations as cmb
L = 20.0
@njit
def field(p):
    x, y, z, par = p
    if abs(x) > 40 or abs(y) > 10 or abs(z) > 10:
        return 0
    box = fzb.fz_cuboid((x - L/2, y, z - 2.5), (L, 10.0, 5.0), 0.0)
    hole = max(((x - L/2) ** 2 + (y - 5) ** 2) ** 0.5 - 1.5, abs(z - 2.5) - 2.5)
    s = cmb.fz_and_chamfer(0.15, box, -hole)
    return 1 if s < 0 else 0
render_and_save(field, "out.stl", 0.5)
""", [".venv/bin/python", "part.py"]),
    "xyzcad": ("part.py", """from numba import njit
from xyzcad import render
L = 20.0
@njit
def field(p):
    x, y, z, par = p
    box = (0 <= x < L) and (-5 < y < 5) and (0 <= z < 5)
    hole = ((x - L/2) ** 2 + (y - 5) ** 2) < 1.5 ** 2
    return box and not hole
render.renderAndSave(field, "out.stl", 0.5)
""", [".venv/bin/python", "part.py"]),
}

ENV_EXTRA = {"freecad": {"QT_QPA_PLATFORM": "offscreen"}}
TIMEOUT = {"freecad": 300, "solidcraft": 300}

res = []
for tool, (fn, code, cmd) in FILES.items():
    tdir = os.path.join(BASE, tool)
    os.makedirs(tdir, exist_ok=True)
    with open(os.path.join(tdir, fn), "w") as f:
        f.write(code)
    loc = len([l for l in code.splitlines() if l.strip()])
    runs = []
    for i in range(3):
        work = os.path.join(OUT, tool, f"base_{i}")
        if os.path.exists(work):
            shutil.rmtree(work)
        os.makedirs(work)
        with open(os.path.join(work, fn), "w") as f:
            f.write(code)
        c = [os.path.join(ROOT, cmd[0]) if os.path.exists(os.path.join(ROOT, cmd[0])) else cmd[0]] + cmd[1:]
        env = os.environ.copy(); env.update(ENV_EXTRA.get(tool, {}))
        r = run_guarded(c, cwd=work, env=env, timeout_s=TIMEOUT.get(tool, 180), max_rss_mb=3200)
        stl = os.path.join(work, "out.stl")
        m = {}
        if os.path.exists(stl) and os.path.getsize(stl) > 0:
            try:
                mesh = trimesh.load(stl, force="mesh", process=True)
                V = float(abs(mesh.volume))
                vref = 20 * 10 * 5 - 3.141592653589793 * 1.5 ** 2 * 5
                m = {"watertight": bool(mesh.is_watertight), "triangles": int(len(mesh.faces)),
                     "volume": V, "volume_err_rel": abs(V - vref) / vref,
                     "bbox": [float(x) for x in (mesh.bounds[1] - mesh.bounds[0])],
                     "components": len(mesh.split(only_watertight=False))}
            except Exception as e:
                m = {"load_error": str(e)[:120]}
        m.update({"exit_code": r.get("exit_code"), "time_s": r.get("time_s"), "peak_rss_mb": r.get("peak_rss_mb"),
                  "guard": r.get("guard")})
        runs.append(m)
    # variant L=30
    work = os.path.join(OUT, tool, "var30")
    if os.path.exists(work):
        shutil.rmtree(work)
    os.makedirs(work)
    code30 = re.sub(r"L = 20(\.0)?", "L = 30", code)
    with open(os.path.join(work, fn), "w") as f:
        f.write(code30)
    c = [os.path.join(ROOT, cmd[0]) if os.path.exists(os.path.join(ROOT, cmd[0])) else cmd[0]] + cmd[1:]
    env = os.environ.copy(); env.update(ENV_EXTRA.get(tool, {}))
    rv = run_guarded(c, cwd=work, env=env, timeout_s=TIMEOUT.get(tool, 180), max_rss_mb=3200)
    stl = os.path.join(work, "out.stl")
    v60 = {}
    if os.path.exists(stl) and os.path.getsize(stl) > 0:
        try:
            mesh = trimesh.load(stl, force="mesh", process=True)
            V = float(abs(mesh.volume)); vref = 30 * 10 * 5 - 3.141592653589793 * 1.5 ** 2 * 5
            v60 = {"volume": V, "volume_err_rel": abs(V - vref) / vref,
                   "bbox": [float(x) for x in (mesh.bounds[1] - mesh.bounds[0])],
                   "watertight": bool(mesh.is_watertight)}
        except Exception as e:
            v60 = {"error": str(e)[:120]}
    ok_times = [r["time_s"] for r in runs if r.get("exit_code") == 0 and "load_error" not in r]
    rec = {
        "tool": tool, "loc": loc, "runs": runs,
        "time_median_s": round(statistics.median(ok_times), 3) if ok_times else None,
        "time_min_s": round(min(ok_times), 3) if ok_times else None,
        "time_max_s": round(max(ok_times), 3) if ok_times else None,
        "deterministic_volume": len({round(r.get("volume", 0), 3) for r in runs}) == 1,
        "deterministic_triangles": len({r.get("triangles") for r in runs}) == 1,
        "variant_L30": v60,
        "variant_ok": bool(v60.get("bbox") and abs(v60["bbox"][0] - 30) < 0.05 and abs(v60["bbox"][1] - 10) < 0.05),
    }
    res.append(rec)
    print(tool, "t_med", rec["time_median_s"], "wt", [r.get("watertight") for r in runs],
          "volerr", [round(r.get("volume_err_rel", -1), 4) for r in runs],
          "L30", v60, "LOC", loc)

with open(os.path.join(ROOT, "experiments", "results", "microbench.json"), "w") as f:
    json.dump(res, f, indent=2, ensure_ascii=False)
print("saved microbench", len(res))
