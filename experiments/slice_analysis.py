"""N1: lightweight layer-wise FDM printability analysis (virtual slicer) for E16 STLs.

For every STL (base geometry, first repeat) we slice horizontal cross-sections every dz=0.2 mm:
- exact cross-section area (shapely) and raster mask (pitch 0.25 mm)
- first-layer contact area, per-layer islands
- unsupported area per layer (material farther than dz from the layer below -> >45 deg overhang),
  split into bridges (unsupported component max inscribed radius < 5 mm) and true overhangs
- thin-area fraction (local thickness 2*EDT < 1.0 mm) and minimal maximum inscribed thickness
- downward-facing overhang surface area (face normal n_z < -cos45) for cross-check
- filament length at 100 % infill: volume / (0.4 mm * 0.2 mm)

Deliberately a proxy (no G-code, no real slicer): results are [EIGENE ERKENNTNIS] measurements on
the STL mesh; printability interpretation remains a model assumption.
"""
from __future__ import annotations
import json, math, os, sys, time
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
import trimesh
import shapely

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import ambitious_benchmark as ab
import ambitious_benchmark2 as ab2
import ambitious_benchmark3 as ab3
import ambitious_benchmark4 as ab4
import ambitious_benchmark5 as ab5

RUN_DIR = os.path.join(ROOT, "experiments", "ambitious_runs")
OUT = os.path.join(ROOT, "experiments", "results", "n1_slice.json")
PITCH = 0.25
DZ = 0.2
THIN_MM = 1.0
BRIDGE_R = 5.0
PARTS = {**ab.PARTS, **ab2.PARTS, **ab3.PARTS, **ab4.PARTS, **ab5.PARTS}
_r = int(round(0.5 * THIN_MM / PITCH))
_gy, _gx = np.mgrid[-_r:_r + 1, -_r:_r + 1]
DISK = (_gx * _gx + _gy * _gy) <= _r * _r


def section_polys_world(mesh, z):
    sec = mesh.section(plane_origin=[0.0, 0.0, float(z)], plane_normal=[0.0, 0.0, 1.0])
    if sec is None:
        return []
    p2, to3 = sec.to_2D() if hasattr(sec, "to_2D") else sec.to_planar()
    polys = list(p2.polygons_full)

    def tf(arr):
        arr = np.asarray(arr, dtype=float)
        X = to3[0, 0] * arr[:, 0] + to3[0, 1] * arr[:, 1] + to3[0, 3]
        Y = to3[1, 0] * arr[:, 0] + to3[1, 1] * arr[:, 1] + to3[1, 3]
        return np.column_stack([X, Y])

    return [shapely.transform(p, tf) for p in polys]


def polys_mask(polys, xmin, ymin, nx, ny):
    img = Image.new("1", (nx, ny), 0)
    dr = ImageDraw.Draw(img)
    for poly in polys:
        ext = [((x - xmin) / PITCH, (y - ymin) / PITCH) for x, y in poly.exterior.coords]
        dr.polygon(ext, fill=1)
        for hole in poly.interiors:
            hpts = [((x - xmin) / PITCH, (y - ymin) / PITCH) for x, y in hole.coords]
            dr.polygon(hpts, fill=0)
    return np.array(img, dtype=bool)


