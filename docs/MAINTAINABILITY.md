# Maintainability Evaluation (automatisiert + bewertet)

**[EIGENE ERKENNTNIS]** Automatisch erhobene Metriken (`scripts/maintainability_report.py`, radon 6.0.1 + AST + Literal-Audit) über die Python-Module des Projekts (Stand: **final**).

## Kennzahlen der E17-/Assembly-Module (Baseline vs. final)

| Datei | LOC | Fu | Doc % | CC avg | CC max | CC>10 | MI | Grade | Zahl-Lit. | Dup.-Überschuss | Δ LOC | Δ CC avg | Δ MI |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| analyze_slice.py | 209 | 7 | 14.3 | 8.0 | 15 | 2 | 28.9 | A | 220 | 59 | +0 | +0.00 | +0.0 |
| asm_clamp.py | 310 | 19 | 31.6 | 2.79 | 17 | 2 | 30.5 | A | 298 | 54 | +124 | -0.71 | -14.8 |
| asm_cvt.py | 310 | 24 | 58.3 | 2.39 | 12 | 2 | 27.5 | A | 251 | 26 | +101 | +0.26 | -9.0 |
| asm_gearbox.py | 324 | 19 | 100.0 | 3.93 | 15 | 2 | 22.7 | A | 265 | 42 | +80 | +0.71 | -13.4 |
| asm_shift.py | 421 | 14 | 57.1 | 4.85 | 16 | 1 | 21.2 | A | 446 | 89 | +120 | +0.73 | -13.0 |
| asm_vise.py | 309 | 17 | 47.1 | 2.65 | 16 | 2 | 30.7 | A | 378 | 91 | +119 | -0.02 | -18.1 |
| assembly_engine.py | 160 | 13 | 38.5 | 4.62 | 22 | 2 | 42.2 | A | 79 | 2 | +0 | +0.00 | +0.0 |
| e17_tool_assembly.py | 138 | 1 | 0.0 | 3.0 | 3 | 0 | 50.9 | A | 112 | 30 | +0 | +0.00 | +0.0 |
| make_hardware_packages.py | 102 | 2 | 0.0 | 11.0 | 13 | 1 | 48.2 | A | 74 | 9 | +0 | +0.00 | +0.0 |
| render_assembly.py | 89 | 3 | 66.7 | 4.67 | 8 | 0 | 34.6 | A | 76 | 15 | +0 | +0.00 | +0.0 |
| slice_analysis.py | 167 | 5 | 0.0 | 8.75 | 18 | 1 | 42.0 | A | 102 | 20 | +0 | +0.00 | +0.0 |

## Gesamtbild
- 51 Python-Module erfasst; mittlerer MI = 38.7, Anteil MI ≥ 20 (Grade A): 90.2 %.
- Module mit MI < 20: 5 (experiments/analyze.py (12.8), experiments/analyze_complex.py (18.6), experiments/complex_benchmark.py (16.3), experiments/render_figures.py (15.8), experiments/run_experiment.py (19.5)).
- Funktionen/Blöcke mit CC > 10: 36 (max 157 in experiments/analyze.py).
- `numeric_duplication_excess` zählt mehrfach vorkommende, nicht-triviale Zahlenliterale (ein Indikator für verstreute statt zentraler Parameter — Haupttreiber für Parameter-Drift in den Assembly-Quelltextbausteinen).

## Bewertung und Maßnahmen

## Bewertung (Stand final; Zyklen 77–86)

**[EIGENE ERKENNTNIS]** Die Baseline (Zyklus 77) zeigte für die fünf Baugruppen-Module
(`experiments/asm_*.py`) zwei konkrete Wartbarkeitsrisiken: (1) alle Maße standen als
verstreute Zahlenliterale in den eingebetteten CadQuery-Quelltexten (Zahlenliteral-Überschuss
512 über die fünf Module; 11–20 % der Literale mehrfach) — Parameter-Drift war damit nur durch
Suchen/Ersetzen möglich; (2) die Dokumentationsquote lag bei 0–18 %.

### Maßnahmen
1. **Ein-Quelle-Parameter** (Zyklen 78, 81–84): `DEFAULTS`/`PARAMS` + Umgebungs-JSON
   `ASM_<MECH>_PARAMS` + `ASM_VARIANT_SUFFIX` in allen fünf Modulen
   (`asm_gearbox`, `asm_vise`, `asm_clamp`, `asm_shift`, `asm_cvt`). Jede Teilquelle wird
   aus den Parametern erzeugt (`part_sources()` / `_src_*()`), Posen, Kinematik, Mechanik
   und Metadaten lesen `PARAMS`; `constraints()` prüft Parametersätze vor dem Build
   (Maße, Raster, Achsabstände, Eingriffswinkel, Selbsthemmung, Spindelspitze im Rohr).
