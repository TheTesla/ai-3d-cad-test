# E17-A1 Parallel-Schraubstock (13 Teile)

Status: **Open Source Hardware Design Package** (Quellen, BOM, Lizenz, Aufbau- und Prüfanleitung).

- **Parametrische Quelle:** `experiments/asm_vise.py` (+ `experiments/assembly_engine.py`)
- **Technische Dokumentation:** `docs/ASSEMBLY_VISE.md`
- **Vergleichsfigur:** `publication/figures/fig_e17_vise.png`
- **Validierung:** `experiments/results/asm_vise.json`
- **Lizenz:** CERN-OHL-S-2.0 (siehe `LICENSE.txt`)

## Stückliste

Vollständig in `BOM.csv` (13 Positionen, Gesamtmasse 1673.4 g).

## Aufbau / Fertigung

Grundkörper und Backen in PLA/PETG drucken (Schicht 0,2 mm, 4 Wände); Führungsstangen aus Stahl oder als Vollstifte drucken; Spindel TR16×4 (Stahl, selbsthemmend bei μ=0,12) in die Bronze-/PLA-Mutter einsetzen, Bund axial in der beweglichen Backe sichern; Spannbacken mit 4 M6-Schrauben montieren. Öffnung 0…60 mm (15 Umdrehungen).

## Prüfung

Jeder Zustand wurde per exaktem Booleschem Schnitt (manifold3d) auf Interferenzen geprüft und mit Kinematik-/Geometrie-Checks abgesichert; Details und Grenzen in der oben verlinkten Dokumentation.

## Dateien

- `BOM.csv` — alle Teile mit Werkstoff, Volumen, Masse und Beschreibung
- `LICENSE.txt` — CERN-OHL-S-2.0-Hinweis
- Quellen: `experiments/asm_vise.py` erzeugt alle Teile-STLs reproduzierbar (`build|validate|export`)

Attribution: AI-CAD Research Lab, Repository `TheTesla/ai-3d-cad-test`.
