"""Generate OSHW hardware packages (BOM.csv + README.md + LICENSE notice) for E17 assemblies."""
from __future__ import annotations
import csv, json, os, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
HW = os.path.join(ROOT, "hardware")

PACKS = [
    ("schraubstock", "vise", "E17-A1 Parallel-Schraubstock (13 Teile)",
     "experiments/asm_vise.py", "docs/ASSEMBLY_VISE.md", "fig_e17_vise.png",
     "Grundkörper und Backen in PLA/PETG drucken (Schicht 0,2 mm, 4 Wände); Führungsstangen aus Stahl "
     "oder als Vollstifte drucken; Spindel TR16×4 (Stahl, selbsthemmend bei μ=0,12) in die Bronze-/PLA-Mutter "
     "einsetzen, Bund axial in der beweglichen Backe sichern; Spannbacken mit 4 M6-Schrauben montieren. "
     "Öffnung 0…60 mm (15 Umdrehungen)."),
    ("schraubzwinge", "clamp", "E17-A2 Schraubzwinge / F-Klemme (8 Mechanismusteile)",
     "experiments/asm_clamp.py", "docs/ASSEMBLY_CLAMP.md", "fig_e17_clamp.png",
     "Schiene 300 mm (20-mm-Rastteilung) und Bügel aus PETG drucken; Kugelkopf-Spindel mit Schwenk-Druckplatte "
     "stecken, Handgriff durch die Spindelbohrung, Raststift durch Hülse und Schienenloch. Öffnung 0…206 mm "
     "(Grobverstellung 20 mm + Feinspannung 3 mm/Umdrehung)."),
    ("getriebe_fest", "gearbox", "E17-A3 Zweistufiges schrägverzahntes Getriebe (23 Teile)",
     "experiments/asm_gearbox.py", "docs/ASSEMBLY_GEARBOX.md", "fig_e17_gearbox.png",
     "Gehäuse und Deckel drucken (Lagerbohrungen Ø19 auf 10,4 mm nacharbeiten oder Lager einkleben); "
     "Schrägzahnräder (m_n=2, β=15°, entgegengesetzte Hand je Paar) auf die Ø10-Wellen pressen, Achsabstände "
     "53,834 / 68,328 mm einhalten; Lagerringe einsetzen, Deckel mit 8× M5 schließen. Übersetzung i=5,093."),
    ("schaltgetriebe", "shiftbox", "E17-A4 Schaltgetriebe 2 Gänge + Leerlauf (25 Teile)",
     "experiments/asm_shift.py", "docs/ASSEMBLY_SHIFTBOX.md", "fig_e17_shiftbox.png",
     "Gehäuse mit drei Querwänden drucken; Wellen Ø10 in die Bohrungen (4 Lager in den Außenwänden); "
     "Fest-/Losräder (m=1,5, α=20°, a=39 mm) montieren; Klauennabe auf die Abtriebswelle, Schaltmuffe "
     "darüberschieben, Schaltgabel in die Ringnut, Schaltstange durch alle Wände. Gänge i1=5,078, i2=3,110, "
     "Leerlauf mittig (1 mm Luft)."),
    ("cvt", "cvt", "E17-A5 Keilriemen-CVT (2 Kegelscheibenpaare, 12 Teile)",
     "experiments/asm_cvt.py", "docs/ASSEMBLY_CVT.md", "fig_e17_cvt.png",
     "Gehäuse und Kegelscheiben (Halbwinkel 12,4°) drucken; Scheiben auf die Ø16-Wellen schieben, feste "
     "Scheiben fixieren; Riemen 8×3 mm (L=623,894 mm) auflegen, Federn hinter die beweglichen Scheiben; "
     "Verschiebung der beweglichen Scheiben ±2 mm ergibt r1=32…50 mm und i=r2/r1=1,60…0,67."),
]

LICENSE_BODY = """CERN Open Hardware Licence Version 2 - Strongly Reciprocal (CERN-OHL-S-2.0)

Copyright (c) 2026 AI-CAD Research Lab (TheTesla/ai-3d-cad-test)

This hardware design is licensed under CERN-OHL-S-2.0. The full legal text is available at
https://ohwr.org/cern_ohl_s_v2.txt . You may use, modify and redistribute this design under the
terms of that licence (share-alike, source availability for modified designs).

Provenance: geometric and kinematic validation results are in experiments/results/asm_*.json;
part sources are generated parametrically by the Python scripts named in README.md.
These files are not certified for safety-critical use; see "Grenzen" in the linked doc.
"""


