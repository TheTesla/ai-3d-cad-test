# E17-A3 Zweistufiges schrägverzahntes Getriebe (23 Teile)

Status: **Open Source Hardware Design Package** (Quellen, BOM, Lizenz, Aufbau- und Prüfanleitung).

- **Parametrische Quelle:** `experiments/asm_gearbox.py` (+ `experiments/assembly_engine.py`)
- **Technische Dokumentation:** `docs/ASSEMBLY_GEARBOX.md`
- **Vergleichsfigur:** `publication/figures/fig_e17_gearbox.png`
- **Validierung:** `experiments/results/asm_gearbox.json`
- **Lizenz:** CERN-OHL-S-2.0 (siehe `LICENSE.txt`)

## Stückliste

Vollständig in `BOM.csv` (23 Positionen, Gesamtmasse 4649.2 g).

## Aufbau / Fertigung

Gehäuse und Deckel drucken (Lagerbohrungen Ø19 auf 10,4 mm nacharbeiten oder Lager einkleben); Schrägzahnräder (m_n=2, β=15°, entgegengesetzte Hand je Paar) auf die Ø10-Wellen pressen, Achsabstände 53,834 / 68,328 mm einhalten; Lagerringe einsetzen, Deckel mit 8× M5 schließen. Übersetzung i=5,093.

## Prüfung

Jeder Zustand wurde per exaktem Booleschem Schnitt (manifold3d) auf Interferenzen geprüft und mit Kinematik-/Geometrie-Checks abgesichert; Details und Grenzen in der oben verlinkten Dokumentation.

## Dateien

- `BOM.csv` — alle Teile mit Werkstoff, Volumen, Masse und Beschreibung
- `LICENSE.txt` — CERN-OHL-S-2.0-Hinweis
- Quellen: `experiments/asm_gearbox.py` erzeugt alle Teile-STLs reproduzierbar (`build|validate|export`)

Attribution: AI-CAD Research Lab, Repository `TheTesla/ai-3d-cad-test`.
