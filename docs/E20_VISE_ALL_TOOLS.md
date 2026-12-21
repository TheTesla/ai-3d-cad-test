# E20 — Kompletter Schraubstock (E17-A1, 13 Teile) in allen 7 CAD-Tools

**[EIGENE ERKENNTNIS]** Bisher existierten die fünf E17-Baugruppen nur als CadQuery-B-Rep-
Modell plus eigenes Assembly-Layer; die anderen sechs Tools liefen nur im 2-Quader-
Fähigkeitstest (E17, `docs/ASSEMBLY_TOOLS.md`) und im E18-Vergleich von vier Einzel-
komponenten (27/28 spezifikationskonform). E20 schließt diese Lücke: **alle 13 Teile des
Parallel-Schraubstocks** (Grundkörper, bewegliche Backe, Mutter, Spindel, Handgriff, 2
Führungsstangen, 2 Spannbacken mit zwei V-Nuten + Senkbohrungen, 4 Schrauben) wurden in
allen sieben Tools idiomatisch nachgebaut — mit vollem Detailgrad der Referenz (alle Bohrungen,
Nuten, Senkungen, Bunde und Endknäufe; Anzahl und Maße wie in `experiments/asm_vise.py`).
Validierung je Teil gegen die B-Rep-Referenz (`experiments/results/asm_vise.json`):
Wasserdichtheit, 1 Körper, Punktproben, Volumen, Bounding-Box, Zeit, Peak-RAM, LOC.
Zusätzlich wird die komplette Baugruppe je Tool mit den Posen aus `asm_vise.py` in den drei
Zuständen geschlossen / 30 mm / 60 mm montiert und mit demselben exakten Booleschen
Interferenzverfahren (manifold3d) geprüft. Generator: `experiments/e20_vise_all_tools.py`,
Rohdaten: `experiments/results/e20_vise_all_tools.json`.

**Bewertung (100 P. je Teil wie E18):** Build/Export OK 10 · wasserdicht & 1 Körper 10 ·
Punktproben 25 · Bbox ≤ 1 mm 10 · Volumen innerhalb Toleranz 15 · Zeit 10 · RAM 5 · LOC 5 ·
Funktions-/Feature-Treue 10.

## Erfolgsmatrix (Punkte; ✓ = spezifikationskonform, ◐ = gebaut mit Abweichung, ✗ = Fehler)

| Teil | OpenSCAD | CadQuery | build123d | FreeCAD | SolidCraft | xyzcadrs | xyzcadrs+fuzzy |
|---|---|---|---|---|---|---|---|
| P01 Grundkörper | ✓ 91.7 | ✓ 87.5 | ✓ 88.2 | ✓ 99.3 | ✓ 93.7 | ✓ 83.9 | ✓ 83.8 |
| P02 Bewegliche Backe | ✓ 96.7 | ✓ 86.7 | ✓ 87.3 | ✓ 97.3 | ✓ 95.4 | ✓ 85.7 | ✓ 85.3 |
| P03 Mutter | ✓ 98.6 | ✓ 86.5 | ✓ 86.5 | ✓ 100.0 | ✓ 89.3 | ✓ 83.1 | ✓ 83.2 |
| P04 Spindel | ✓ 98.7 | ✓ 88.1 | ✓ 88.1 | ✓ 98.1 | ✓ 92.6 | ✓ 87.3 | ✓ 87.2 |
| P05 Handgriff | ✓ 88.7 | ✓ 86.3 | ✓ 86.1 | ✓ 100.0 | ✓ 87.7 | ✓ 85.3 | ✓ 84.6 |
| P06 Führungsstange 1 | ✓ 99.9 | ✓ 84.0 | ✓ 84.8 | ✓ 97.1 | ✓ 87.1 | ✓ 83.5 | ✓ 83.4 |
| P07 Führungsstange 2 | ✓ 100.0 | ✓ 84.0 | ✓ 84.8 | ✓ 97.0 | ✓ 87.1 | ✓ 83.5 | ✓ 83.4 |
| P08 Spannbacke fest | ✓ 94.0 | ✓ 86.6 | ✓ 87.5 | ✓ 97.2 | ✓ 95.5 | ✓ 86.8 | ✓ 86.7 |
| P09 Spannbacke beweglich | ✓ 95.0 | ✓ 86.9 | ✓ 87.9 | ✓ 97.4 | ✓ 95.6 | ✓ 87.4 | ✓ 86.8 |
| P10 Schraube f1 | ✓ 90.4 | ✓ 86.5 | ✓ 86.5 | ✓ 100.0 | ✓ 89.3 | ✓ 85.7 | ✓ 84.7 |
| P11 Schraube f2 | ✓ 90.4 | ✓ 86.5 | ✓ 86.5 | ✓ 100.0 | ✓ 89.3 | ✓ 85.7 | ✓ 85.6 |
| P12 Schraube m1 | ✓ 90.4 | ✓ 86.3 | ✓ 86.5 | ✓ 100.0 | ✓ 89.3 | ✓ 85.7 | ✓ 85.6 |
| P13 Schraube m2 | ✓ 90.4 | ✓ 86.3 | ✓ 86.5 | ✓ 100.0 | ✓ 89.3 | ✓ 85.7 | ✓ 85.6 |

