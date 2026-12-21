"""Assembly engine for real multi-part mechanisms (E17).

Conventions:
- Each mechanism is a Python module that defines PARTS (CadQuery source per part, material,
  colour), BOM/context and a function `states()` returning {state_name: {"poses": {part: {"T":[x,y,z],
  "R":[rx,ry,rz]}}, "vars": {...}}}.
- Parts are built once in their local frame (STL under experiments/asm_runs/<mech>/<part>/).
- A state places parts rigidly; interference between every pair of placed parts is measured with
  exact boolean intersection (manifold3d engine of trimesh) and reported in mm^3.
- Geometric validation + kinematic checks are fully deterministic; mechanics estimates are labeled
  as [ANNAHME] in the docs.
"""
from __future__ import annotations
import json, math, os, shutil, subprocess, sys, time
import numpy as np
import trimesh

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import complex_benchmark as cb
RUN_ROOT = os.path.join(ROOT, "experiments", "asm_runs")
RES_ROOT = os.path.join(ROOT, "experiments", "results")

DENSITY = {"PLA": 1.24, "PETG": 1.27, "Alu": 2.70, "Stahl": 7.85, "Messing": 8.50,
           "Gummi": 1.20, "Polyamid": 1.14, "Bronze": 8.80, "Grauguss": 7.20}


def rot_matrix(deg_xyz):
    rx, ry, rz = [math.radians(a) for a in deg_xyz]
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def pose_matrix(pose):
    T = np.eye(4)
    T[:3, :3] = rot_matrix(pose.get("R", [0, 0, 0]))
    T[:3, 3] = pose.get("T", [0, 0, 0])
    return T


def place(mesh, pose):
    m = mesh.copy()
    m.apply_transform(pose_matrix(pose))
    return m


def part_dir(mech, name):
    return os.path.join(RUN_ROOT, mech, name)


def stl_path(mech, name):
    return os.path.join(part_dir(mech, name), "out.stl")


def build_parts(mech, parts, timeout=180):
    """Write and run the CadQuery source of every part; validate single watertight mesh."""
    out = {}
    for name, spec in parts.items():
        d = part_dir(mech, name)
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, "part.py")
        touched = (not os.path.exists(p)) or open(p).read() != spec["code"]
        if touched:
            open(p, "w").write(spec["code"])
        stl = os.path.join(d, "out.stl")
        if touched or not os.path.exists(stl):
            r = subprocess.run([os.path.join(ROOT, ".venv/bin/python"), "part.py"], cwd=d,
                               capture_output=True, text=True, timeout=timeout)
            if r.returncode != 0:
                out[name] = {"ok": False, "error": (r.stderr or r.stdout)[-400:]}
                print("BUILD FAIL", name, out[name]["error"], flush=True)
                continue
        m = trimesh.load(stl, force="mesh", process=True)
        m, flags, ncomp = cb.clean_and_repair(m)
        ok = bool(m.is_watertight and m.is_winding_consistent and ncomp == 1 and len(m.faces) > 0)
        vol = float(abs(m.volume)) if ok else float("nan")
        out[name] = {"ok": ok, "volume_mm3": round(vol, 1),
                     "mass_g": round(vol * 1e-3 * DENSITY.get(spec.get("material", "PLA"), 1.24), 1),
                     "bbox": [round(float(x), 1) for x in (m.bounds[1] - m.bounds[0])],
                     "triangles": int(len(m.faces)), "components_raw": int(ncomp), "repair": flags, "stl": stl}
        print(f"  built {mech}/{name}: ok={ok} vol={vol:.0f} mm3", flush=True)
    return out


def load_mesh(mech, name):
    m = trimesh.load(stl_path(mech, name), force="mesh", process=True)
    m, _flags, _n = cb.clean_and_repair(m)
    return m


def aabb_overlap(ma, mb, margin=0.02):
    return bool(np.all(ma.bounds[0] - margin <= mb.bounds[1]) and np.all(mb.bounds[0] - margin <= ma.bounds[1]))


