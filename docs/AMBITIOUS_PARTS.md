# E16 Anspruchsvolle Ingenieurbauteile: Tool-Vergleich (alle 7 Tools)

**[EIGENE ERKENNTNIS]** Jedes Werkstück wurde von mir in allen sieben Tools (OpenSCAD, CadQuery, build123d, FreeCAD, SolidCraft, xyzcadrs, xyzcadrs+fuzzyometry) identisch implementiert, zweimal gebaut und plus parametrischer Variante validiert (Wasserfestigkeit, 1 Körper, Bbox ±1,5 mm, Volumen ±5 %, Probes, Determinismus, Varianten-Build); 100-Punkte-Rubrik wie E11 (Genauigkeit 40, Zeit 15, RAM 10, Parametrik 15, LOC 10, Mesh 10).

## D4 Getriebe — Zahnrad (Mechanik/Antriebstechnik)

![D4 Getriebe — Zahnrad (Mechanik/Antriebstechnik)](../publication/figures/fig_e16_d4_zahnrad.png)

Geometrie: Stirnzahnrad (vereinfachte Stufenzähne): N=17, Modul 2,5, Breite 12, Nabe Ø20×24, Bohrung Ø10 mit Passfeder-Nut, 6 Leichtbaulöcher. Bbox [47.5, 47.5, 24] mm, Referenzvolumen 17284 mm³ (Variante: Bbox [52.5, 52.5, 24], Volumen 21444 mm³).

| Rang | Tool | spec_ok | Probe-Acc | Vol-Fehler | Bbox mm | Zeit s | RSS MB | LOC | Variante | Punkte |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | OpenSCAD | ✓ | 1.00 | 0.22% | 0.15 | 2.64 | 72 | 17 | ✓ | **90.8** |
| 2 | FreeCAD | ✓ | 1.00 | 0.26% | 0.15 | 2.24 | 107 | 17 | ✓ | **88.5** |
| 3 | xyzcadrs | ✓ | 1.00 | 0.17% | 0.19 | 1.02 | 185 | 40 | ✓ | **88.1** |
| 4 | xyzcadrs+fuzzy | ✓ | 1.00 | 0.17% | 0.19 | 1.01 | 186 | 41 | ✓ | **88.0** |
| 5 | SolidCraft | ✓ | 1.00 | 0.28% | 0.15 | 1.63 | 191 | 22 | ✓ | **85.8** |
| 6 | build123d | ✓ | 1.00 | 0.26% | 0.15 | 2.85 | 345 | 18 | ✓ | **81.9** |
| 7 | CadQuery | ✓ | 1.00 | 0.26% | 0.15 | 2.85 | 476 | 17 | ✓ | **81.8** |

**[EIGENE ERKENNTNIS]** Sieger: **OpenSCAD** (90.8 P.), vor FreeCAD (88.5 P.). Alle Tools: OpenSCAD, FreeCAD, xyzcadrs, xyzcadrs+fuzzy, SolidCraft, build123d, CadQuery.

## D7 Kettenantrieb — Kettenrad (Antriebstechnik)

![D7 Kettenantrieb — Kettenrad (Antriebstechnik)](../publication/figures/fig_e16_d7_kettenrad.png)

Geometrie: Vereinfachtes Kettenrad mit 12 groben Zähnen (Teilkreis Ø54, Modul 4,5), Nabe Ø28×22, Bohrung Ø12 mit Nut, 6 Leichtbaulöcher. Bbox [63.0, 63.0, 22] mm, Referenzvolumen 23743 mm³ (Variante: Bbox [67.5, 67.5, 22], Volumen 27404 mm³).