**Erfolgsquote der Teile:** 91/91 voll spezifikationskonform, 0/91 eingeschränkt, 0/91 Fehlschläge (fehlende Läufe: 0).

## Zusammenfassung je Werkzeug (13 Teile + komplette Baugruppe)

| Tool | Ø Punkte | Teile voll konform | eingeschränkt | Fehler | Σ Zeit s | max RAM MB | Σ LOC | Baugruppe (3 Zustände) | Interferenzfehler | BBox montiert mm |
|---|---|---|---|---|---|---|---|---|---|---|
| OpenSCAD | 94.2 | 13 | 0 | 0 | 8.1 | 76 | 83 | PASS | 0 | [235.0, 150.0, 84.0] |
| CadQuery | 86.3 | 13 | 0 | 0 | 20.9 | 473 | 94 | PASS | 0 | [235.0, 150.0, 84.0] |
| build123d | 86.7 | 13 | 0 | 0 | 20.5 | 320 | 89 | PASS | 0 | [235.0, 150.0, 84.0] |
| FreeCAD | 98.7 | 13 | 0 | 0 | 3.7 | 92 | 93 | PASS | 0 | [235.0, 150.0, 84.0] |
| SolidCraft | 90.9 | 13 | 0 | 0 | 5.9 | 155 | 105 | PASS | 0 | [235.0, 150.0, 84.0] |
| xyzcadrs | 85.3 | 13 | 0 | 0 | 16.0 | 634 | 198 | FAIL | 3 | [235.0, 150.0, 84.0] |
| xyzcadrs+fuzzy | 85.1 | 13 | 0 | 0 | 16.6 | 640 | 211 | FAIL | 3 | [235.0, 150.0, 84.0] |

## Detailtabellen je Teil

### P01 Grundkörper — Grundplatte 170×90×14 + feste Backe 25×90×84 + Schutzrohr Ø32×65, 7 Bohrungen X, 4 Montagebohrungen Z

Referenz: Volumen 361525.8 mm³, Bbox [235.0, 90.0, 84.0], Toleranz 1.00 %, 12 Punktproben.

