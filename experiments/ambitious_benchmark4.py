"""E16 part 4: D11 Evolventen-Stirnzahnrad (echte Evolventenflanken, alpha=20 deg).

The tooth profile is NOT simplified (no stepped teeth as in D4): every tool builds the
same tooth contour from the involute equation
    r_p = m*N/2, r_b = r_p*cos(alpha), r_t = r_p + m, r_f = r_p - 1.25*m
    inv(t) = tan(t) - t
    phi(r) = pi/(2N) + inv(alpha) - inv(acos(r_b / r))     (half-angle of the tooth at radius r)
    flank point at radius r:  (r*cos(theta_k -/+ phi(r)), r*sin(theta_k -/+ phi(r)))
OpenSCAD/CadQuery/build123d/FreeCAD/SolidCraft extrude the same point contour in B-Rep/sketch form;
xyzcadrs renders the analytic implicit field with the same phi(r) equation; xyzcadrs+fuzzyometry
uses the identical field (fuzzy SDF blending is only needed for organic shapes).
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
RES = os.path.join(ROOT, "experiments", "results", "ambitious_benchmark4.json")

EV = dict(M=3.0, N=15, ALPHA=20.0, T=12.0, H=26.0, HUB_R=10.0, BORE_R=5.0, KEY_W=4.0,
          KEY_EXT=7.0, HOLE_R=2.4, HOLE_RAD=16.0, NHOLES=6, NSAMP=7, NROOT=2)


def ev_dims(p):
    a = math.radians(p["ALPHA"])
    rp = p["M"] * p["N"] / 2.0
    return rp, rp + p["M"], rp - 1.25 * p["M"], rp * math.cos(a)


def involute_profile(p):
    """Same contour for every tool: root arc -> base-radial -> involute flank -> tip ->
    involute flank -> radial -> root arc -> next tooth."""
    a = math.radians(p["ALPHA"])
    rp, rt, rf, rb = ev_dims(p)
    inv_a = math.tan(a) - a
    psi_p = math.pi / (2.0 * p["N"])
    phi_root = psi_p + inv_a

    def phi(r):
        ar = math.acos(min(1.0, rb / r))
        return psi_p + inv_a - (math.tan(ar) - ar)

    step = 2.0 * math.pi / p["N"]
    rs = np.linspace(rb, rt, p["NSAMP"])
    pts = []
    for k in range(p["N"]):
        th = k * step
        pts.append((rf * math.cos(th - phi_root), rf * math.sin(th - phi_root)))
        for r in rs:
            ph = phi(r)
            pts.append((r * math.cos(th - ph), r * math.sin(th - ph)))
        for r in rs[::-1]:
            ph = phi(r)
            pts.append((r * math.cos(th + ph), r * math.sin(th + ph)))
        pts.append((rf * math.cos(th + phi_root), rf * math.sin(th + phi_root)))
        th_next = (k + 1) * step
        for q in np.linspace(th + phi_root, th_next - phi_root, p["NROOT"] + 2)[1:-1]:
            pts.append((rf * math.cos(q), rf * math.sin(q)))
    return pts


def poly_area(pts):
    x = np.array([q[0] for q in pts]); y = np.array([q[1] for q in pts])
    return float(0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))))


def _keyway_area(p):
    ys = np.linspace(-p["KEY_W"] / 2, p["KEY_W"] / 2, 4001)
    return float(np.trapezoid(np.maximum(0.0, p["KEY_EXT"] - np.sqrt(np.maximum(0.0, p["BORE_R"] ** 2 - ys ** 2))), ys))


def ev_vol(p):
    pi = math.pi
    area = poly_area(involute_profile(p))
    return (area * p["T"] + pi * p["HUB_R"] ** 2 * (p["H"] - p["T"])
            - pi * p["BORE_R"] ** 2 * p["H"] - _keyway_area(p) * p["H"]
            - p["NHOLES"] * pi * p["HOLE_R"] ** 2 * p["T"])


def ev_bbox(p):
    pts = involute_profile(p)
    xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
    return [float(max(xs) - min(xs)), float(max(ys) - min(ys)), float(p["H"])]


EV_VAR = dict(EV, N=17)
PARTS = {
    "D11_evolventenzahnrad": {
        "title": "D11 Evolventen-Stirnzahnrad (echte Evolventenflanken, α=20°)", "short": "D11 Evolventenrad",
        "discipline": "Antriebstechnik / Evolventenverzahnung",
        "desc": "Stirnzahnrad aus der Evolventen-Gleichung: Modul 3, N=15, α=20°, Breite 12, Nabe Ø20×26, Bohrung Ø10 mit Passfeder-Nut, 6 Leichtbaulöcher; Flanken über inv(α_r)=tan(α_r)−α_r — je Tool idiomatisch: BSpline (CadQuery/build123d/FreeCAD), natives gear.insert (SolidCraft), Polygon (OpenSCAD), implizites Feld (xyzcadrs)",
        "base": EV, "variant": EV_VAR,
        "bbox": ev_bbox(EV), "bbox_variant": ev_bbox(EV_VAR),
        "vol": ev_vol(EV), "vol_variant": ev_vol(EV_VAR),
        "res": 0.4, "vol_tol": 0.05,
        "probes": [
            {"p": [0, 0, 20], "want": "void", "note": "Bohrung"},
            {"p": [6, 0, 20], "want": "void", "note": "Passfeder-Nut"},
            {"p": [8, 0, 18], "want": "solid", "note": "Nabe"},
            {"p": [8, 0, 6], "want": "solid", "note": "Radkörper innen"},
            {"p": [24, 0, 6], "want": "solid", "note": "Zahn 0° (Evolventenflanke)"},
            {"p": [21.52, 4.57, 6], "want": "void", "note": "Zahnlücke 12°"},
            {"p": [26, 0, 6], "want": "void", "note": "über Zahnkopf"},
            {"p": [16, 0, 6], "want": "void", "note": "Leichtbauloch"},
            {"p": [0, 16, 6], "want": "solid", "note": "Radkörper zwischen Löchern"},
            {"p": [0, 0, 28], "want": "void", "note": "über Nabe"},
            {"p": [0, 0, -2], "want": "void", "note": "unten"},
            {"p": [35, 0, 6], "want": "void", "note": "außen"},
        ],
    },
}


def code_ev(tool, p, res):
    M, N, ALPHA, T, H = p["M"], p["N"], p["ALPHA"], p["T"], p["H"]
    HUB_R, BORE_R, KEY_W, KEY_EXT = p["HUB_R"], p["BORE_R"], p["KEY_W"], p["KEY_EXT"]
    HOLE_R, HOLE_RAD, NH = p["HOLE_R"], p["HOLE_RAD"], p["NHOLES"]
    rp, rt, rf, rb = ev_dims(p)
    a = math.radians(ALPHA)
    inv_a = math.tan(a) - a
    psi_p = math.pi / (2.0 * N)
    pts = involute_profile(p)
    pt_lines = ",\n    ".join(f"[{x:.4f}, {y:.4f}]" for x, y in pts)
    py_pts = "[" + ",".join(f"({x:.4f},{y:.4f})" for x, y in pts) + "]"
    if tool == "openscad":
        return "part.scad", f"""$fn=64;