def bom_rows(mech, parts_meta, bom_parts=None):
    d = json.load(open(os.path.join(ROOT, "experiments", "results", f"asm_{mech}.json")))
    rows = {}
    for name, rec in d["parts"].items():
        if bom_parts and name not in bom_parts:
            continue
        meta = parts_meta.get(name, {})
        desc = meta.get("desc") if isinstance(meta, dict) else (meta[1] if meta else "")
        mat = meta.get("material") if isinstance(meta, dict) else (meta[0] if meta else "")
        base = name.split("_")[0] if False else name
        rows[name] = {"part": name, "qty": 1, "material": mat, "volume_mm3": rec["volume_mm3"],
                      "mass_g": rec["mass_g"], "description": desc}
    return list(rows.values())


def main():
    import asm_vise, asm_clamp, asm_gearbox, asm_shift, asm_cvt
    metas = {
        "vise": {k: {"desc": asm_vise.PART_META[k][1], "material": asm_vise.PART_META[k][0]} for k in asm_vise.PARTS},
        "clamp": {k: {"desc": asm_clamp.PART_META[k][1], "material": asm_clamp.PART_META[k][0]} for k in asm_clamp.PARTS if k in asm_clamp.PART_META},
        "gearbox": {k: {"desc": asm_gearbox.PARTS[k]["desc"], "material": asm_gearbox.PARTS[k]["material"]} for k in asm_gearbox.PARTS},
        "shiftbox": {k: {"desc": asm_shift.PARTS[k]["desc"], "material": asm_shift.PARTS[k]["material"]} for k in asm_shift.PARTS},
        "cvt": {k: {"desc": asm_cvt.PARTS[k]["desc"], "material": asm_cvt.PARTS[k]["material"]} for k in asm_cvt.PARTS},
    }
    for dirname, mech, title, script, doc, fig, instr in PACKS:
        d = os.path.join(HW, dirname)
        os.makedirs(d, exist_ok=True)
        bom_parts = None
        if mech == "clamp":
            bom_parts = {k for k in metas[mech] if not k.startswith("werkstueck")}
        rows = bom_rows(mech, metas[mech], bom_parts)
        with open(os.path.join(d, "BOM.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["part", "qty", "material", "volume_mm3", "mass_g", "description"])
            w.writeheader()
            for r in sorted(rows, key=lambda x: x["part"]):
                w.writerow(r)
        open(os.path.join(d, "LICENSE.txt"), "w").write(LICENSE_BODY)
        total_mass = sum(r["mass_g"] for r in rows)
        lines = [f"# {title}", "",
                 "Status: **Open Source Hardware Design Package** (Quellen, BOM, Lizenz, Aufbau- und Prüfanleitung).", "",
                 f"- **Parametrische Quelle:** `{script}` (+ `experiments/assembly_engine.py`)",
                 f"- **Technische Dokumentation:** `{doc}`",
                 f"- **Vergleichsfigur:** `publication/figures/{fig}`",
                 f"- **Validierung:** `experiments/results/asm_{mech}.json`",
                 "- **Lizenz:** CERN-OHL-S-2.0 (siehe `LICENSE.txt`)", "",
                 "## Stückliste", "",
                 f"Vollständig in `BOM.csv` ({len(rows)} Positionen, Gesamtmasse {total_mass:.1f} g).", "",
                 "## Aufbau / Fertigung", "", instr, "",
                 "## Prüfung", "",
                 "Jeder Zustand wurde per exaktem Booleschem Schnitt (manifold3d) auf Interferenzen geprüft "
                 "und mit Kinematik-/Geometrie-Checks abgesichert; Details und Grenzen in der oben verlinkten Dokumentation.", "",
                 "## Dateien", "",
                 "- `BOM.csv` — alle Teile mit Werkstoff, Volumen, Masse und Beschreibung",
                 "- `LICENSE.txt` — CERN-OHL-S-2.0-Hinweis",
                 f"- Quellen: `{script}` erzeugt alle Teile-STLs reproduzierbar (`build|validate|export`)", "",
                 "Attribution: AI-CAD Research Lab, Repository `TheTesla/ai-3d-cad-test`.", ""]
        open(os.path.join(d, "README.md"), "w").write("\n".join(lines))
        print("wrote", d, len(rows), "BOM rows")


if __name__ == "__main__":
    main()