| Rang | Tool | spec_ok | Probe-Acc | Vol-Fehler | Bbox mm | Zeit s | RSS MB | LOC | Variante | Punkte |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | 1.00 | 0.27% | 0.00 | 1.53 | 83 | 17 | ✓ | **93.5** |
| 2 | OpenSCAD | ✓ | 1.00 | 0.20% | 0.00 | 2.23 | 71 | 17 | ✓ | **91.8** |
| 3 | SolidCraft | ✓ | 1.00 | 0.27% | 0.00 | 1.22 | 173 | 22 | ✓ | **89.3** |
| 4 | xyzcadrs | ✓ | 1.00 | 0.23% | 0.00 | 1.02 | 188 | 40 | ✓ | **88.0** |
| 5 | xyzcadrs+fuzzy | ✓ | 1.00 | 0.23% | 0.00 | 1.02 | 188 | 41 | ✓ | **87.9** |
| 6 | build123d | ✓ | 1.00 | 0.26% | 0.00 | 2.35 | 323 | 18 | ✓ | **83.1** |
| 7 | CadQuery | ✓ | 1.00 | 0.26% | 0.00 | 2.44 | 464 | 17 | ✓ | **82.8** |

**[EIGENE ERKENNTNIS]** Sieger: **FreeCAD** (93.5 P.), vor OpenSCAD (91.8 P.). Alle Tools: FreeCAD, OpenSCAD, SolidCraft, xyzcadrs, xyzcadrs+fuzzy, build123d, CadQuery.

## D5 Kreiselpumpe — Laufrad (Fluidtechnik)

![D5 Kreiselpumpe — Laufrad (Fluidtechnik)](../publication/figures/fig_e16_d5_pumpe.png)

Geometrie: Halb-offenes Pumpenlaufrad: Rückenscheibe Ø70×4, Nabe Ø20×18, Bohrung Ø10, 6 radiale Schaufeln 28×3×11, 6 Ausgleichsbohrungen Ø4,4. Bbox [70, 70, 18] mm, Referenzvolumen 22338 mm³ (Variante: Bbox [70, 70, 18], Volumen 21618 mm³).

| Rang | Tool | spec_ok | Probe-Acc | Vol-Fehler | Bbox mm | Zeit s | RSS MB | LOC | Variante | Punkte |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | 1.00 | 0.00% | 0.00 | 0.41 | 78 | 12 | ✓ | **96.6** |
| 2 | OpenSCAD | ✓ | 1.00 | 0.11% | 0.00 | 1.42 | 65 | 10 | ✓ | **89.3** |
| 3 | SolidCraft | ✓ | 1.00 | 0.01% | 0.00 | 0.62 | 154 | 14 | ✓ | **86.2** |
| 4 | CadQuery | ✓ | 1.00 | 0.02% | 0.02 | 1.62 | 468 | 12 | ✓ | **78.5** |
| 5 | build123d | ✓ | 1.00 | 0.02% | 0.02 | 1.62 | 316 | 13 | ✓ | **78.5** |
| 6 | xyzcadrs | ✓ | 1.00 | 0.04% | 0.00 | 1.02 | 172 | 30 | ✓ | **78.1** |
| 7 | xyzcadrs+fuzzy | ✓ | 1.00 | 0.04% | 0.00 | 1.02 | 182 | 31 | ✓ | **77.7** |

**[EIGENE ERKENNTNIS]** Sieger: **FreeCAD** (96.6 P.), vor OpenSCAD (89.3 P.). Alle Tools: FreeCAD, OpenSCAD, SolidCraft, CadQuery, build123d, xyzcadrs, xyzcadrs+fuzzy.

## D6 Filtereinsatz — Faltenfilter (Verfahrenstechnik)

![D6 Filtereinsatz — Faltenfilter (Verfahrenstechnik)](../publication/figures/fig_e16_d6_filter.png)

Geometrie: Faltenfilter: Innenrohr Ø24/Ø20×40, 24 radiale Faltenplatten 15×1,4×40, Endkappen Ø56×4 mit Bohrung Ø20. Bbox [56, 56, 40] mm, Referenzvolumen 36673 mm³ (Variante: Bbox [56, 56, 50], Volumen 42761 mm³).

