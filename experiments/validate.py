"""Deterministic validation for AI-CAD experiment artifacts."""
from __future__ import annotations
import csv, io, json, math, os, re
import numpy as np
import trimesh

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_task(task_id):
    with open(os.path.join(ROOT, "experiments", "tasks.json")) as f:
        return json.load(f)[task_id]


def load_mesh(path):
    return trimesh.load(path, force="mesh", process=True)


def thickness_stats(mesh, n_samples=250, seed=0):
    """Approximate local wall thickness by casting rays inward along face normals."""
    try:
        n_faces = len(mesh.faces)
        if n_faces == 0:
            return {"min": 0.0, "p5": 0.0, "median": 0.0, "mean": 0.0, "n": 0}
        areas = np.array(mesh.area_faces, dtype=float, copy=True)
        areas[~np.isfinite(areas)] = 0.0
        prob = areas / areas.sum() if areas.sum() > 0 else None
        rng = np.random.default_rng(seed)
        k = min(n_samples, n_faces)
        idx = rng.choice(n_faces, size=k, replace=False, p=prob)
        normals = np.asarray(mesh.face_normals, dtype=float)
        origins = np.asarray(mesh.triangles_center, dtype=float)[idx] - normals[idx] * 0.02
        dirs = -normals[idx]
        loc, ray_idx, _ = mesh.ray.intersects_location(origins, dirs, multiple_hits=True)
        if len(loc) == 0:
            return {"min": 0.0, "p5": 0.0, "median": 0.0, "mean": 0.0, "n": 0}
        t = np.einsum("ij,ij->i", loc - origins[ray_idx], dirs[ray_idx])
        vals = []
        for r in range(k):
            tr = t[ray_idx == r]
            tr = tr[tr > 0.02]
            if len(tr):
                vals.append(float(tr.min()))
        if not vals:
            return {"min": 0.0, "p5": 0.0, "median": 0.0, "mean": 0.0, "n": 0}
        v = np.array(vals)
        return {
            "min": float(v.min()),
            "p5": float(np.percentile(v, 5)),
            "median": float(np.median(v)),
            "mean": float(v.mean()),
            "n": int(len(v)),
        }
    except Exception as e:  # never let diagnostics crash a run
        return {"error": str(e)[:200], "min": 0.0, "p5": 0.0, "median": 0.0, "mean": 0.0, "n": 0}


def check_osh_files(files: dict):
    """Deterministic OSHW package pre-check (0-8-ish); LLM auditor adds detail in E4."""
    names = set(files.keys())
    lic = files.get("LICENSE", "")
    readme = files.get("README.md", "")
    bom = files.get("BOM.csv", "")
    src = next((k for k in names if k.startswith("part.")), "")
    low = lambda s: s.lower()
    items = {}
    items["license"] = bool(re.search(r"SPDX-License-Identifier|CERN-OHL|TAPR|CC-BY-SA|MIT|GPL|Apache", lic))
    items["purpose"] = len(readme.strip()) >= 80 and bool(
        re.search(r"zweck|purpose|function|funktion|bottle|flaschen|öffner|opener", low(readme))
    )
    items["print_params"] = sum(
        1 for pat in [r"schichth|layer", r"düse|nozzle", r"füllung|infill", r"material|pla|petg|abs"]
        if re.search(pat, low(readme))
    ) >= 3
    try:
        rows = list(csv.reader(io.StringIO(bom.strip())))
        header = [c.strip().lower() for c in rows[0]] if rows else []
        items["bom"] = len(rows) >= 2 and ("part" in header and "qty" in header)
    except Exception:
        items["bom"] = False
    items["source"] = bool(src) and len(files.get(src, "").strip()) > 20
    items["build_instructions"] = bool(
        re.search(r"python|openscad|cadquery|freecad|solidcraft|xyzcad|befehl|command|run", low(readme))
    )
    items["attribution"] = bool(re.search(r"autor|author|urheber|copyright|©|\(c\)", low(readme + "\n" + lic)))
    items["oshw_freedoms"] = bool(re.search(r"open[- ]source|oshw|open hardware|frei|freedom|cern-ohl", low(readme + "\n" + lic)))
    return {"score": sum(items.values()), "max": 8, "items": items}