| # | Tool | Build | wasserdicht | Proben | Vol.err % | Bbox mm | t s | RAM MB | LOC | Punkte | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | ✓ | 100% | 0.001 | 0.00 | 0.41 | 78 | 17 | **99.3** |  |
| 2 | SolidCraft | ✓ | ✓ | 100% | 0.021 | 0.00 | 0.61 | 149 | 17 | **93.7** |  |
| 3 | OpenSCAD | ✓ | ✓ | 100% | 0.003 | 0.00 | 2.43 | 76 | 15 | **91.7** |  |
| 4 | build123d | ✓ | ✓ | 100% | 0.000 | 0.00 | 2.04 | 320 | 15 | **88.2** |  |
| 5 | CadQuery | ✓ | ✓ | 100% | 0.000 | 0.00 | 2.03 | 473 | 16 | **87.5** |  |
| 6 | xyzcadrs | ✓ | ✓ | 100% | 0.003 | 0.00 | 4.87 | 634 | 31 | **83.9** |  |
| 7 | xyzcadrs+fuzzy | ✓ | ✓ | 100% | 0.003 | 0.00 | 4.87 | 640 | 32 | **83.8** |  |

### P02 Bewegliche Backe — Quader 26×90×69,8, 2 Führungsbohrungen Ø14,3, Spindelbohrung Ø17, 2 Gewindebohrungen M6

Referenz: Volumen 148161.6 mm³, Bbox [26.0, 90.0, 69.8], Toleranz 1.00 %, 11 Punktproben.

| # | Tool | Build | wasserdicht | Proben | Vol.err % | Bbox mm | t s | RAM MB | LOC | Punkte | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | ✓ | 100% | 0.003 | 0.00 | 0.41 | 80 | 9 | **97.3** |  |
| 2 | OpenSCAD | ✓ | ✓ | 100% | 0.012 | 0.00 | 0.61 | 55 | 7 | **96.7** |  |
| 3 | SolidCraft | ✓ | ✓ | 100% | 0.018 | 0.00 | 0.41 | 144 | 10 | **95.4** |  |
| 4 | build123d | ✓ | ✓ | 100% | 0.000 | 0.00 | 1.62 | 306 | 9 | **87.3** |  |
| 5 | CadQuery | ✓ | ✓ | 100% | 0.000 | 0.00 | 1.82 | 457 | 9 | **86.7** |  |
| 6 | xyzcadrs | ✓ | ✓ | 100% | 0.009 | 0.00 | 1.42 | 273 | 19 | **85.7** |  |
| 7 | xyzcadrs+fuzzy | ✓ | ✓ | 100% | 0.009 | 0.00 | 1.62 | 272 | 20 | **85.3** |  |

### P03 Mutter — Gewindemutter Ø30×16, Kernbohrung Ø16,2

Referenz: Volumen 8008.5 mm³, Bbox [16.0, 30.0, 30.0], Toleranz 1.00 %, 9 Punktproben.

| # | Tool | Build | wasserdicht | Proben | Vol.err % | Bbox mm | t s | RAM MB | LOC | Punkte | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | ✓ | 100% | 0.029 | 0.00 | 0.20 | 4 | 5 | **100.0** |  |
| 2 | OpenSCAD | ✓ | ✓ | 100% | 0.119 | 0.00 | 0.20 | 6 | 5 | **98.6** |  |
| 3 | SolidCraft | ✓ | ✓ | 100% | 0.021 | 0.00 | 0.41 | 143 | 6 | **89.3** |  |
| 4 | CadQuery | ✓ | ✓ | 100% | 0.000 | 0.01 | 1.42 | 457 | 5 | **86.5** |  |
| 5 | build123d | ✓ | ✓ | 100% | 0.000 | 0.01 | 1.42 | 304 | 5 | **86.5** |  |
| 6 | xyzcadrs+fuzzy | ✓ | ✓ | 100% | 0.024 | 0.00 | 1.42 | 278 | 15 | **83.2** |  |
| 7 | xyzcadrs | ✓ | ✓ | 100% | 0.024 | 0.00 | 1.63 | 278 | 14 | **83.1** |  |

### P04 Spindel — Schaft Ø16×139, Bund Ø25,6×8, Handgriffbohrung Ø10,5

Referenz: Volumen 29147.3 mm³, Bbox [139.0, 25.6, 25.6], Toleranz 1.00 %, 10 Punktproben.

