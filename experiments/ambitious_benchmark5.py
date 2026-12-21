"""E16 part 5: D12 Verrundete Klemmplatte mit Fasen (fillets + chamfers in all 7 tools).

Geometry: block 60x40x12; all 12 outer edges filleted with radius R (base R=3, variant R=4);
central bore Ø16 and 4 corner holes Ø6 at (+-20, +-11) through, every hole rim on top and bottom
chamfered 1.5 mm (45° cone). Analytic volume = rounded-box Steiner formula minus cylinders/cones.
Idiomatic per tool:
  OpenSCAD   hull() of 8 corner spheres (its canonical rounded box) + cone cuts;
  CadQuery   .edges().fillet(R) and .edges("%CIRCLE").chamfer(1.5);
  build123d  fillet(edges, R) and chamfer(circle edges, 1.5);
  FreeCAD    shape.makeFillet / shape.makeChamfer on Part::GeomCircle edges;
  SolidCraft solid.fillet / solid.chamfer with edge points;
  xyzcadrs   exact rounded-box SDF (max/abs/min) and analytic chamfer radius r(z);
  xyzcadrs+fuzzyometry uses the identical field.
"""
from __future__ import annotations
import json, math, os, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import complex_benchmark as cb
from oom_guard import run_guarded

TOOLS = cb.TOOLS
RUN_DIR = os.path.join(ROOT, "experiments", "ambitious_runs")
RES = os.path.join(ROOT, "experiments", "results", "ambitious_benchmark5.json")

PL = dict(A=60.0, B=40.0, H=12.0, R=3.0, RH=8.0, CH=1.5, SH_R=3.0, SH_X=20.0, SH_Y=11.0)
HOLES = [(0.0, 0.0, PL["RH"]), (PL["SH_X"], PL["SH_Y"], PL["SH_R"]), (-PL["SH_X"], PL["SH_Y"], PL["SH_R"]),
         (PL["SH_X"], -PL["SH_Y"], PL["SH_R"]), (-PL["SH_X"], -PL["SH_Y"], PL["SH_R"])]


def _box_rounded_vol(a, b, h, r):
    return ((a - 2 * r) * (b - 2 * r) * (h - 2 * r)
            + 2 * r * ((a - 2 * r) * (b - 2 * r) + (a - 2 * r) * (h - 2 * r) + (b - 2 * r) * (h - 2 * r))
            + math.pi * r * r * ((a - 2 * r) + (b - 2 * r) + (h - 2 * r))
            + 4.0 / 3.0 * math.pi * r ** 3)


def _chamfer_extra_side(r, c):
    return math.pi * c * c * r + math.pi * c ** 3 / 3.0


def plate_vol(p):
    pi = math.pi
    body = _box_rounded_vol(p["A"], p["B"], p["H"], p["R"])
    for cx, cy, rh in HOLES:
        body -= pi * rh * rh * p["H"] + 2 * _chamfer_extra_side(rh, p["CH"])
    return body


PARTS = {
    "D12_klemmplatte": {
        "title": "D12 Verrundete Klemmplatte mit Fasen (Konstruktion/Fertigung)", "short": "D12 Klemmplatte",
        "discipline": "Konstruktionslehre / Fertigungsgerechte Gestaltung",
        "desc": "Klemmplatte 60×40×12: alle 12 Außenkanten mit R3 verrundet, Zentralbohrung Ø16 und 4 Bohrungen Ø6 bei (±20, ±11) mit 1,5-mm-Fasen oben/unten",
        "base": PL, "variant": dict(PL, R=4.0),
        "bbox": [60.0, 40.0, 12.0], "bbox_variant": [60.0, 40.0, 12.0],
        "vol": plate_vol(PL), "vol_variant": plate_vol(dict(PL, R=4.0)),
        "res": 0.4, "vol_tol": 0.05,
        "probes": [
            {"p": [0, 0, 6], "want": "void", "note": "Zentralbohrung"},
            {"p": [15, 0, 6], "want": "solid", "note": "Steg"},
            {"p": [24, 0, 6], "want": "solid", "note": "Platte innen"},
            {"p": [29.5, 0, 6], "want": "solid", "note": "Seitenfläche"},
            {"p": [29.8, 19.8, 6], "want": "void", "note": "Eckenverrundung R3"},
            {"p": [9.0, 0, 11.8], "want": "void", "note": "Fase Zentralbohrung oben"},
            {"p": [9.7, 0, 11.8], "want": "solid", "note": "neben Fase"},
            {"p": [23.9, 11, 11.8], "want": "void", "note": "Fase kleine Bohrung oben"},
            {"p": [23.9, 11, 6], "want": "solid", "note": "kleine Bohrung Mitte (ohne Fase)"},
            {"p": [0, 15, 6], "want": "solid", "note": "Platte oben"},
            {"p": [25, 0, 0.4], "want": "solid", "note": "Unterseite"},
            {"p": [0, 0, -2], "want": "void", "note": "unten"},
            {"p": [0, 0, 14], "want": "void", "note": "oben"},
            {"p": [35, 0, 6], "want": "void", "note": "außen"},
        ],
    },
}