pts = [
    {pt_lines}
];
difference() {{
  union() {{
    linear_extrude(height={T}) polygon(points=pts);
    cylinder(h={H}, r={HUB_R});
  }}
  translate([0,0,-1]) cylinder(h={H}+2, r={BORE_R});
  translate([0,-{KEY_W}/2,-1]) cube([{KEY_EXT}, {KEY_W}, {H}+2]);
  for (k=[0:{NH}-1]) translate([{HOLE_RAD}*cos(k*360/{NH}), {HOLE_RAD}*sin(k*360/{NH}), -1]) cylinder(h={T}+2, r={HOLE_R});
}}
"""
    if tool == "cadquery":
        return "part.py", f"""import cadquery as cq, math
M={M}; N={N}; ALPHA={ALPHA}; T={T}; H={H}; HUB_R={HUB_R}; BORE_R={BORE_R}
KW={KEY_W}; KE={KEY_EXT}; HOLE_R={HOLE_R}; HOLE_RAD={HOLE_RAD}; NH={NH}; NSAMP={p['NSAMP']}
a = math.radians(ALPHA)
rp = M*N/2.0; rt = rp + M; rf = rp - 1.25*M; rb = rp*math.cos(a)
inv_a = math.tan(a) - a; psi_p = math.pi/(2.0*N); phi_root = psi_p + inv_a
def phi(r):
    ar = math.acos(min(1.0, rb/r))
    return psi_p + inv_a - (math.tan(ar) - ar)