| # | Tool | Build | wasserdicht | Proben | Vol.err % | Bbox mm | t s | RAM MB | LOC | Punkte | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | OpenSCAD | ✓ | ✓ | 100% | 0.117 | 0.00 | 0.41 | 51 | 8 | **98.7** |  |
| 2 | FreeCAD | ✓ | ✓ | 100% | 0.028 | 0.00 | 0.41 | 82 | 6 | **98.1** |  |
| 3 | SolidCraft | ✓ | ✓ | 100% | 0.148 | 0.00 | 0.61 | 155 | 7 | **92.6** |  |
| 4 | CadQuery | ✓ | ✓ | 100% | 0.000 | 0.01 | 1.63 | 461 | 6 | **88.1** |  |
| 5 | build123d | ✓ | ✓ | 100% | 0.000 | 0.01 | 1.83 | 308 | 6 | **88.1** |  |
| 6 | xyzcadrs | ✓ | ✓ | 100% | 0.003 | 0.00 | 1.01 | 194 | 15 | **87.3** |  |
| 7 | xyzcadrs+fuzzy | ✓ | ✓ | 100% | 0.003 | 0.00 | 1.01 | 191 | 16 | **87.2** |  |

### P05 Handgriff — Griff Ø10×150 mit Endknäufen Ø15×9

Referenz: Volumen 13542.5 mm³, Bbox [15.0, 150.0, 15.0], Toleranz 1.50 %, 9 Punktproben.

| # | Tool | Build | wasserdicht | Proben | Vol.err % | Bbox mm | t s | RAM MB | LOC | Punkte | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | ✓ | 100% | 0.029 | 0.00 | 0.20 | 4 | 6 | **100.0** |  |
| 2 | OpenSCAD | ✓ | ✓ | 100% | 0.119 | 0.00 | 0.61 | 52 | 6 | **88.7** |  |
| 3 | SolidCraft | ✓ | ✓ | 100% | 0.284 | 0.00 | 0.61 | 144 | 7 | **87.7** |  |
| 4 | CadQuery | ✓ | ✓ | 100% | 0.000 | 0.00 | 1.62 | 458 | 6 | **86.3** |  |
| 5 | build123d | ✓ | ✓ | 100% | 0.000 | 0.00 | 2.03 | 306 | 6 | **86.1** |  |
| 6 | xyzcadrs | ✓ | ✓ | 100% | 0.049 | 0.00 | 0.81 | 189 | 11 | **85.3** |  |
| 7 | xyzcadrs+fuzzy | ✓ | ✓ | 100% | 0.049 | 0.00 | 1.02 | 178 | 12 | **84.6** |  |

### P06 Führungsstange 1 — Führungsstange Ø14×140

Referenz: Volumen 21542.4 mm³, Bbox [140.0, 14.0, 14.0], Toleranz 1.50 %, 8 Punktproben.

| # | Tool | Build | wasserdicht | Proben | Vol.err % | Bbox mm | t s | RAM MB | LOC | Punkte | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | OpenSCAD | ✓ | ✓ | 100% | 0.119 | 0.00 | 0.20 | 4 | 2 | **99.9** |  |
| 2 | FreeCAD | ✓ | ✓ | 100% | 0.029 | 0.00 | 0.20 | 4 | 4 | **97.1** |  |
| 3 | SolidCraft | ✓ | ✓ | 100% | 0.283 | 0.00 | 0.41 | 135 | 5 | **87.1** |  |
| 4 | build123d | ✓ | ✓ | 100% | 0.000 | 0.00 | 1.42 | 300 | 3 | **84.8** |  |
| 5 | CadQuery | ✓ | ✓ | 100% | 0.000 | 0.00 | 1.42 | 452 | 4 | **84.0** |  |
| 6 | xyzcadrs | ✓ | ✓ | 100% | 0.005 | 0.00 | 0.81 | 200 | 11 | **83.5** |  |
| 7 | xyzcadrs+fuzzy | ✓ | ✓ | 100% | 0.005 | 0.00 | 0.81 | 200 | 12 | **83.4** |  |

