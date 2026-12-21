# E17-A5 Keilriemen-CVT (2 Kegelscheibenpaare, 12 Teile)

Status: **Open Source Hardware Design Package** (Quellen, BOM, Lizenz, Aufbau- und Prüfanleitung).

- **Parametrische Quelle:** `experiments/asm_cvt.py` (+ `experiments/assembly_engine.py`)
- **Technische Dokumentation:** `docs/ASSEMBLY_CVT.md`
- **Vergleichsfigur:** `publication/figures/fig_e17_cvt.png`
- **Validierung:** `experiments/results/asm_cvt.json`
- **Lizenz:** CERN-OHL-S-2.0 (siehe `LICENSE.txt`)

## Stückliste

Vollständig in `BOM.csv` (12 Positionen, Gesamtmasse 6571.2 g).

## Aufbau / Fertigung

Gehäuse und Kegelscheiben (Halbwinkel 12,4°) drucken; Scheiben auf die Ø16-Wellen schieben, feste Scheiben fixieren; Riemen 8×3 mm (L=623,894 mm) auflegen, Federn hinter die beweglichen Scheiben; Verschiebung der beweglichen Scheiben ±2 mm ergibt r1=32…50 mm und i=r2/r1=1,60…0,67.

## Prüfung

Jeder Zustand wurde per exaktem Booleschem Schnitt (manifold3d) auf Interferenzen geprüft und mit Kinematik-/Geometrie-Checks abgesichert; Details und Grenzen in der oben verlinkten Dokumentation.

## Dateien

- `BOM.csv` — alle Teile mit Werkstoff, Volumen, Masse und Beschreibung
- `LICENSE.txt` — CERN-OHL-S-2.0-Hinweis
- Quellen: `experiments/asm_cvt.py` erzeugt alle Teile-STLs reproduzierbar (`build|validate|export`)

Attribution: AI-CAD Research Lab, Repository `TheTesla/ai-3d-cad-test`.