rs = [rb + (rt-rb)*i/(NSAMP-1) for i in range(NSAMP)]
edges = []
for k in range(N):
    th = 2*math.pi*k/N; thn = 2*math.pi*(k+1)/N
    pl = [cq.Vector(r*math.cos(th-phi(r)), r*math.sin(th-phi(r)), 0) for r in rs]
    pr = [cq.Vector(r*math.cos(th+phi(r)), r*math.sin(th+phi(r)), 0) for r in rs]
    p0 = cq.Vector(rf*math.cos(th-phi_root), rf*math.sin(th-phi_root), 0)
    p1 = cq.Vector(rf*math.cos(th+phi_root), rf*math.sin(th+phi_root), 0)
    q0 = cq.Vector(rf*math.cos(thn-phi_root), rf*math.sin(thn-phi_root), 0)
    pmid = cq.Vector(rt*math.cos(th), rt*math.sin(th), 0)
    am = 0.5*(th+phi_root + thn-phi_root)
    qmid = cq.Vector(rf*math.cos(am), rf*math.sin(am), 0)
    edges.append(cq.Edge.makeLine(p0, pl[0]))
    edges.append(cq.Edge.makeSpline(pl))
    edges.append(cq.Edge.makeThreePointArc(pl[-1], pmid, pr[-1]))
    edges.append(cq.Edge.makeSpline(pr[::-1]))
    edges.append(cq.Edge.makeLine(pr[0], p1))
    edges.append(cq.Edge.makeThreePointArc(p1, qmid, q0))
part = cq.Solid.extrudeLinear(cq.Wire.assembleEdges(edges), [], cq.Vector(0,0,T))
part = part.fuse(cq.Solid.makeCylinder({HUB_R},{H},cq.Vector(0,0,0),cq.Vector(0,0,1)))
part = part.cut(cq.Solid.makeCylinder({BORE_R},{H}+2,cq.Vector(0,0,-1),cq.Vector(0,0,1)))
part = part.cut(cq.Solid.makeBox({KEY_EXT},{KEY_W},{H}+2,cq.Vector(0,-{KEY_W}/2,-1)))
for k in range({NH}):
    ang = math.radians(k*360.0/{NH})
    part = part.cut(cq.Solid.makeCylinder({HOLE_R},{T}+2,cq.Vector({HOLE_RAD}*math.cos(ang),{HOLE_RAD}*math.sin(ang),-1),cq.Vector(0,0,1)))
part = part.clean()
cq.exporters.export(part,"out.stl")
"""
    if tool == "build123d":
        return "part.py", f"""from build123d import *
import math
M={M}; N={N}; ALPHA={ALPHA}; T={T}; H={H}; HUB_R={HUB_R}; BORE_R={BORE_R}
KW={KEY_W}; KE={KEY_EXT}; HOLE_R={HOLE_R}; HOLE_RAD={HOLE_RAD}; NH={NH}; NSAMP={p['NSAMP']}
a = math.radians(ALPHA)
rp = M*N/2.0; rt = rp + M; rf = rp - 1.25*M; rb = rp*math.cos(a)
inv_a = math.tan(a) - a; psi_p = math.pi/(2.0*N); phi_root = psi_p + inv_a
def phi(r):
    ar = math.acos(min(1.0, rb/r))
    return psi_p + inv_a - (math.tan(ar) - ar)