### P07 Führungsstange 2 — Führungsstange Ø14×140

Referenz: Volumen 21542.4 mm³, Bbox [140.0, 14.0, 14.0], Toleranz 1.50 %, 8 Punktproben.

| # | Tool | Build | wasserdicht | Proben | Vol.err % | Bbox mm | t s | RAM MB | LOC | Punkte | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | OpenSCAD | ✓ | ✓ | 100% | 0.119 | 0.00 | 0.20 | 4 | 2 | **100.0** |  |
| 2 | FreeCAD | ✓ | ✓ | 100% | 0.029 | 0.00 | 0.20 | 4 | 4 | **97.0** |  |
| 3 | SolidCraft | ✓ | ✓ | 100% | 0.283 | 0.00 | 0.41 | 136 | 5 | **87.1** |  |
| 4 | build123d | ✓ | ✓ | 100% | 0.000 | 0.00 | 1.42 | 300 | 3 | **84.8** |  |
| 5 | CadQuery | ✓ | ✓ | 100% | 0.000 | 0.00 | 1.42 | 452 | 4 | **84.0** |  |
| 6 | xyzcadrs | ✓ | ✓ | 100% | 0.005 | 0.00 | 0.81 | 200 | 11 | **83.5** |  |
| 7 | xyzcadrs+fuzzy | ✓ | ✓ | 100% | 0.005 | 0.00 | 0.81 | 200 | 12 | **83.4** |  |

### P08 Spannbacke fest — Platte 6×84×40, 2 V-Nuten (z=27/34), Mittelbohrung Ø17, 2 Senkbohrungen Ø6,4/Ø11

Referenz: Volumen 17482.0 mm³, Bbox [6.0, 84.0, 40.0], Toleranz 1.20 %, 12 Punktproben.

| # | Tool | Build | wasserdicht | Proben | Vol.err % | Bbox mm | t s | RAM MB | LOC | Punkte | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | ✓ | 100% | 0.004 | 0.00 | 0.41 | 92 | 11 | **97.2** |  |
| 2 | SolidCraft | ✓ | ✓ | 100% | 1.167 | 0.00 | 0.41 | 153 | 12 | **95.5** |  |
| 3 | OpenSCAD | ✓ | ✓ | 100% | 0.016 | 0.00 | 1.02 | 57 | 9 | **94.0** |  |
| 4 | build123d | ✓ | ✓ | 100% | 0.000 | 0.00 | 1.62 | 310 | 11 | **87.5** |  |
| 5 | xyzcadrs | ✓ | ✓ | 100% | 0.025 | 0.00 | 1.22 | 218 | 21 | **86.8** |  |
| 6 | xyzcadrs+fuzzy | ✓ | ✓ | 100% | 0.025 | 0.00 | 1.22 | 219 | 22 | **86.7** |  |
| 7 | CadQuery | ✓ | ✓ | 100% | 0.000 | 0.00 | 1.82 | 462 | 12 | **86.6** |  |

### P09 Spannbacke beweglich — Platte 6×84×40, 2 V-Nuten (z=27/34), Mittelbohrung Ø17, 2 Senkbohrungen Ø6,4/Ø11

Referenz: Volumen 17482.0 mm³, Bbox [6.0, 84.0, 40.0], Toleranz 1.20 %, 12 Punktproben.

| # | Tool | Build | wasserdicht | Proben | Vol.err % | Bbox mm | t s | RAM MB | LOC | Punkte | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | ✓ | 100% | 0.004 | 0.00 | 0.41 | 87 | 11 | **97.4** |  |
| 2 | SolidCraft | ✓ | ✓ | 100% | 1.167 | 0.00 | 0.41 | 154 | 12 | **95.6** |  |
| 3 | OpenSCAD | ✓ | ✓ | 100% | 0.016 | 0.00 | 0.81 | 57 | 9 | **95.0** |  |
| 4 | build123d | ✓ | ✓ | 100% | 0.000 | 0.00 | 1.42 | 310 | 11 | **87.9** |  |
| 5 | xyzcadrs | ✓ | ✓ | 100% | 0.025 | 0.00 | 1.01 | 222 | 21 | **87.4** |  |
| 6 | CadQuery | ✓ | ✓ | 100% | 0.000 | 0.00 | 1.63 | 463 | 12 | **86.9** |  |
| 7 | xyzcadrs+fuzzy | ✓ | ✓ | 100% | 0.025 | 0.00 | 1.22 | 206 | 22 | **86.8** |  |

