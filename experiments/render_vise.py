"""Render figures for E17 assemblies from posed STL files."""
from __future__ import annotations
import os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import assembly_engine as ae
import render_assembly as ra
import asm_vise


def state_tiles(mech, module, states, out_path, title, subtitle, foot, cols=2, cell=(900, 650), explode=None):
    base = ae.save_posed_stls(mech, module.PARTS, states)
    items_meta = module.PART_META
    tiles = []
    files = []
    for sname in states:
        d = os.path.join(base, sname)
        fl = []
        for name in states[sname]["poses"]:
            stl = os.path.join(d, f"{name}.stl")
            if os.path.exists(stl):
                fl.append((stl, items_meta[name][2]))
        files.append((sname, fl))
    all_bounds = []
    import trimesh
    for sname, fl in files:
        for stl, _ in fl:
            m = trimesh.load(stl, force="mesh", process=True)
            all_bounds.append(m.bounds)
    bb = np.vstack(all_bounds)
    ext = bb.max(axis=0) - bb.min(axis=0)
    bounds = ((bb[:, 0].min(), bb[:, 0].max()), (bb[:, 1].min(), bb[:, 1].max()), (bb[:, 2].min(), bb[:, 2].max()))
    for sname, fl in files:
        img = ra.render_multi(fl, bounds=bounds, size=cell, direction=(0.9, -1.5, 0.85))
        lbl = states[sname].get("label", sname)
        tiles.append((lbl, img))
    return ra.compose_grid(tiles, cols, out_path, title=title, subtitle=subtitle, foot=foot, cell=cell)


def main():
    st = asm_vise.make_states()
    st2 = {}
    for k, v in st.items():
        kk = k.replace("closed_0mm", "Geschlossen (s=0 mm)").replace("mid_30mm", "Halb offen (s=30 mm)").replace("open_60mm", "Offen (s=60 mm)")
        st2[k] = dict(v)
        st2[k]["label"] = kk
    # Exploded view
    s = 30.0
    xf = asm_vise.x_face(s)
    ex = {
        "grundkoerper": {"T": [0, 0, 0]},
        "mutter": {"T": [-121, 65, 47]},
        "backe_fest": {"T": [-130, 0, 34], "R": [0, 0, 180]},
        "schraube_f1": {"T": [-133, 30, 54], "R": [0, 0, 180]},
        "schraube_f2": {"T": [-133, -30, 54], "R": [0, 0, 180]},
        "fuehrungsstange_1": {"T": [-125, 78, 22]},
        "fuehrungsstange_2": {"T": [-125, -78, 22]},
        "bewegliche_backe": {"T": [xf + 55, 0, 14.2]},
        "backe_bew": {"T": [xf + 100, 0, 34]},
        "schraube_m1": {"T": [xf + 100 - 1.6, 30, 54]},
        "schraube_m2": {"T": [xf + 100 - 1.6, -30, 54]},
        "spindel": {"T": [xf + 55, 0, 47]},
        "handgriff": {"T": [xf + 95, 0, 47]},
    }
    st2["exploded"] = {"poses": ex, "label": "Explosionsdarstellung"}
    st2["closed_0mm"]["poses"] = st["closed_0mm"]["poses"]
    out = state_tiles("vise", asm_vise, st2,
                      os.path.join(ROOT, "publication", "figures", "fig_e17_vise.png"),
                      "E17 Schraubstock (13 Teile) — drei Zustände + Explosionsdarstellung",
                      "Identische Teile in allen Zuständen; Klemmbacken, Führungsstangen, TR16×4-Spindel, Mutter, Handgriff, 4 Schrauben; Kollisionsprüfung per Boolescher Schnitt (0 Fehler in allen Zuständen).",
                      "Befund: Interferenz 0 mm³ in jedem Zustand; Gewindeumschlingung 16 mm (4 Gänge) konstant; Freigang 0,15–0,4 mm an allen Gleitstellen; Spindelspitze bei s=0 im Schutzrohr. Details: docs/ASSEMBLY_VISE.md",
                      cols=2, cell=(900, 650))
    print("done", out)


if __name__ == "__main__":
    main()