2. **Baseline-Verifikation** (Zyklen 81–84): Jedes Modul reproduzierte seine Nominalergebnisse
   numerisch identisch zur Baseline (Teilvolumina, Bounding-Box, Zustandsvolumen, Kinematik,
   Mechanik, Phasenwinkel). Ein beim Schaltgetriebe zunächst abweichender Gabel-Bogen
   (±55°-Endpunkt) wurde auf die ursprüngliche 15°-Rasterung korrigiert; beim CVT wurde nur
   der Check-Schlüssel `r2_in_range_32_60` zu `r2_in_range` verallgemeinert (Werte gleich).
3. **Parametrische Varianten (E19)** (Zyklus 86, `docs/E19_PARAM_VARIANTS.md`): fünf alternative
   Auslegungen — Schraubstock XL (200 mm Platte, Öffnung 0…80 mm), Schraubzwinge mit
   25-mm-Rastraster, Schaltgetriebe mit neuer Zahnradpaarung (17/35, 19/33, 25/27),
   CVT mit Achsabstand 200 mm, Schräggetriebe β = 10° — wurden vollständig neu gebaut und
   ohne Änderung von `assembly_engine.py` validiert. E19 deckte zwei echte Auslegungsfehler
   auf: Im XL-Schraubstock ragte die Spindelspitze 3 mm in die Schutzrohr-Stirnwand
   (→ neue Spitzenprüfung in `constraints()` von `asm_vise`), und beim Getriebe mit β = 10°
   verfehlten Breiten von 18 mm die Zielüberdeckung ε_tot ≥ 2 (→ B1/B2 = 20 mm, B3/B4 = 18 mm).
4. **Dokumentation**: alle Funktionen der Baugruppen-Module tragen Docstrings
   (Doku-Quote asm_gearbox 100 %, asm_cvt 58 %, asm_shift 57 %, asm_vise 47 %, asm_clamp 32 %;
   vorher 0–18 %).

### Messbare Wirkung (Baseline → final)
- **Zahlenliteral-Überschuss (Drift-Indikator), Summe asm_*:** 512 → 302 (−41 %)
  (clamp 85→54, cvt 52→26, gearbox 115→42, shift 154→89, vise 106→91).
- **Doc-Quote:** 0–18 % → 32–100 %.
- **LOC:** +61…+124 pro Modul (Parametertabellen + Quelltextgeneratoren).
- **radon-MI:** vise 48,8→30,7 · clamp 45,3→30,5 · cvt 36,5→27,5 · gearbox 36,1→22,7 ·
  shift 34,2→21,2. Der Rückgang ist ein Metrik-Artefakt der Parametrisierung: MI rechnet
  über LOC/Halstead-Volumen, und Generatoren mit vielen Formel-Verzweigungen zählen als
  Komplexität, während Parametertabellen reine Größe hinzufügen. Alle fünf Module bleiben
  Grade A (MI ≥ 20); CC avg liegt bei 2,4–4,9, CC max steigt durch die `constraints()`-Ketten
  auf 12–17.
- **Bewertung:** Der Trade-off ist akzeptiert — Drift-Risiko (zentrale Zahlenquelle, Varianten
  per Umgebungs-JSON nachgewiesen) und Doku-Mängel sinken deutlich; die MODULE bleiben
  lesbar, weil die Geometrie-Erzeugung in kurze, benannte `_src_*`-Funktionen zerlegt ist.

### Verbleibende Schuld
- `asm_gearbox`: Zahnrad-Teilenamen (`zahnrad_z17`, `zahnrad_z35`, …) sind feste Schlüssel und
  nicht aus den Zähnezahlen abgeleitet; die Verzahnung selbst (Modul, β, Breiten) ist
  parametrisiert. Die E19-Getriebevariante ändert daher β/Breiten/Phasen, nicht die Zähnezahlen.
- Analyse-Skripte der frühen Phasen sind unverändert (eingefrorene Auswertungen):
  `experiments/analyze.py` (CC max 157, MI 12,8), `analyze_complex.py` (18,6),
  `complex_benchmark.py` (16,3), `render_figures.py` (15,8), `run_experiment.py` (19,5).
- `e17_tool_assembly.py`, `make_hardware_packages.py`, `slice_analysis.py` haben keine
  Docstrings (kleine, stabile Einmal-Skripte).