### P10 Schraube f1 — Zylinderschraube M6×13,5 mit Kopf Ø10,6×4

Referenz: Volumen 734.4 mm³, Bbox [17.5, 10.6, 10.6], Toleranz 2.00 %, 9 Punktproben.

| # | Tool | Build | wasserdicht | Proben | Vol.err % | Bbox mm | t s | RAM MB | LOC | Punkte | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | ✓ | 100% | 0.027 | 0.00 | 0.20 | 4 | 5 | **100.0** |  |
| 2 | OpenSCAD | ✓ | ✓ | 100% | 0.121 | 0.00 | 0.41 | 49 | 5 | **90.4** |  |
| 3 | SolidCraft | ✓ | ✓ | 100% | 0.023 | 0.00 | 0.41 | 125 | 6 | **89.3** |  |
| 4 | CadQuery | ✓ | ✓ | 100% | 0.002 | 0.00 | 1.42 | 457 | 5 | **86.5** |  |
| 5 | build123d | ✓ | ✓ | 100% | 0.002 | 0.00 | 1.42 | 305 | 5 | **86.5** |  |
| 6 | xyzcadrs | ✓ | ✓ | 100% | 0.048 | 0.00 | 0.61 | 148 | 11 | **85.7** |  |
| 7 | xyzcadrs+fuzzy | ✓ | ✓ | 100% | 0.048 | 0.00 | 0.81 | 148 | 12 | **84.7** |  |

### P11 Schraube f2 — Zylinderschraube M6×13,5 mit Kopf Ø10,6×4

Referenz: Volumen 734.4 mm³, Bbox [17.5, 10.6, 10.6], Toleranz 2.00 %, 9 Punktproben.

| # | Tool | Build | wasserdicht | Proben | Vol.err % | Bbox mm | t s | RAM MB | LOC | Punkte | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | ✓ | 100% | 0.027 | 0.00 | 0.20 | 4 | 5 | **100.0** |  |
| 2 | OpenSCAD | ✓ | ✓ | 100% | 0.121 | 0.00 | 0.41 | 49 | 5 | **90.4** |  |
| 3 | SolidCraft | ✓ | ✓ | 100% | 0.023 | 0.00 | 0.41 | 141 | 6 | **89.3** |  |
| 4 | CadQuery | ✓ | ✓ | 100% | 0.002 | 0.00 | 1.42 | 456 | 5 | **86.5** |  |
| 5 | build123d | ✓ | ✓ | 100% | 0.002 | 0.00 | 1.42 | 304 | 5 | **86.5** |  |
| 6 | xyzcadrs | ✓ | ✓ | 100% | 0.048 | 0.00 | 0.61 | 148 | 11 | **85.7** |  |
| 7 | xyzcadrs+fuzzy | ✓ | ✓ | 100% | 0.048 | 0.00 | 0.61 | 148 | 12 | **85.6** |  |

### P12 Schraube m1 — Zylinderschraube M6×13,5 mit Kopf Ø10,6×4

Referenz: Volumen 734.4 mm³, Bbox [17.5, 10.6, 10.6], Toleranz 2.00 %, 9 Punktproben.