rs = [rb + (rt-rb)*i/(NSAMP-1) for i in range(NSAMP)]
edges = []
for k in range(N):
    th = 2*math.pi*k/N; thn = 2*math.pi*(k+1)/N
    pl = [(r*math.cos(th-phi(r)), r*math.sin(th-phi(r)), 0) for r in rs]
    pr = [(r*math.cos(th+phi(r)), r*math.sin(th+phi(r)), 0) for r in rs]
    p0 = (rf*math.cos(th-phi_root), rf*math.sin(th-phi_root), 0)
    p1 = (rf*math.cos(th+phi_root), rf*math.sin(th+phi_root), 0)
    q0 = (rf*math.cos(thn-phi_root), rf*math.sin(thn-phi_root), 0)
    pmid = (rt*math.cos(th), rt*math.sin(th), 0)
    am = 0.5*(th+phi_root + thn-phi_root)
    qmid = (rf*math.cos(am), rf*math.sin(am), 0)
    edges.append(Edge.make_line(p0, pl[0]))
    edges.append(Edge.make_spline(pl))
    edges.append(Edge.make_three_point_arc(pl[-1], pmid, pr[-1]))
    edges.append(Edge.make_spline(pr[::-1]))
    edges.append(Edge.make_line(pr[0], p1))
    edges.append(Edge.make_three_point_arc(p1, qmid, q0))
wire = Wire.combine(edges)[0]
part = extrude(Face(wire), amount=T)
part += Cylinder({HUB_R},{H},align=(Align.CENTER,Align.CENTER,Align.MIN))
part -= Pos(0,0,-1) * Cylinder({BORE_R},{H}+2,align=(Align.CENTER,Align.CENTER,Align.MIN))
part -= Pos(0,-{KEY_W}/2,-1) * Box({KEY_EXT},{KEY_W},{H}+2,align=(Align.MIN,Align.MIN,Align.MIN))
for k in range({NH}):
    ang = math.radians(k*360.0/{NH})
    part -= Pos({HOLE_RAD}*math.cos(ang),{HOLE_RAD}*math.sin(ang),-1) * Cylinder({HOLE_R},{T}+2,align=(Align.CENTER,Align.CENTER,Align.MIN))
part = part.clean()
export_stl(part,"out.stl")
"""
    if tool == "freecad":
        return "part.py", f"""import FreeCAD as App, Part, math
M={M}; N={N}; ALPHA={ALPHA}; T={T}; H={H}; HUB_R={HUB_R}; BORE_R={BORE_R}
KW={KEY_W}; KE={KEY_EXT}; HOLE_R={HOLE_R}; HOLE_RAD={HOLE_RAD}; NH={NH}; NSAMP={p['NSAMP']}
a = math.radians(ALPHA)
rp = M*N/2.0; rt = rp + M; rf = rp - 1.25*M; rb = rp*math.cos(a)
inv_a = math.tan(a) - a; psi_p = math.pi/(2.0*N); phi_root = psi_p + inv_a
def phi(r):
    ar = math.acos(min(1.0, rb/r))
    return psi_p + inv_a - (math.tan(ar) - ar)
rs = [rb + (rt-rb)*i/(NSAMP-1) for i in range(NSAMP)]
edges = []
for k in range(N):
    th = 2*math.pi*k/N; thn = 2*math.pi*(k+1)/N
    pl = [App.Vector(r*math.cos(th-phi(r)), r*math.sin(th-phi(r)), 0) for r in rs]
    pr = [App.Vector(r*math.cos(th+phi(r)), r*math.sin(th+phi(r)), 0) for r in rs]
    p0 = App.Vector(rf*math.cos(th-phi_root), rf*math.sin(th-phi_root), 0)
    p1 = App.Vector(rf*math.cos(th+phi_root), rf*math.sin(th+phi_root), 0)
    q0 = App.Vector(rf*math.cos(thn-phi_root), rf*math.sin(thn-phi_root), 0)
    phi_t = phi(rt)
    edges.append(Part.makeLine(p0, pl[0]))
    bs = Part.BSplineCurve(); bs.interpolate(pl); edges.append(bs.toShape())
    edges.append(Part.ArcOfCircle(Part.Circle(App.Vector(0,0,0),App.Vector(0,0,1),rt), th-phi_t, th+phi_t).toShape())
    bs2 = Part.BSplineCurve(); bs2.interpolate(pr[::-1]); edges.append(bs2.toShape())
    edges.append(Part.makeLine(pr[0], p1))
    edges.append(Part.ArcOfCircle(Part.Circle(App.Vector(0,0,0),App.Vector(0,0,1),rf), th+phi_root, thn-phi_root).toShape())