def validate_mesh(stl_path, task_id, files=None):
    task = load_task(task_id)
    out = {
        "stl_path": stl_path,
        "stl_exists": bool(stl_path and os.path.exists(stl_path) and os.path.getsize(stl_path) > 0),
    }
    if not out["stl_exists"]:
        out.update({"load_ok": False, "valid": False, "spec_ok": False, "printable": False, "functional_ok": False})
        return out
    out["stl_bytes"] = os.path.getsize(stl_path)
    try:
        mesh = load_mesh(stl_path)
    except Exception as e:
        out.update({"load_ok": False, "load_error": str(e)[:300], "spec_ok": False, "printable": False, "functional_ok": False})
        return out
    out["load_ok"] = True
    if not isinstance(mesh, trimesh.Trimesh) or len(mesh.faces) == 0:
        out.update({"valid": False, "spec_ok": False, "printable": False, "functional_ok": False})
        return out

    out["triangles"] = int(len(mesh.faces))
    out["vertices"] = int(len(mesh.vertices))
    out["watertight"] = bool(mesh.is_watertight)
    out["winding_consistent"] = bool(mesh.is_winding_consistent)
    try:
        out["euler_number"] = int(mesh.euler_number)
    except Exception:
        out["euler_number"] = None
    out["degenerate_faces"] = int(np.sum(mesh.area_faces < 1e-10))
    try:
        comps = mesh.split(only_watertight=False)
        out["components"] = int(len(comps))
    except Exception:
        out["components"] = None
    out["volume_mm3"] = float(abs(mesh.volume)) if out["watertight"] else float(abs(mesh.volume))
    ext = mesh.bounds[1] - mesh.bounds[0]
    out["bbox_mm"] = [float(x) for x in ext]
    ref_bbox = np.array(task["bbox_ref_mm"], dtype=float)
    out["bbox_err_mm"] = float(np.max(np.abs(ext - ref_bbox)))
    out["bbox_ok"] = bool(out["bbox_err_mm"] <= task.get("bbox_tol_mm", 1.5))
    ref_vol = float(task["volume_ref_mm3"])
    out["volume_ref_mm3"] = ref_vol
    out["volume_err_rel"] = float(abs(out["volume_mm3"] - ref_vol) / ref_vol)
    out["volume_ok"] = bool(out["volume_err_rel"] <= task.get("volume_tol", 0.10))

    # Spec probes (point-in-mesh)
    probes = task.get("probes", [])
    failed = []
    correct = 0
    if probes and out["watertight"]:
        pts = np.array([p["p"] for p in probes], dtype=float)
        try:
            inside = mesh.contains(pts)
            for p, ins in zip(probes, inside):
                want_solid = p["want"] == "solid"
                if bool(ins) == want_solid:
                    correct += 1
                else:
                    failed.append({"p": p["p"], "want": p["want"], "got": "solid" if ins else "void", "note": p.get("note", "")})
        except Exception as e:
            out["probe_error"] = str(e)[:200]
            failed = [{"p": p["p"], "want": p["want"], "got": "error", "note": p.get("note", "")} for p in probes]
    else:
        failed = [{"p": p["p"], "want": p["want"], "got": "unvalidated", "note": p.get("note", "")} for p in probes]
    out["probes_total"] = len(probes)
    out["probes_correct"] = correct
    out["probe_acc"] = (correct / len(probes)) if probes else None
    out["failed_probes"] = failed[:12]
    out["probe_ok"] = bool(probes) and correct == len(probes)

    # Printability proxies
    try:
        nz = mesh.face_normals[:, 2]
        centroids = mesh.triangles_center
        areas = mesh.area_faces
        zmin = float(mesh.bounds[0][2])
        mask = (nz < -math.cos(math.radians(45))) & (centroids[:, 2] > zmin + 0.25)
        out["overhang_frac"] = float(areas[mask].sum() / areas.sum()) if areas.sum() > 0 else 0.0
        out["overhang_area_mm2"] = float(areas[mask].sum())
    except Exception as e:
        out["overhang_frac"] = 1.0
        out["overhang_area_mm2"] = None
        out["overhang_error"] = str(e)[:200]
    th = thickness_stats(mesh)
    out["thickness"] = th
    out["min_thickness_mm"] = float(th.get("p5", 0.0))
    out["fits_volume"] = bool(
        ext[0] <= 220 and ext[1] <= 220 and ext[2] <= 250
    )
    out["printable"] = bool(
        out["watertight"]
        and out["winding_consistent"]
        and out["components"] == 1
        and out["overhang_frac"] <= 0.30
        and out["min_thickness_mm"] >= 1.0
        and out["fits_volume"]
    )
    out["spec_ok"] = bool(
        out["watertight"]
        and out["components"] == 1
        and out["bbox_ok"]
        and out["volume_ok"]
        and out["probe_ok"]
    )
    out["functional_ok"] = bool(out["spec_ok"] and out["printable"])
    if files is not None:
        out["osh_det"] = check_osh_files(files)
    return out


if __name__ == "__main__":
    import sys
    p = sys.argv[1]
    tid = sys.argv[2]
    print(json.dumps(validate_mesh(p, tid), indent=2, ensure_ascii=False))
