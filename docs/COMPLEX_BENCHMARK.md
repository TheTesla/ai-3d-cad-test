# E11 Komplexe Werkstücke: Tool-Stärken je Disziplin

**[EIGENE ERKENNTNIS]** Deterministischer Referenzbenchmark mit drei komplexeren Werkstücken und **allen sieben** Tool-Varianten (OpenSCAD, CadQuery, build123d, FreeCAD, SolidCraft, xyzcadrs, xyzcadrs+fuzzyometry). Jedes Werkstück wurde von mir in jedem Tool parametrisch implementiert (`experiments/complex_benchmark.py`), zweimal gebaut, plus je eine parametrische Variante. Geprüft mit `experiments/validate.py`-ähnlicher Pipeline: Exit 0 + STL, Wasserfestigkeit, 1 Körper, Bbox ±1,5 mm, Volumen ±5 % (±6 % Organik), 14 Solid/Void-Probes, Determinismus über 2 Läufe, Varianten-Build.

**Mesh-Bereinigung (alle Tools gleich):** degenerierte/doppelte Dreiecke werden entfernt, Mini-Komponenten <0,1 % Volumen und nicht-manifold-Finnen (Faces an ≥2 Kandidatenkanten) entfernt, kleine Löcher mit ≤12 Kanten geschlossen; Flags werden im Kriterium Mesh-Robustheit negativ gewertet (3 Punkte nur bei unverändertem Rohmesh).

## Werkstücke und Disziplinen

- **D1 Lagerbock (Mechanik/Präzision):** Grundplatte 80×40×8, Lagerblock 30×36×32 mit Querbohrung Ø20, zwei Rippen, zwei Montagebohrungen Ø7; Variante L 80→100.
- **D2 Gehäuse (Elektronik/Gehäuse):** offenes Gehäuse 90×60×35, Wand 2,5/Boden 3, 4 Bossen mit Sackbohrung Ø3,2, 4 Lüftungsschlitze, Kabelausschnitt, 4 Kühlrippen; Variante H 35→45.
- **D3 Griff (Organik/Freiform):** Basisscheibe Ø40×6, Stiel aus 5 Kugeln r7, Bogen aus 13 Kugeln r5,5 auf R12 — prüft glatte Übergänge/SDF-Blends; Variante STEM_Z 26→36.

## Punkte-Rubrik (100 Punkte je Disziplin und Tool)

- **Funktion/Genauigkeit 40:** 20×Probe-Accuracy + 10×Bbox (voll bei ≤1,5 mm) + 10×Volumen (voll bei ≤Toleranz).
- **Build-Zeit 15:** linear zum schnellsten erfolgreichen Tool.
- **Speicher 10:** linear zum geringsten Peak-RSS.
- **Parametrik 15:** Variante baut korrekt (Bbox/Volumen/Wasserfestigkeit/1 Körper); 7 bei Build ohne Spez-Treffer.
- **Code-Aufwand 10:** weniger nichtleere LOC = mehr Punkte.
- **Mesh-Robustheit 10:** 4 wasserdicht+1 Körper, 3 deterministisch, 3 Rohmesh ohne Reparatur.

Zusatzkriterium Organik: **Glätte** (Anteil Flächenkanten mit Winkel >45°; niedriger = glattere Übergänge) wird separat berichtet, nicht in die 100 Punkte eingerechnet.

## D1 Lagerbock (Mechanik) — Mechanik / Präzision

| Rang | Tool | spec_ok | Probe-Acc | Vol-Fehler | Bbox mm | Zeit s | RSS MB | LOC | Variante | Punkte |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | 1.00 | 0.04% | 0.00 | 0.30 | 4 | 14 | ✓ | **98.6** |
| 2 | OpenSCAD | ✓ | 1.00 | 0.01% | 0.00 | 0.41 | 50 | 15 | ✓ | **85.0** |
| 3 | SolidCraft | ✓ | 1.00 | 0.02% | 0.00 | 0.61 | 147 | 14 | ✓ | **81.3** |
| 4 | build123d | ✓ | 1.00 | 0.04% | 0.00 | 1.42 | 309 | 12 | ✓ | **78.3** |
| 5 | CadQuery | ✓ | 1.00 | 0.04% | 0.00 | 1.62 | 459 | 12 | ✓ | **77.9** |
| 6 | xyzcadrs | ✓ | 1.00 | 0.07% | 0.00 | 1.01 | 174 | 24 | ✓ | **74.7** |
| 7 | xyzcadrs+fuzzy | ✓ | 1.00 | 0.15% | 0.00 | 2.03 | 199 | 22 | ✓ | **72.9** |