def code_plate(tool, p, res):
    A, B, H, R = p["A"], p["B"], p["H"], p["R"]
    RH, CH, SR = p["RH"], p["CH"], p["SH_R"]
    holes = [(0.0, 0.0, RH)] + [(sx * p["SH_X"], sy * p["SH_Y"], SR) for sx in (1, -1) for sy in (1, -1)]
    half_x, half_y = A / 2.0, B / 2.0
    if tool == "openscad":
        sph = "\n    ".join(f"translate([{sx*(half_x-R)}, {sy*(half_y-R)}, {Z}]) sphere(r={R});"
                             for sx in (1, -1) for sy in (1, -1) for Z in (R, H - R))
        cuts = []
        for cx, cy, rh in holes:
            cuts.append(f"  translate([{cx}, {cy}, -1]) cylinder(h={H}+2, r={rh});")
            cuts.append(f"  translate([{cx}, {cy}, {H-CH}]) cylinder(h={CH}, r1={rh}, r2={rh+CH});")
            cuts.append(f"  translate([{cx}, {cy}, 0]) cylinder(h={CH}, r1={rh+CH}, r2={rh});")
        cuts = "\n".join(cuts)
        return "part.scad", f"""$fn=64;
difference() {{
  hull() {{
    {sph}
  }}
{cuts}
}}
"""
    if tool == "cadquery":
        cuts = []
        for cx, cy, rh in holes:
            cuts.append(f"part = part.cut(cq.Solid.makeCylinder({rh},{H}+2,cq.Vector({cx},{cy},-1),cq.Vector(0,0,1)))")
        cuts = "\n".join(cuts)
        return "part.py", f"""import cadquery as cq
wp = cq.Workplane("XY").box({A},{B},{H},centered=(True,True,False)).edges().fillet({R})
part = wp.val()
{cuts}
part = cq.Workplane("XY").add(part).edges("%CIRCLE").chamfer({CH}).val()
part = part.clean()
cq.exporters.export(part,"out.stl")
"""
    if tool == "build123d":
        cuts = []
        for cx, cy, rh in holes:
            cuts.append(f"part -= Pos({cx},{cy},-1) * Cylinder({rh},{H}+2,align=(Align.CENTER,Align.CENTER,Align.MIN))")
        cuts = "\n".join(cuts)
        return "part.py", f"""from build123d import *
part = Box({A},{B},{H},align=(Align.CENTER,Align.CENTER,Align.MIN))
part = fillet(part.edges(), {R})
{cuts}
cedges = [e for e in part.edges() if e.geom_type == GeomType.CIRCLE]
part = chamfer(cedges, length={CH})
part = part.clean()
export_stl(part,"out.stl")
"""
    if tool == "freecad":
        cuts = []
        for cx, cy, rh in holes:
            cuts.append(f"part = part.cut(Part.makeCylinder({rh},{H}+2,App.Vector({cx},{cy},-1),App.Vector(0,0,1)))")
        cuts = "\n".join(cuts)
        return "part.py", f"""import FreeCAD as App, Part
part = Part.makeBox({A},{B},{H},App.Vector(-{half_x},-{half_y},0))
part = part.makeFillet({R}, part.Edges)
{cuts}
sel = []
for e in part.Edges:
    try:
        c = e.Curve
        if isinstance(c, Part.Circle) and (abs(c.Radius-{RH})<0.02 or abs(c.Radius-{SR})<0.02) and (abs(c.Center.z-{H})<0.02 or abs(c.Center.z)<0.02):
            sel.append(e)
    except Exception:
        pass
part = part.makeChamfer({CH}, sel)
part = part.removeSplitter()
part.exportStl("out.stl")
"""
    if tool == "solidcraft":
        ep = [[0, half_y, H], [0, -half_y, H], [0, half_y, 0], [0, -half_y, 0],
              [half_x, 0, H], [-half_x, 0, H], [half_x, 0, 0], [-half_x, 0, 0],
              [half_x, half_y, H / 2], [half_x, -half_y, H / 2], [-half_x, half_y, H / 2], [-half_x, -half_y, H / 2]]
        cuts = "\n".join(f"    d.cmd.solid.cylinder(radius={rh}, height={H}+2, base=[{cx},{cy},-1], axis=\"Z\", operation=\"cut\", targets=[\"Part\"])"
                         for cx, cy, rh in holes)
        cpts = []
        for cx, cy, rh in holes:
            for z in (0, H):
                cpts += [[cx + rh, cy, z], [cx - rh, cy, z], [cx, cy + rh, z], [cx, cy - rh, z]]
        dedup = []
        for q in cpts:
            if q not in dedup:
                dedup.append(q)
        return "part.py", f"""import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.box(length={A}, width={B}, height={H}, corner=[-{half_x},-{half_y},0], body_name="Part")
    d.cmd.solid.fillet(edges={ep}, radius={R})
{cuts}
    d.cmd.solid.chamfer(edges={dedup}, distance={CH}, tangent_chain=False)
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
    if tool in ("xyzcadrs", "xyzcadrs_fuzzyometry"):
        head = "from numba import njit\n" + ("from fuzzyometry import bodies as fzb\n" if tool.endswith("fuzzyometry") else "") + "from xyzcadrs import render_and_save\nimport math\n"
        hole_lines = []
        for cx, cy, rh in holes:
            hole_lines.append(f"    dx = x - ({cx}); dy = y - ({cy}); rr = math.sqrt(dx*dx + dy*dy)")
            hole_lines.append(f"    rz = {rh} + max(0.0, z - ({H}-{CH})) + max(0.0, {CH} - z)")
            hole_lines.append("    if rr <= rz and (-1 <= z <= H+1): return 0")
        hole_lines = "\n".join(hole_lines)
        return "part.py", head + f"""A={A}; B={B}; H={H}; R={R}