def analyze_stl(stl):
    mesh = trimesh.load(stl, force="mesh", process=True)
    if not isinstance(mesh, trimesh.Trimesh) or len(mesh.faces) == 0:
        return {"stl": stl, "load_ok": False}
    zmin, zmax = float(mesh.bounds[0][2]), float(mesh.bounds[1][2])
    xmin, ymin = float(mesh.bounds[0][0]) - 2 * PITCH, float(mesh.bounds[0][1]) - 2 * PITCH
    xmax, ymax = float(mesh.bounds[1][0]) + 2 * PITCH, float(mesh.bounds[1][1]) + 2 * PITCH
    nx = int(math.ceil((xmax - xmin) / PITCH))
    ny = int(math.ceil((ymax - ymin) / PITCH))
    n_layers = max(1, int(round((zmax - zmin) / DZ)))
    zs = zmin + (np.arange(n_layers) + 0.5) * DZ
    prev = None
    areas = []
    unsupported_total = 0.0
    bridge_total = 0.0
    overhang_total = 0.0
    thin_total = 0.0
    first_area = 0.0
    max_islands = 0
    min_tmax = None
    slices_with_layers_missing = 0
    for i, z in enumerate(zs):
        try:
            polys = section_polys_world(mesh, z)
        except Exception:
            polys = []
        area = float(sum(p.area for p in polys))
        if area <= 1e-6:
            slices_with_layers_missing += 1
            prev = None
            areas.append(0.0)
            continue
        areas.append(area)
        if i == 0:
            first_area = area
        mask = polys_mask(polys, xmin, ymin, nx, ny)
        apx = float(mask.sum()) * PITCH * PITCH
        edt = ndimage.distance_transform_edt(mask) * PITCH
        if mask.any():
            tmax = 2.0 * float(edt.max())
            min_tmax = tmax if min_tmax is None else min(min_tmax, tmax)
            opened = ndimage.binary_opening(mask, structure=DISK)
            thin_total += float((mask & ~opened).sum()) * PITCH * PITCH
        lab, n_isl = ndimage.label(mask)
        max_islands = max(max_islands, int(n_isl))
        if prev is not None and prev.any():
            dil = ndimage.binary_dilation(prev, iterations=1)
            uns = mask & ~dil
            if uns.any():
                ulab, un = ndimage.label(uns)
                uedt = ndimage.distance_transform_edt(uns) * PITCH
                for k in range(1, un + 1):
                    comp = ulab == k
                    a_comp = float(comp.sum()) * PITCH * PITCH
                    unsupported_total += a_comp
                    if float(uedt[comp].max()) < BRIDGE_R:
                        bridge_total += a_comp
                    else:
                        overhang_total += a_comp
        prev = mask
    total_area = float(sum(areas))
    # downward-facing surface overhang (normal more than 45 deg below horizontal)
    ang = np.arccos(np.clip(np.abs(mesh.face_normals[:, 2]), 0, 1))
    over_faces = mesh.face_normals[:, 2] < -math.cos(math.radians(45))
    surface_overhang = float((mesh.area_faces[over_faces] * np.abs(mesh.face_normals[over_faces, 2])).sum())
    return {
        "stl": stl, "load_ok": True, "triangles": int(len(mesh.faces)),
        "volume_mm3": float(mesh.volume), "height_mm": zmax - zmin,
        "n_layers": n_layers, "missing_layers": int(slices_with_layers_missing),
        "first_layer_area_mm2": round(first_area, 1),
        "max_islands": int(max_islands),
        "unsupported_area_mm2": round(unsupported_total, 1),
        "bridge_area_mm2": round(bridge_total, 1),
        "overhang_area_mm2": round(overhang_total, 1),
        "unsupported_frac_of_total_area": round(unsupported_total / total_area, 4) if total_area else None,
        "surface_overhang_area_mm2": round(surface_overhang, 1),
        "thin_area_mm2": round(thin_total, 1),
        "thin_frac_of_total_area": round(thin_total / total_area, 4) if total_area else None,
        "min_max_inscribed_mm": round(min_tmax, 2) if min_tmax is not None else None,
        "filament_mm_100pct": round(abs(float(mesh.volume)) / (0.4 * 0.2), 0),
    }


def main():
    only = sys.argv[1:]
    out = {}
    if os.path.exists(OUT):
        try:
            out = json.load(open(OUT))
        except Exception:
            out = {}
    for part_id, spec in PARTS.items():
        if only and part_id not in only:
            continue
        for tool in ("openscad", "cadquery", "build123d", "freecad", "solidcraft", "xyzcadrs", "xyzcadrs_fuzzyometry"):
            key = f"{part_id}/{tool}"
            stl = os.path.join(RUN_DIR, part_id, tool, "base_0", "out.stl")
            if not os.path.exists(stl):
                continue
            t0 = time.time()
            rec = analyze_stl(stl)
            rec["sec"] = round(time.time() - t0, 2)
            rec["part"], rec["tool"] = part_id, tool
            out[key] = rec
            print(f"{key:45s} vol={rec.get('volume_mm3',0):9.1f} first={rec.get('first_layer_area_mm2')} "
                  f"unsup={rec.get('unsupported_area_mm2')} (ov={rec.get('overhang_area_mm2')}, br={rec.get('bridge_area_mm2')}) "
                  f"thin={rec.get('thin_frac_of_total_area')} tmin={rec.get('min_max_inscribed_mm')} "
                  f"islands={rec.get('max_islands')} t={rec['sec']}s", flush=True)
    json.dump(out, open(OUT, "w"), indent=1, ensure_ascii=False)
    print("saved", OUT, len(out), "records")


if __name__ == "__main__":
    main()
