"""Render figure for E17-A3 two-stage helical gearbox."""
from __future__ import annotations
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import assembly_engine as ae
import render_assembly as ra
import asm_gearbox as gb
from PIL import Image


def items_for(poses, colors, hide=()):
    base = os.path.join(ae.RUN_ROOT, "gearbox", "posed", "tmp")
    os.makedirs(base, exist_ok=True)
    out = []
    for name, pose in poses.items():
        if name in hide:
            continue
        stl = ae.stl_path("gearbox", name)
        m = ae.place(ae.load_mesh("gearbox", name), pose)
        p = os.path.join(base, f"{name}.stl")
        m.export(p)
        out.append((p, colors[name]))
    return out


def main():
    colors = {k: v["color"] for k, v in gb.PARTS.items()}
    tiles = []
    p0 = gb.poses(0.0)
    p20 = gb.poses(20.0)
    housing_hide = ("gehaeuse", "deckel") + tuple(k for k in p0 if k.startswith("schraube"))
    # 1: outside view (no screws hidden) – assembled with cover
    img1 = ra.render_multi(items_for(p0, colors), bounds=None, size=(900, 650), direction=(0.9, -1.4, 0.9))
    tiles.append(("Gesamtansicht (Gehäuse, Deckel, 8 Schrauben)", img1))
    # 2: internal view theta=0 (housing, cover, screws hidden)
    img2 = ra.render_multi(items_for(p0, colors, hide=housing_hide), bounds=None, size=(900, 650), direction=(0.55, -1.5, 0.85))
    tiles.append(("Innenansicht θ=0° — Stufe 1 (z17→z35) und Stufe 2 (z19→z47)", img2))
    # 3: internal view theta=20 deg
    img3 = ra.render_multi(items_for(p20, colors, hide=housing_hide), bounds=None, size=(900, 650), direction=(0.55, -1.5, 0.85))
    tiles.append(("Innenansicht θ=20° (Antrieb gedreht, Abtrieb 3,93°)", img3))
    # 4: exploded
    ex = {}
    for name, pose in p0.items():
        T = list(pose["T"])
        if name == "deckel":
            T[2] = 125 + 250
        elif name.startswith("schraube"):
            T[2] = 131 + 250
        elif name.startswith("welle"):
            T[2] = 60 + 110
        elif name.startswith("zahnrad"):
            T[2] = 60 + 150
        elif name.startswith("lager"):
            T[2] = 60 + 80
            T[1] = T[1] + (35 if T[1] > 0 else -35)
        ex[name] = {"T": T, "R": pose.get("R", [0, 0, 0])}
    img4 = ra.render_multi(items_for(ex, colors), bounds=None, size=(900, 650), direction=(0.9, -1.4, 0.9))
    tiles.append(("Explosion: Deckel/Schrauben, Zahnräder, Wellen, Lager ausgefahren", img4))
    out = ra.compose_grid(tiles, 2, os.path.join(ROOT, "publication", "figures", "fig_e17_gearbox.png"),
                          title="E17 Zweistufiges schrägverzahntes Getriebe (feste Übersetzung i = 5,093)",
                          subtitle="m_n=2, β=15°, α=20°; Stufe 1: z17 (rechts)→z35 (links), a=53,834 mm; Stufe 2: z19 (rechts)→z47 (links), a=68,328 mm; 23 Teile (Gehäuse, Deckel, 3 Wellen, 4 Schrägzahnräder, 6 Lager, 8 Schrauben)",
                          foot="Befund: 12 Drehphasen (0…330°) per exaktem Booleschem Schnitt geprüft — 0 Interferenzen (Zahnradkontakt-Rest ≤0,30 mm³ durch Profilfacettierung, Toleranz 0,6 mm³); Profilüberdeckung εα=1,53/1,57 + εβ=0,58/0,58 = 2,11/2,15 > 2. Details: docs/ASSEMBLY_GEARBOX.md",
                          cell=(900, 650))
    print("done", out)


if __name__ == "__main__":
    main()