def interference(mesh_a, mesh_b):
    """Exact overlap volume (mm^3) via manifold3d boolean."""
    if not aabb_overlap(mesh_a, mesh_b):
        return 0.0
    try:
        inter = trimesh.boolean.intersection([mesh_a, mesh_b], engine="manifold")
        if inter is None or len(getattr(inter, "faces", [])) == 0:
            return 0.0
        return float(abs(inter.volume))
    except Exception:
        return float("nan")


def min_clearance(mesh_a, mesh_b, n_pts=1200, seed=0):
    """Approximate minimum distance (mm) between surfaces: sample vertices of B, signed distance to A."""
    if aabb_overlap(mesh_a, mesh_b, margin=30.0) is False:
        return 99.0
    rng = np.random.default_rng(seed)
    va = mesh_a.vertices
    vb = mesh_b.vertices
    pts = vb if len(vb) <= n_pts else vb[rng.choice(len(vb), n_pts, replace=False)]
    try:
        d = trimesh.proximity.signed_distance(mesh_a, pts)
        # signed_distance > 0 outside, < 0 inside; min distance to surface = min |d|
        return float(np.min(np.abs(d)))
    except Exception:
        return float("nan")


def validate_states(mech, parts, states, allow_contact=(), pair_tol=None):
    """Measure interference for all pairs in all states. Returns dict + overall pass flag."""
    meshes = {name: load_mesh(mech, name) for name in parts}
    allow = set(tuple(sorted(p)) for p in allow_contact)
    ptol = {tuple(sorted(k)): v for k, v in (pair_tol or {}).items()}
    report = {"states": {}, "pass": True, "allowed_contacts": sorted(list(allow)),
              "pair_tolerances_mm3": {f"{k[0]}|{k[1]}": v for k, v in ptol.items()}}
    for sname, st in states.items():
        placed = {name: place(meshes[name], pose) for name, pose in st["poses"].items()}
        bad = []
        inter_vols = {}
        names = sorted(placed)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b = names[i], names[j]
                if tuple(sorted((a, b))) in allow:
                    continue
                v = interference(placed[a], placed[b])
                tol = ptol.get(tuple(sorted((a, b))), 0.05)
                if v is None or math.isnan(v) or v > tol:
                    bad.append({"pair": [a, b], "volume_mm3": None if (v is None or math.isnan(v)) else round(v, 2)})
                elif v > 0:
                    inter_vols[f"{a}|{b}"] = round(v, 4)
        state_vol = float(sum(abs(m.volume) for m in placed.values()))
        bb = np.vstack([p.bounds for p in placed.values()])
        extent = bb.max(axis=0) - bb.min(axis=0)
        report["states"][sname] = {
            "interference_failures": bad, "assembly_volume_mm3": round(state_vol, 1),
            "bbox_mm": [round(float(x), 1) for x in extent],
            "vars": st.get("vars", {}), "checks": st.get("checks", {}),
            "small_overlaps_mm3": inter_vols,
        }
        if bad:
            report["pass"] = False
        print(f"  state {sname}: failures={len(bad)} volume={state_vol:.0f} mm3 bbox={extent.round(1).tolist()}", flush=True)
        for b in bad[:6]:
            print("    FAIL", b, flush=True)
    return report


def save_results(mech, built, val, states, extra=None):
    os.makedirs(RES_ROOT, exist_ok=True)
    out = {"mech": mech, "generated": time.strftime("%Y-%m-%dT%H:%M:%S"),
           "parts": built, "validation": val}
    if extra:
        out.update(extra)
    path = os.path.join(RES_ROOT, f"asm_{mech}.json")
    json.dump(out, open(path, "w"), indent=1, ensure_ascii=False)
    print("saved", path)
    return path


def save_posed_stls(mech, parts, states, out_name=None):
    """Export each state's placed parts as STL files for rendering."""
    base = os.path.join(RUN_ROOT, mech, out_name or "posed")
    meshes = {name: load_mesh(mech, name) for name in parts}
    for sname, st in states.items():
        d = os.path.join(base, sname)
        os.makedirs(d, exist_ok=True)
        for name, pose in st["poses"].items():
            place(meshes[name], pose).export(os.path.join(d, f"{name}.stl"))
    return base