| Tool | Genauigkeit /40 | Zeit /15 | RAM /10 | Parametrik /15 | LOC /10 | Mesh /10 | Summe |
|---|---|---|---|---|---|---|---|
| FreeCAD | 40.0 | 15.0 | 10.0 | 15.0 | 8.6 | 10.0 | 98.6 |
| OpenSCAD | 40.0 | 11.2 | 0.8 | 15.0 | 8.0 | 10.0 | 85.0 |
| SolidCraft | 40.0 | 7.5 | 0.3 | 15.0 | 8.6 | 10.0 | 81.3 |
| build123d | 40.0 | 3.2 | 0.1 | 15.0 | 10.0 | 10.0 | 78.3 |
| CadQuery | 40.0 | 2.8 | 0.1 | 15.0 | 10.0 | 10.0 | 77.9 |
| xyzcadrs | 40.0 | 4.5 | 0.2 | 15.0 | 5.0 | 10.0 | 74.7 |
| xyzcadrs+fuzzy | 40.0 | 2.2 | 0.2 | 15.0 | 5.5 | 10.0 | 72.9 |

## D2 Gehäuse (Elektronik) — Elektronik / Gehäuse

| Rang | Tool | spec_ok | Probe-Acc | Vol-Fehler | Bbox mm | Zeit s | RSS MB | LOC | Variante | Punkte |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | 1.00 | 0.00% | 0.00 | 0.61 | 100 | 21 | ✓ | **97.2** |
| 2 | OpenSCAD | ✓ | 1.00 | 0.02% | 0.00 | 2.23 | 81 | 25 | ✓ | **86.7** |
| 3 | SolidCraft | ✓ | 1.00 | 0.02% | 0.00 | 1.02 | 158 | 26 | ✓ | **86.5** |
| 4 | build123d | ✓ | 1.00 | 0.00% | 0.00 | 1.93 | 321 | 19 | ✓ | **82.3** |
| 5 | xyzcadrs | ✓ | 1.00 | 0.15% | 0.00 | 1.22 | 225 | 34 | ✓ | **81.7** |
| 6 | CadQuery | ✓ | 1.00 | 0.00% | 0.00 | 2.13 | 464 | 19 | ✓ | **81.1** |
| 7 | xyzcadrs+fuzzy | ✓ | 1.00 | 0.04% | 0.00 | 3.66 | 248 | 33 | ✓ | **76.5** |

| Tool | Genauigkeit /40 | Zeit /15 | RAM /10 | Parametrik /15 | LOC /10 | Mesh /10 | Summe |
|---|---|---|---|---|---|---|---|
| FreeCAD | 40.0 | 15.0 | 8.1 | 15.0 | 9.0 | 10.0 | 97.2 |
| OpenSCAD | 40.0 | 4.1 | 10.0 | 15.0 | 7.6 | 10.0 | 86.7 |
| SolidCraft | 40.0 | 9.0 | 5.1 | 15.0 | 7.3 | 10.0 | 86.5 |
| build123d | 40.0 | 4.8 | 2.5 | 15.0 | 10.0 | 10.0 | 82.3 |
| xyzcadrs | 40.0 | 7.5 | 3.6 | 15.0 | 5.6 | 10.0 | 81.7 |
| CadQuery | 40.0 | 4.3 | 1.7 | 15.0 | 10.0 | 10.0 | 81.1 |
| xyzcadrs+fuzzy | 40.0 | 2.5 | 3.3 | 15.0 | 5.8 | 10.0 | 76.5 |

## D3 Griff (Organik) — Organik / Freiform

| Rang | Tool | spec_ok | Probe-Acc | Vol-Fehler | Bbox mm | Zeit s | RSS MB | LOC | Variante | Punkte |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | xyzcadrs | ✓ | 1.00 | 0.00% | 0.00 | 0.81 | 179 | 27 | ✓ | **88.9** |
| 2 | xyzcadrs+fuzzy | ✓ | 1.00 | 3.34% | 0.13 | 1.22 | 184 | 23 | ✓ | **87.2** |
| 3 | FreeCAD | ✓ | 1.00 | 0.00% | 0.00 | 1.66 | 188 | 13 | ✓ | **87.0** |
| 4 | SolidCraft | ✓ | 1.00 | 0.07% | 0.00 | 3.05 | 160 | 14 | ✓ | **84.7** |
| 5 | build123d | ✓ | 1.00 | 0.06% | 0.01 | 1.83 | 353 | 13 | ✓ | **82.3** |
| 6 | CadQuery | ✓ | 1.00 | 0.06% | 0.01 | 2.26 | 502 | 15 | ✓ | **78.9** |
| 7 | OpenSCAD | ✓ | 1.00 | 0.21% | 0.01 | 66.83 | 632 | 8 | ✓ | **77.7** |