| Rang | Tool | spec_ok | Probe-Acc | Vol-Fehler | Bbox mm | Zeit s | RSS MB | LOC | Variante | Punkte |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | OpenSCAD | ✓ | 1.00 | 0.06% | 0.00 | 1.62 | 55 | 10 | ✓ | **92.5** |
| 2 | SolidCraft | ✓ | 1.00 | 0.02% | 0.00 | 0.82 | 176 | 12 | ✓ | **91.4** |
| 3 | FreeCAD | ✓ | 1.00 | 0.00% | 0.00 | 1.84 | 85 | 10 | ✓ | **88.1** |
| 4 | build123d | ✓ | 1.00 | 0.01% | 0.02 | 2.03 | 324 | 10 | ✓ | **82.7** |
| 5 | CadQuery | ✓ | 1.00 | 0.01% | 0.02 | 2.75 | 467 | 10 | ✓ | **80.6** |
| 6 | xyzcadrs | ✓ | 1.00 | 0.02% | 0.00 | 1.83 | 346 | 27 | ✓ | **77.0** |
| 7 | xyzcadrs+fuzzy | ✓ | 1.00 | 0.02% | 0.00 | 1.83 | 344 | 28 | ✓ | **76.9** |

**[EIGENE ERKENNTNIS]** Sieger: **OpenSCAD** (92.5 P.), vor SolidCraft (91.4 P.). Alle Tools: OpenSCAD, SolidCraft, FreeCAD, build123d, CadQuery, xyzcadrs, xyzcadrs+fuzzy.

## D8 Rohrbündel-Wärmetauscher (Thermische Verfahrenstechnik)

![D8 Rohrbündel-Wärmetauscher (Thermische Verfahrenstechnik)](../publication/figures/fig_e16_d8_waermetauscher.png)

Geometrie: Rohrbündel-Wärmetauscher: 2 Rohrplatten Ø60×6, 7 Rohre Ø6 (1 zentral, 6 auf Teilkreis Ø36), 2 Stutzen Ø10/Ø6,4×10. Bbox [60, 60, 70] mm, Referenzvolumen 43971 mm³ (Variante: Bbox [60, 60, 82], Volumen 46346 mm³).

| Rang | Tool | spec_ok | Probe-Acc | Vol-Fehler | Bbox mm | Zeit s | RSS MB | LOC | Variante | Punkte |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | 1.00 | 0.01% | 0.00 | 0.42 | 98 | 16 | ✓ | **97.8** |
| 2 | OpenSCAD | ✓ | 1.00 | 0.16% | 0.00 | 4.87 | 76 | 18 | ✓ | **85.2** |
| 3 | SolidCraft | ✓ | 1.00 | 0.11% | 0.00 | 1.33 | 165 | 17 | ✓ | **83.8** |
| 4 | build123d | ✓ | 1.00 | 0.04% | 0.02 | 1.72 | 318 | 16 | ✓ | **81.1** |
| 5 | CadQuery | ✓ | 1.00 | 0.04% | 0.02 | 1.73 | 468 | 16 | ✓ | **80.3** |
| 6 | xyzcadrs | ✓ | 1.00 | 0.15% | 0.00 | 1.12 | 217 | 34 | ✓ | **78.9** |
| 7 | xyzcadrs+fuzzy | ✓ | 1.00 | 0.15% | 0.00 | 1.12 | 217 | 35 | ✓ | **78.8** |

**[EIGENE ERKENNTNIS]** Sieger: **FreeCAD** (97.8 P.), vor OpenSCAD (85.2 P.). Alle Tools: FreeCAD, OpenSCAD, SolidCraft, build123d, CadQuery, xyzcadrs, xyzcadrs+fuzzy.

## D9 Flanschkupplung (Maschinenelemente/Antriebstechnik)

![D9 Flanschkupplung (Maschinenelemente/Antriebstechnik)](../publication/figures/fig_e16_d9_kupplung.png)

Geometrie: Flanschkupplung: 2 Flansche Ø50×8 (Abstand 4), Nabe Ø24×20, Bohrung Ø10 mit Passfeder-Nut 4×7, 4 Schraubenlöcher Ø5 auf Lochkreis Ø36. Bbox [50, 50, 20] mm, Referenzvolumen 30227 mm³ (Variante: Bbox [50, 50, 28], Volumen 33150 mm³).