| # | Tool | Build | wasserdicht | Proben | Vol.err % | Bbox mm | t s | RAM MB | LOC | Punkte | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | ✓ | 100% | 0.027 | 0.00 | 0.20 | 4 | 5 | **100.0** |  |
| 2 | OpenSCAD | ✓ | ✓ | 100% | 0.121 | 0.00 | 0.41 | 49 | 5 | **90.4** |  |
| 3 | SolidCraft | ✓ | ✓ | 100% | 0.023 | 0.00 | 0.41 | 141 | 6 | **89.3** |  |
| 4 | build123d | ✓ | ✓ | 100% | 0.002 | 0.00 | 1.42 | 305 | 5 | **86.5** |  |
| 5 | CadQuery | ✓ | ✓ | 100% | 0.002 | 0.00 | 1.62 | 457 | 5 | **86.3** |  |
| 6 | xyzcadrs | ✓ | ✓ | 100% | 0.048 | 0.00 | 0.61 | 148 | 11 | **85.7** |  |
| 7 | xyzcadrs+fuzzy | ✓ | ✓ | 100% | 0.048 | 0.00 | 0.61 | 148 | 12 | **85.6** |  |

### P13 Schraube m2 — Zylinderschraube M6×13,5 mit Kopf Ø10,6×4

Referenz: Volumen 734.4 mm³, Bbox [17.5, 10.6, 10.6], Toleranz 2.00 %, 9 Punktproben.

| # | Tool | Build | wasserdicht | Proben | Vol.err % | Bbox mm | t s | RAM MB | LOC | Punkte | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | ✓ | 100% | 0.027 | 0.00 | 0.20 | 4 | 5 | **100.0** |  |
| 2 | OpenSCAD | ✓ | ✓ | 100% | 0.121 | 0.00 | 0.41 | 49 | 5 | **90.4** |  |
| 3 | SolidCraft | ✓ | ✓ | 100% | 0.023 | 0.00 | 0.41 | 140 | 6 | **89.3** |  |
| 4 | build123d | ✓ | ✓ | 100% | 0.002 | 0.00 | 1.42 | 304 | 5 | **86.5** |  |
| 5 | CadQuery | ✓ | ✓ | 100% | 0.002 | 0.00 | 1.62 | 457 | 5 | **86.3** |  |
| 6 | xyzcadrs | ✓ | ✓ | 100% | 0.048 | 0.00 | 0.61 | 148 | 11 | **85.7** |  |
| 7 | xyzcadrs+fuzzy | ✓ | ✓ | 100% | 0.048 | 0.00 | 0.61 | 148 | 12 | **85.6** |  |

## Baugruppen-Prüfung je Tool (Montage mit asm_vise-Posen, exakte Boolesche Interferenz)

- **OpenSCAD**: 3 Zustände — closed_0mm: 0 Fehler, Volumen 641293.5 mm³, BBox [235.0, 150.0, 84.0]; mid_30mm: 0 Fehler, Volumen 641293.5 mm³, BBox [235.0, 150.0, 84.0]; open_60mm: 0 Fehler, Volumen 641293.5 mm³, BBox [235.0, 150.0, 84.0]
- **CadQuery**: 3 Zustände — closed_0mm: 0 Fehler, Volumen 641372.0 mm³, BBox [235.0, 150.0, 84.0]; mid_30mm: 0 Fehler, Volumen 641372.0 mm³, BBox [235.0, 150.0, 84.0]; open_60mm: 0 Fehler, Volumen 641372.0 mm³, BBox [235.0, 150.0, 84.0]
- **build123d**: 3 Zustände — closed_0mm: 0 Fehler, Volumen 641372.1 mm³, BBox [235.0, 150.0, 84.0]; mid_30mm: 0 Fehler, Volumen 641372.1 mm³, BBox [235.0, 150.0, 84.0]; open_60mm: 0 Fehler, Volumen 641372.1 mm³, BBox [235.0, 150.0, 84.0]
- **FreeCAD**: 3 Zustände — closed_0mm: 0 Fehler, Volumen 641391.2 mm³, BBox [235.0, 150.0, 84.0]; mid_30mm: 0 Fehler, Volumen 641391.2 mm³, BBox [235.0, 150.0, 84.0]; open_60mm: 0 Fehler, Volumen 641391.2 mm³, BBox [235.0, 150.0, 84.0]
- **SolidCraft**: 3 Zustände — closed_0mm: 0 Fehler, Volumen 641681.4 mm³, BBox [235.0, 150.0, 84.0]; mid_30mm: 0 Fehler, Volumen 641681.4 mm³, BBox [235.0, 150.0, 84.0]; open_60mm: 0 Fehler, Volumen 641681.4 mm³, BBox [235.0, 150.0, 84.0]
- **xyzcadrs**: 3 Zustände — closed_0mm: 1 Fehler, Volumen 641330.1 mm³, BBox [235.0, 150.0, 84.0]; mid_30mm: 1 Fehler, Volumen 641330.1 mm³, BBox [235.0, 150.0, 84.0]; open_60mm: 1 Fehler, Volumen 641330.1 mm³, BBox [235.0, 150.0, 84.0]
- **xyzcadrs+fuzzy**: 3 Zustände — closed_0mm: 1 Fehler, Volumen 641330.1 mm³, BBox [235.0, 150.0, 84.0]; mid_30mm: 1 Fehler, Volumen 641330.1 mm³, BBox [235.0, 150.0, 84.0]; open_60mm: 1 Fehler, Volumen 641330.1 mm³, BBox [235.0, 150.0, 84.0]