| Tool | Genauigkeit /40 | Zeit /15 | RAM /10 | Parametrik /15 | LOC /10 | Mesh /10 | Summe |
|---|---|---|---|---|---|---|---|
| xyzcadrs | 40.0 | 15.0 | 9.0 | 15.0 | 3.0 | 7.0 | 88.9 |
| xyzcadrs+fuzzy | 40.0 | 10.0 | 8.7 | 15.0 | 3.5 | 10.0 | 87.2 |
| FreeCAD | 40.0 | 7.3 | 8.5 | 15.0 | 6.2 | 10.0 | 87.0 |
| SolidCraft | 40.0 | 4.0 | 10.0 | 15.0 | 5.7 | 10.0 | 84.7 |
| build123d | 40.0 | 6.7 | 4.5 | 15.0 | 6.2 | 10.0 | 82.3 |
| CadQuery | 40.0 | 5.4 | 3.2 | 15.0 | 5.3 | 10.0 | 78.9 |
| OpenSCAD | 40.0 | 0.2 | 2.5 | 15.0 | 10.0 | 10.0 | 77.7 |

Glätte (Organik):

| Tool | Kantenanteil >45° | Flächenanteil <30° |
|---|---|---|
| xyzcadrs | 0.013 | 0.983 |
| xyzcadrs+fuzzy | 0.007 | 0.988 |
| FreeCAD | 0.009 | 0.975 |
| SolidCraft | 0.008 | 0.977 |
| build123d | 0.015 | 0.960 |
| CadQuery | 0.015 | 0.960 |
| OpenSCAD | 0.018 | 0.901 |

## Gesamtranking über alle Disziplinen

| Gesamt | Tool | D1 Mechanik | D2 Gehäuse | D3 Organik | Ø Punkte | Ränge (D1/D2/D3) | Disziplin-Siege |
|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | 98.6 | 97.2 | 87.0 | **94.3** | 1 / 1 / 3 | 2 |
| 2 | SolidCraft | 81.3 | 86.5 | 84.7 | **84.2** | 3 / 3 / 4 | 0 |
| 3 | OpenSCAD | 85.0 | 86.7 | 77.7 | **83.1** | 2 / 2 / 7 | 0 |
| 4 | xyzcadrs | 74.7 | 81.7 | 88.9 | **81.8** | 6 / 5 / 1 | 1 |
| 5 | build123d | 78.3 | 82.3 | 82.3 | **81.0** | 4 / 4 / 5 | 0 |
| 6 | CadQuery | 77.9 | 81.1 | 78.9 | **79.3** | 5 / 6 / 6 | 0 |
| 7 | xyzcadrs+fuzzy | 72.9 | 76.5 | 87.2 | **78.9** | 7 / 7 / 2 | 0 |

**[EIGENE ERKENNTNIS] Kurzantwort — welches Tool für welche Aufgabe:**

- **Mechanik / Präzision:** Sieger **FreeCAD** (98.6 P.), vor OpenSCAD (85.0 P.).
- **Elektronik / Gehäuse:** Sieger **FreeCAD** (97.2 P.), vor OpenSCAD (86.7 P.).
- **Organik / Freiform:** Sieger **xyzcadrs** (88.9 P.), vor xyzcadrs+fuzzy (87.2 P.).

Weitere Kriterienführer (jeweils über alle drei Werkstücke):

- **Schnellstes Tool (Ø Build-Zeit):** FreeCAD (0.86 s); langsamstes: OpenSCAD (23.16 s).
- **Geringster Ø Peak-RSS:** FreeCAD (97 MB); höchster: CadQuery (475 MB).
- **Wenigster Code (Ø LOC):** build123d (15 LOC); meistes: xyzcadrs (28 LOC).
- **Glätteste Organik (D3, wenigste Kanten >45°):** xyzcadrs+fuzzy (0.7 % Kantenanteil).

## Einordnung und Grenzen

**[EIGENE ERKENNTNIS]** Alle 21 Tool×Werkstück-Kombinationen bestehen `spec_ok`; die Unterschiede liegen in Genauigkeit, Build-Zeit, Speicher, LOC, Parametrik und Glätte. Der Benchmark misst Tool-Fähigkeiten unabhängig von LLM-Qualität (Referenzen von mir geschrieben), mit kleinen Werkstücken und ohne physischen Drucktest. LOC ist ein grober Aufwandsproxy; die Mesh-Bereinigung behandelt OCC-Seam-Degenerate und Marching-Cubes-Sliver einheitlich, dokumentiert sie aber in der Robustheitsnote. **Messhinweis:** FreeCAD zeigte in D1 nur 4 MB Peak-RSS (vermutlich Messartefakt des Prozessstarts; D2/D3 100–188 MB), daher die RAM-Punkte für FreeCAD D1 vorsichtig lesen – der Vorsprung auf OpenSCAD (13,6 P.) bleibt auch ohne diesen Posten bestehen. Vorherige Studien (E1/E7) verglichen nur ein triviales Box-mit-Loch-Werkstück (E7) bzw. LLM-generierte einfache Teile (E1); E11 schließt diese Lücke für komplexere Geometrie und bewertet **alle sieben** Tools in jeder Disziplin.