| Rang | Tool | spec_ok | Probe-Acc | Vol-Fehler | Bbox mm | Zeit s | RSS MB | LOC | Variante | Punkte |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | 1.00 | 0.77% | 0.00 | 0.43 | 101 | 12 | ✓ | **97.0** |
| 2 | OpenSCAD | ✓ | 1.00 | 0.62% | 0.00 | 1.83 | 70 | 14 | ✓ | **87.1** |
| 3 | SolidCraft | ✓ | 1.00 | 0.75% | 0.00 | 0.81 | 153 | 13 | ✓ | **86.8** |
| 4 | xyzcadrs+fuzzy | ✓ | 1.00 | 0.05% | 0.00 | 0.81 | 176 | 25 | ✓ | **81.8** |
| 5 | build123d | ✓ | 1.00 | 0.74% | 0.02 | 1.52 | 315 | 12 | ✓ | **81.5** |
| 6 | xyzcadrs | ✓ | 1.00 | 0.05% | 0.00 | 0.91 | 174 | 24 | ✓ | **81.1** |
| 7 | CadQuery | ✓ | 1.00 | 0.74% | 0.02 | 1.73 | 468 | 12 | ✓ | **80.3** |

**[EIGENE ERKENNTNIS]** Sieger: **FreeCAD** (97.0 P.), vor OpenSCAD (87.1 P.). Alle Tools: FreeCAD, OpenSCAD, SolidCraft, xyzcadrs+fuzzy, build123d, xyzcadrs, CadQuery.

## D10 Stehlager — Lagerbock (Maschinenelemente/Spanntechnik)

![D10 Stehlager — Lagerbock (Maschinenelemente/Spanntechnik)](../publication/figures/fig_e16_d10_lagerbock.png)

Geometrie: Stehlager: Grundplatte 80×26×8, Gehäusezylinder Ø36×26 (Achse Y, z=30), Bohrung Ø24, 2 Stützwangen 8×26×22, 2 Montagebohrungen Ø7. Bbox [80, 26, 48] mm, Referenzvolumen 34459 mm³ (Variante: Bbox [80, 26, 52], Volumen 36123 mm³).

| Rang | Tool | spec_ok | Probe-Acc | Vol-Fehler | Bbox mm | Zeit s | RSS MB | LOC | Variante | Punkte |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | 1.00 | 0.00% | 0.00 | 0.41 | 86 | 10 | ✓ | **96.1** |
| 2 | OpenSCAD | ✓ | 1.00 | 0.04% | 0.00 | 0.61 | 52 | 12 | ✓ | **93.3** |
| 3 | SolidCraft | ✓ | 1.00 | 0.01% | 0.00 | 0.41 | 150 | 11 | ✓ | **92.5** |
| 4 | build123d | ✓ | 1.00 | 0.01% | 0.00 | 1.52 | 309 | 10 | ✓ | **80.7** |
| 5 | xyzcadrs+fuzzy | ✓ | 1.00 | 0.07% | 0.00 | 0.81 | 174 | 24 | ✓ | **79.7** |
| 6 | CadQuery | ✓ | 1.00 | 0.01% | 0.00 | 1.72 | 460 | 10 | ✓ | **79.7** |
| 7 | xyzcadrs | ✓ | 1.00 | 0.07% | 0.00 | 0.91 | 176 | 23 | ✓ | **79.0** |

**[EIGENE ERKENNTNIS]** Sieger: **FreeCAD** (96.1 P.), vor OpenSCAD (93.3 P.). Alle Tools: FreeCAD, OpenSCAD, SolidCraft, build123d, xyzcadrs+fuzzy, CadQuery, xyzcadrs.

## D11 Evolventen-Stirnzahnrad (echte Evolventenflanken, α=20°)

![D11 Evolventen-Stirnzahnrad (echte Evolventenflanken, α=20°)](../publication/figures/fig_e16_d11_evolventenrad.png)

