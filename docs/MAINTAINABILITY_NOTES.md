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