gear = Part.Face(Part.Wire(edges)).extrude(App.Vector(0,0,T))
part = gear.fuse(Part.makeCylinder({HUB_R},{H},App.Vector(0,0,0),App.Vector(0,0,1)))
part = part.cut(Part.makeCylinder({BORE_R},{H}+2,App.Vector(0,0,-1),App.Vector(0,0,1)))
part = part.cut(Part.makeBox({KEY_EXT},{KEY_W},{H}+2,App.Vector(0,-{KEY_W}/2,-1)))
for k in range({NH}):
    ang = math.radians(k*360.0/{NH})
    part = part.cut(Part.makeCylinder({HOLE_R},{T}+2,App.Vector({HOLE_RAD}*math.cos(ang),{HOLE_RAD}*math.sin(ang),-1),App.Vector(0,0,1)))
part = part.removeSplitter()
part.exportStl("out.stl")
"""
    if tool == "solidcraft":
        return "part.py", f"""import os, math
import solidcraft as sc
with sc.session() as d:
    r = d.cmd.gear.insert(module={M}, teeth={N}, pressure_angle={ALPHA}, face_width={T},
                          profile_shift=0, backlash=0, flank_points=32, clearance=0.25)
    body = "Body1"
    d.cmd.solid.cylinder(radius={HUB_R}, height={H}, base=[0,0,0], axis="Z", operation="join", targets=[body])
    d.cmd.solid.cylinder(radius={BORE_R}, height={H}+2, base=[0,0,-1], axis="Z", operation="cut", targets=[body])
    d.cmd.solid.box(length={KEY_EXT}, width={KEY_W}, height={H}+2, corner=[0,-{KEY_W}/2,-1], operation="cut", targets=[body])
    for k in range({NH}):
        ang = math.radians(k*360.0/{NH})
        d.cmd.solid.cylinder(radius={HOLE_R}, height={T}+2, base=[{HOLE_RAD}*math.cos(ang),{HOLE_RAD}*math.sin(ang),-1], axis="Z", operation="cut", targets=[body])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
"""
    if tool in ("xyzcadrs", "xyzcadrs_fuzzyometry"):
        head = "from numba import njit\n" + ("from fuzzyometry import bodies as fzb\n" if tool.endswith("fuzzyometry") else "") + "from xyzcadrs import render_and_save\nimport math\n"
        return "part.py", head + f"""RT={rt}; RF={rf}; RB={rb}; T={T}; H={H}; HUB_R={HUB_R}; BORE_R={BORE_R}
KW={KEY_W}; KE={KEY_EXT}; HOLE_R={HOLE_R}; HOLE_RAD={HOLE_RAD}; NH={NH}; N={N}
PSI_P={psi_p:.12f}; INV_A={inv_a:.12f}; STEP=6.283185307179586/{N}; HALF_STEP=3.141592653589793/{N}
@njit
def field(p):
    x,y,z,par = p
    if x < -RT-2 or x > RT+2 or y < -RT-2 or y > RT+2 or z < -2 or z > H+2:
        return 0
    r2 = x*x + y*y
    r = math.sqrt(r2)
    solid = False
    if 0 <= z <= T:
        if r <= RF:
            solid = True
        elif r <= RT:
            ar = math.acos(min(1.0, RB/r))
            phi = PSI_P + INV_A - (math.tan(ar) - ar)
            a = math.atan2(y, x)
            kk = math.floor(a / STEP + 0.5)
            loc = a - kk * STEP
            if abs(loc) <= phi:
                solid = True
    if (not solid) and (r <= HUB_R) and (0 <= z <= H):
        solid = True
    if not solid:
        return 0
    if (r <= BORE_R) and (-1 <= z <= H+1):
        return 0
    if (0 <= x <= KE) and (abs(y) <= KW/2) and (-1 <= z <= H+1):
        return 0
    if (0 <= z <= T+1):
        for k in range(NH):
            a = k * 6.283185307179586 / NH
            cx = HOLE_RAD*math.cos(a); cy = HOLE_RAD*math.sin(a)
            if (x-cx)*(x-cx) + (y-cy)*(y-cy) <= HOLE_R*HOLE_R:
                return 0
    return 1
render_and_save(field, "out.stl", {res})
"""
    raise ValueError(tool)


CODE_FUN = {"D11_evolventenzahnrad": code_ev}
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