Geometrie: Stirnzahnrad aus der Evolventen-Gleichung: Modul 3, N=15, α=20°, Breite 12, Nabe Ø20×26, Bohrung Ø10 mit Passfeder-Nut, 6 Leichtbaulöcher; Flanken über inv(α_r)=tan(α_r)−α_r — je Tool idiomatisch: BSpline (CadQuery/build123d/FreeCAD), natives gear.insert (SolidCraft), Polygon (OpenSCAD), implizites Feld (xyzcadrs). Bbox [50.609824251681346, 50.888597312320044, 26.0] mm, Referenzvolumen 19236 mm³ (Variante: Bbox [56.66492367669425, 56.90768181477435, 26.0], Volumen 24591 mm³).

| Rang | Tool | spec_ok | Probe-Acc | Vol-Fehler | Bbox mm | Zeit s | RSS MB | LOC | Variante | Punkte |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | 1.00 | 0.06% | 0.02 | 1.02 | 126 | 34 | ✓ | **89.3** |
| 2 | SolidCraft | ✓ | 1.00 | 0.03% | 0.00 | 1.64 | 183 | 13 | ✓ | **88.1** |
| 3 | xyzcadrs | ✓ | 1.00 | 0.03% | 0.02 | 1.12 | 190 | 41 | ✓ | **85.5** |
| 4 | xyzcadrs+fuzzy | ✓ | 1.00 | 0.03% | 0.02 | 1.12 | 203 | 42 | ✓ | **85.2** |
| 5 | OpenSCAD | ✓ | 1.00 | 0.01% | 0.00 | 1.82 | 69 | 282 | ✓ | **83.8** |
| 6 | build123d | ✓ | 1.00 | 0.04% | 0.02 | 2.03 | 330 | 38 | ✓ | **78.0** |
| 7 | CadQuery | ✓ | 1.00 | 0.05% | 0.02 | 2.33 | 474 | 36 | ✓ | **76.6** |

**[EIGENE ERKENNTNIS]** Sieger: **FreeCAD** (89.3 P.), vor SolidCraft (88.1 P.). Alle Tools: FreeCAD, SolidCraft, xyzcadrs, xyzcadrs+fuzzy, OpenSCAD, build123d, CadQuery.

## D12 Verrundete Klemmplatte mit Fasen (Konstruktion/Fertigung)

![D12 Verrundete Klemmplatte mit Fasen (Konstruktion/Fertigung)](../publication/figures/fig_e16_d12_klemmplatte.png)

Geometrie: Klemmplatte 60×40×12: alle 12 Außenkanten mit R3 verrundet, Zentralbohrung Ø16 und 4 Bohrungen Ø6 bei (±20, ±11) mit 1,5-mm-Fasen oben/unten. Bbox [60.0, 40.0, 12.0] mm, Referenzvolumen 23883 mm³ (Variante: Bbox [60.0, 40.0, 12.0], Volumen 23259 mm³).

| Rang | Tool | spec_ok | Probe-Acc | Vol-Fehler | Bbox mm | Zeit s | RSS MB | LOC | Variante | Punkte |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | 1.00 | 0.00% | 0.00 | 0.61 | 142 | 19 | ✓ | **95.8** |
| 2 | SolidCraft | ✓ | 1.00 | 0.03% | 0.00 | 1.43 | 186 | 12 | ✓ | **88.2** |
| 3 | xyzcadrs | ✓ | 1.00 | 0.04% | 0.00 | 1.02 | 173 | 33 | ✓ | **85.5** |
| 4 | xyzcadrs+fuzzy | ✓ | 1.00 | 0.04% | 0.00 | 1.01 | 173 | 34 | ✓ | **85.4** |
| 5 | build123d | ✓ | 1.00 | 0.01% | 0.00 | 1.52 | 335 | 12 | ✓ | **84.4** |
| 6 | CadQuery | ✓ | 1.00 | 0.01% | 0.00 | 1.63 | 482 | 11 | ✓ | **83.6** |
| 7 | OpenSCAD | ✓ | 1.00 | 0.05% | 0.01 | 15.10 | 145 | 28 | ✓ | **79.3** |

**[EIGENE ERKENNTNIS]** Sieger: **FreeCAD** (95.8 P.), vor SolidCraft (88.2 P.). Alle Tools: FreeCAD, SolidCraft, xyzcadrs, xyzcadrs+fuzzy, build123d, CadQuery, OpenSCAD.