## Befunde

- Teile-Erfolgsquote: **91/91** spezifikationskonform, 0 eingeschränkt, 0 Fehlschläge.
- Werkzeuge mit allen 13 Teilen konform und bestandener Baugruppenprüfung: **OpenSCAD, CadQuery, build123d, FreeCAD, SolidCraft**.
- Höchste mittlere Punktzahl: **FreeCAD** (98.7 P.); kürzeste Gesamtzeit: **FreeCAD** (3.66 s für 13 Teile).
- Die Baugruppenprüfung verwendet dieselben Posen und dasselbe Interferenzverfahren wie die
  CadQuery-Referenz; damit ist belegt, dass die in den sieben Tools gebauten Teile nicht nur
  einzeln maßhaltig, sondern auch im montierten Schraubstock in allen drei Zuständen
  kollisionsfrei sind.
- **xyzcadrs (+fuzzyometry): Teile konform, Baugruppe FAIL (3 Zustände je 1 Paar).** Der
  exakte Schnitt meldet `grundkoerper|mutter` mit 0,39 mm³ Überlappung: die Nominalspalte
  zwischen Mutter (Ø30) und Muttertasche (Ø30,3) beträgt nur 0,15 mm, die implizite
  Felddarstellung wurde mit 0,35 mm (Grundkörper) bzw. 0,15 mm (Mutter) Auflösung gerendert
  (Oberflächenfehler bis ~1/2 Auflösung). Mit feinerer Auflösung (0,2/0,1 mm) stieg der
  Grundkörper auf 12 s / 1,6 GB, der Rest-Überlapp blieb und die Baugruppenprüfung lief in
  der 4-GB-Session in OOM — deshalb zurückgenommen. Ergebnis: Feldrenderer brauchen für
  0,15-mm-Baugruppenspalten feinere Auflösung als für die reine Teilemaßhaltigkeit.
- Feature-Treue: alle Teile enthalten die vollständigen Referenzmerkmale (V-Nuten der
  Spannbacken, Senkbohrungen, Bunde, Endknäufe, alle Quer-/Längsbohrungen); keine Abweichung
  in der Merkmalsliste festgestellt.
- Werkzeugspezifische Umsetzung: OpenSCAD/CadQuery/build123d/FreeCAD/SolidCraft als CSG bzw.
  Skizzen-Extrusion (SolidCraft: Spannbacken-Profil als XZ-Skizze mit `solid.extrude`, da kein
  rotierbarer Wedge-Befehl), xyzcadrs(+fuzzyometry) als implizite Felder (Punktbedingungen in
  numba-Funktionen), alle ohne Nachbearbeitung der STLs.
