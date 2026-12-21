# Maintainability Evaluation (automatisiert + bewertet)

**[EIGENE ERKENNTNIS]** Automatisch erhobene Metriken (`scripts/maintainability_report.py`, radon 6.0.1 + AST + Literal-Audit) über die Python-Module des Projekts (Stand: **baseline**).

## Kennzahlen der E17-/Assembly-Module

| Datei | LOC | Fu | Doc % | CC avg | CC max | CC>10 | MI | Grade | Zahl-Lit. | Dup.-Überschuss |
|---|---|---|---|---|---|---|---|---|---|---|
| analyze_slice.py | 209 | 7 | 14.3 | 8.0 | 15 | 2 | 28.9 | A | 220 | 59 |
| asm_clamp.py | 186 | 6 | 0.0 | 3.5 | 12 | 1 | 45.3 | A | 334 | 85 |
| asm_cvt.py | 209 | 16 | 0.0 | 2.13 | 11 | 1 | 36.5 | A | 288 | 52 |
| asm_gearbox.py | 244 | 11 | 18.2 | 3.22 | 9 | 0 | 36.1 | A | 342 | 115 |
| asm_shift.py | 301 | 9 | 11.1 | 4.12 | 7 | 0 | 34.2 | A | 523 | 154 |
| asm_vise.py | 190 | 6 | 0.0 | 2.67 | 10 | 0 | 48.8 | A | 404 | 106 |
| assembly_engine.py | 160 | 13 | 38.5 | 4.62 | 22 | 2 | 42.2 | A | 79 | 2 |
| e17_tool_assembly.py | 138 | 1 | 0.0 | 3.0 | 3 | 0 | 50.9 | A | 112 | 30 |
| make_hardware_packages.py | 102 | 2 | 0.0 | 11.0 | 13 | 1 | 48.2 | A | 74 | 9 |
| render_assembly.py | 89 | 3 | 66.7 | 4.67 | 8 | 0 | 34.6 | A | 76 | 15 |
| slice_analysis.py | 167 | 5 | 0.0 | 8.75 | 18 | 1 | 42.0 | A | 102 | 20 |

## Gesamtbild
- 48 Python-Module erfasst; mittlerer MI = 40.6, Anteil MI ≥ 20 (Grade A): 89.6 %.
- Module mit MI < 20: 5 (experiments/analyze.py (12.8), experiments/analyze_complex.py (18.6), experiments/complex_benchmark.py (16.3), experiments/render_figures.py (15.8), experiments/run_experiment.py (19.5)).
- Funktionen/Blöcke mit CC > 10: 30 (max 157 in experiments/analyze.py).
- `numeric_duplication_excess` zählt mehrfach vorkommende, nicht-triviale Zahlenliterale (ein Indikator für verstreute statt zentraler Parameter — Haupttreiber für Parameter-Drift in den Assembly-Quelltextbausteinen).

## Bewertung und Maßnahmen

(Notizen folgen)
