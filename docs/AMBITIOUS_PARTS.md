# E16 Anspruchsvolle Ingenieurbauteile: Tool-Vergleich (alle 7 Tools)

**[EIGENE ERKENNTNIS]** Jedes Werkstück wurde von mir in allen sieben Tools (OpenSCAD, CadQuery, build123d, FreeCAD, SolidCraft, xyzcadrs, xyzcadrs+fuzzyometry) identisch implementiert, zweimal gebaut und plus parametrischer Variante validiert (Wasserfestigkeit, 1 Körper, Bbox ±1,5 mm, Volumen ±5 %, Probes, Determinismus, Varianten-Build); 100-Punkte-Rubrik wie E11 (Genauigkeit 40, Zeit 15, RAM 10, Parametrik 15, LOC 10, Mesh 10).

## D4 Getriebe — Zahnrad (Mechanik/Antriebstechnik)

Geometrie: Stirnzahnrad (vereinfachte Stufenzähne): N=17, Modul 2,5, Breite 12, Nabe Ø20×24, Bohrung Ø10 mit Passfeder-Nut, 6 Leichtbaulöcher. Bbox [47.5, 47.5, 24] mm, Referenzvolumen 17284 mm³ (Variante: Bbox [52.5, 52.5, 24], Volumen 21444 mm³).

| Rang | Tool | spec_ok | Probe-Acc | Vol-Fehler | Bbox mm | Zeit s | RSS MB | LOC | Variante | Punkte |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | OpenSCAD | ✓ | 1.00 | 0.22% | 0.15 | 2.64 | 70 | 17 | ✓ | **90.8** |
| 2 | FreeCAD | ✓ | 1.00 | 0.26% | 0.15 | 2.46 | 86 | 17 | ✓ | **89.3** |
| 3 | xyzcadrs | ✓ | 1.00 | 0.17% | 0.19 | 1.01 | 185 | 40 | ✓ | **88.0** |
| 4 | xyzcadrs+fuzzy | ✓ | 1.00 | 0.17% | 0.19 | 1.01 | 186 | 41 | ✓ | **87.9** |
| 5 | SolidCraft | ✓ | 1.00 | 0.28% | 0.15 | 1.63 | 186 | 22 | ✓ | **85.9** |
| 6 | build123d | ✓ | 1.00 | 0.26% | 0.15 | 3.26 | 335 | 18 | ✓ | **81.2** |
| 7 | CadQuery | ✓ | 1.00 | 0.26% | 0.15 | 3.36 | 476 | 17 | ✓ | **81.0** |

**[EIGENE ERKENNTNIS]** Sieger: **OpenSCAD** (90.8 P.), vor FreeCAD (89.3 P.). Alle Tools: OpenSCAD, FreeCAD, xyzcadrs, xyzcadrs+fuzzy, SolidCraft, build123d, CadQuery.

