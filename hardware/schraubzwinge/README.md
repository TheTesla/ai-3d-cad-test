# E17-A2 Schraubzwinge / F-Klemme (8 Mechanismusteile)

Status: **Open Source Hardware Design Package** (Quellen, BOM, Lizenz, Aufbau- und Prüfanleitung).

- **Parametrische Quelle:** `experiments/asm_clamp.py` (+ `experiments/assembly_engine.py`)
- **Technische Dokumentation:** `docs/ASSEMBLY_CLAMP.md`
- **Vergleichsfigur:** `publication/figures/fig_e17_clamp.png`
- **Validierung:** `experiments/results/asm_clamp.json`
- **Lizenz:** CERN-OHL-S-2.0 (siehe `LICENSE.txt`)

## Stückliste

Vollständig in `BOM.csv` (8 Positionen, Gesamtmasse 1740.3 g).

## Aufbau / Fertigung

Schiene 300 mm (20-mm-Rastteilung) und Bügel aus PETG drucken; Kugelkopf-Spindel mit Schwenk-Druckplatte stecken, Handgriff durch die Spindelbohrung, Raststift durch Hülse und Schienenloch. Öffnung 0…206 mm (Grobverstellung 20 mm + Feinspannung 3 mm/Umdrehung).

## Prüfung

Jeder Zustand wurde per exaktem Booleschem Schnitt (manifold3d) auf Interferenzen geprüft und mit Kinematik-/Geometrie-Checks abgesichert; Details und Grenzen in der oben verlinkten Dokumentation.

## Dateien

- `BOM.csv` — alle Teile mit Werkstoff, Volumen, Masse und Beschreibung
- `LICENSE.txt` — CERN-OHL-S-2.0-Hinweis
- Quellen: `experiments/asm_clamp.py` erzeugt alle Teile-STLs reproduzierbar (`build|validate|export`)

Attribution: AI-CAD Research Lab, Repository `TheTesla/ai-3d-cad-test`.