AX=A/2.0 - R; AY=B/2.0 - R; AZ=H/2.0 - R
@njit
def field(p):
    x,y,z,par = p
    if x < -A/2-2 or x > A/2+2 or y < -B/2-2 or y > B/2+2 or z < -2 or z > H+2:
        return 0
    qx = abs(x) - AX; qy = abs(y) - AY; qz = abs(z - H/2.0) - AZ
    ox = max(qx, 0.0); oy = max(qy, 0.0); oz = max(qz, 0.0)
    outside = math.sqrt(ox*ox + oy*oy + oz*oz)
    inside = min(max(qx, max(qy, qz)), 0.0)
    if outside + inside - R > 0.0:
        return 0
{hole_lines}
    return 1
render_and_save(field, "out.stl", {res})
"""
    raise ValueError(tool)


CODE_FUN = {"D12_klemmplatte": code_plate}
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
    prev = {}
    if os.path.exists(RES):
        try:
            for rec in json.load(open(RES))["records"]:
                prev[(rec["part"], rec["tool"])] = rec
        except Exception:
            prev = {}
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
            prev[(part_id, tool)] = {"part": part_id, "tool": tool, "base": recs, "variant": rv}
    results = [prev[k] for k in sorted(prev)]
    json.dump({"generated": __import__("datetime").datetime.now().isoformat(timespec="seconds"), "records": results},
              open(RES, "w"), indent=2, ensure_ascii=False)
    print("saved", RES)


if __name__ == "__main__":
    main(sys.argv[1:])
