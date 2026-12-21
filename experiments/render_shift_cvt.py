"""Render figures for E17-A4 (shift gearbox) and E17-A5 (CVT)."""
from __future__ import annotations
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import assembly_engine as ae
import render_assembly as ra


def items_for(mech, parts, poses, hide=()):
    base = os.path.join(ae.RUN_ROOT, mech, "posed", "tmp")
    os.makedirs(base, exist_ok=True)
    out = []
    for name, pose in poses.items():
        if name in hide:
            continue
        m = ae.place(ae.load_mesh(mech, name), pose)
        p = os.path.join(base, f"{name}.stl")
        m.export(p)
        out.append((p, parts[name]["color"]))
    return out


def render_shift():
    import asm_shift as sb
    parts = sb.PARTS
    hide = ("gehaeuse", "deckel") + tuple(k for k in parts if k.startswith("schraube"))
    tiles = []
    p_n, _ = sb.poses(0.0, "neutral")
    img = ra.render_multi(items_for("shiftbox", parts, p_n), bounds=None, size=(900, 650), direction=(0.9, -1.4, 0.9))
    tiles.append(("Gesamtansicht (Gehäuse, Deckel, 6 Schrauben)", img))
    for mode, lab in (("neutral", "Leerlauf (Muffe mittig, Abtrieb frei)"), ("gear1", "Gang 1 (Muffe links → z35, i=5,078)"),
                      ("gear2", "Gang 2 (Muffe rechts → z29, i=3,110)")):
        p, meta = sb.poses(0.0, mode)
        im = ra.render_multi(items_for("shiftbox", parts, p, hide=hide), bounds=None, size=(900, 650), direction=(1.05, -1.05, 0.35))
        tiles.append((lab, im))
    out = ra.compose_grid(tiles, 2, os.path.join(ROOT, "publication", "figures", "fig_e17_shiftbox.png"),
                          title="E17 Schaltgetriebe (2 Gänge + Leerlauf, Klauenkupplung, 25 Teile)",
                          subtitle="Constant-mesh: z15→z37 (Vorgelege), Vorgelege z17/z23 → Losräder z35/z29 auf Abtrieb; Schaltmuffe mit Klauenzahnung (45° versetzt), Schaltgabel + -stange; m=1,5, α=20°, a=39 mm",
                          foot="Befund: 3 Schaltstellungen × 2 Drehphasen (0°/15°) per Booleschem Schnitt: 0 Interferenzen; Klauen im Eingriff axial 2 mm verzahnt, im Leerlauf 1 mm Freigang je Seite; Übersetzungen i1=5,078, i2=3,110. Details: docs/ASSEMBLY_SHIFTBOX.md",
                          cell=(900, 650))
    print("wrote", out)


def render_cvt():
    import asm_cvt as cv
    parts = cv.PARTS
    tiles = []
    # assembled casing view at nominal ratio
    p42, g42 = cv.poses(42.0)
    img = ra.render_multi(items_for("cvt", parts, p42), bounds=None, size=(900, 650), direction=(0.9, -1.4, 0.9))
    tiles.append(("Gesamtansicht (Gehäuse, Wellen, 4 Kegelscheiben, Riemen, Federn) r1=r2=42", img))
    for r1 in (32.0, 42.0, 50.0):
        p, g = cv.poses(r1)
        im = ra.render_multi(items_for("cvt", parts, p, hide=("gehaeuse",)), bounds=None, size=(900, 650), direction=(0.35, -1.6, 0.85))
        lab = f"r1={g['r1']:.0f} mm, r2={g['r2']:.1f} mm — i={g['ratio_driven_over_input']:.3f}, Verschiebung {g['shift_in_mm']:+.1f}/{g['shift_out_mm']:+.1f} mm"
        tiles.append((lab, im))
    out = ra.compose_grid(tiles, 2, os.path.join(ROOT, "publication", "figures", "fig_e17_cvt.png"),
                          title="E17 Keilriemen-CVT (2 Kegelscheibenpaare, verschiebbare Scheiben, 12 Teile)",
                          subtitle="Kegel-Halbwinkel 12,4°, Scheiben-Ø120, Riemen 8×3 mm, L=623,894 mm konstant, Achsabstand 180 mm; r2 aus Riemenlängengleichung gelöst; Federn vereinfacht als Ringstapel",
                          foot="Befund: 3 Übersetzungsstellungen: i=r2/r1 = 1,604 / 1,000 / 0,670 (Spreizung 2,39); Riemenlänge konstant 623,894 mm; Riemenebenen-Versatz ≤0,15 mm; Umschlingung ≥167,7°; 0 Interferenzen. Details: docs/ASSEMBLY_CVT.md",
                          cell=(900, 650))
    print("wrote", out)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("shift", "all"):
        render_shift()
    if which in ("cvt", "all"):
        render_cvt()
