# E17-A4 Schaltgetriebe 2 Gänge + Leerlauf (25 Teile)

Status: **Open Source Hardware Design Package** (Quellen, BOM, Lizenz, Aufbau- und Prüfanleitung).

- **Parametrische Quelle:** `experiments/asm_shift.py` (+ `experiments/assembly_engine.py`)
- **Technische Dokumentation:** `docs/ASSEMBLY_SHIFTBOX.md`
- **Vergleichsfigur:** `publication/figures/fig_e17_shiftbox.png`
- **Validierung:** `experiments/results/asm_shiftbox.json`
- **Lizenz:** CERN-OHL-S-2.0 (siehe `LICENSE.txt`)

## Stückliste

Vollständig in `BOM.csv` (25 Positionen, Gesamtmasse 3215.4 g).

## Aufbau / Fertigung

Gehäuse mit drei Querwänden drucken; Wellen Ø10 in die Bohrungen (4 Lager in den Außenwänden); Fest-/Losräder (m=1,5, α=20°, a=39 mm) montieren; Klauennabe auf die Abtriebswelle, Schaltmuffe darüberschieben, Schaltgabel in die Ringnut, Schaltstange durch alle Wände. Gänge i1=5,078, i2=3,110, Leerlauf mittig (1 mm Luft).

## Prüfung

Jeder Zustand wurde per exaktem Booleschem Schnitt (manifold3d) auf Interferenzen geprüft und mit Kinematik-/Geometrie-Checks abgesichert; Details und Grenzen in der oben verlinkten Dokumentation.

## Dateien

- `BOM.csv` — alle Teile mit Werkstoff, Volumen, Masse und Beschreibung
- `LICENSE.txt` — CERN-OHL-S-2.0-Hinweis
- Quellen: `experiments/asm_shift.py` erzeugt alle Teile-STLs reproduzierbar (`build|validate|export`)

Attribution: AI-CAD Research Lab, Repository `TheTesla/ai-3d-cad-test`.
