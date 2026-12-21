# E18 — Wie erfolgreich bauen die 7 CAD-Tools die E17-Baugruppen-Komponenten?

**[EIGENE ERKENNTNIS]** Vier repräsentative, komplexe Bauteile der E17-Baugruppen (Schraubstock-Grundkörper, schrägverzahntes Evolventenzahnrad z17, Schraubzwingen-Schiene mit 12 Rastlöchern, CVT-Kegelscheibe) wurden in allen sieben Tools idiomatisch nachgebaut und gegen die B-Rep-Referenz aus CadQuery geprüft (Wasserdichtheit, 1 Körper, Punktproben, Volumen, Bounding-Box, Zeit, RAM, Quellzeilen). Rohdaten: `experiments/results/e18_e17_matrix.json`, Generator: `experiments/e18_e17_tool_matrix.py`.

**Bewertung (100 P.):** Build/Export OK 10 · wasserdicht & 1 Körper 10 · Punktproben 25 · Bbox ≤ 1 mm 10 · Volumen innerhalb Toleranz 15 · Zeit 10 · RAM 5 · LOC 5 · Funktions-/Feature-Treue 10 (0 bei Abweichung, z. B. Stirnrad statt Schrägzahnrad).

## Erfolgsmatrix (Punkte; ✓ = spezifikationskonform, ◐ = gebaut mit Abweichung, ✗ = Fehler)

| Bauteil | OpenSCAD | CadQuery | build123d | FreeCAD | SolidCraft | xyzcadrs | xyzcadrs+fuzzy |
|---|---|---|---|---|---|---|---|
| E1 Schraubstockkörper | ✓ 92.5 | ✓ 88.5 | ✓ 89.5 | ✓ 99.3 | ✓ 96.9 | ✓ 86.7 | ✓ 86.6 |
| E2 Schrägzahnrad z17 | ✓ 88.7 | ✓ 85.7 | ✓ 85.8 | ✓ 85.7 | ◐ 53.9 | ✓ 91.4 | ✓ 91.3 |
| E3 Schienenprofil | ✓ 92.2 | ✓ 87.1 | ✓ 88.3 | ✓ 98.3 | ✓ 95.9 | ✓ 87.3 | ✓ 87.2 |
| E4 CVT-Kegelscheibe | ✓ 86.2 | ✓ 86.2 | ✓ 86.2 | ✓ 100.0 | ✓ 89.5 | ✓ 83.3 | ✓ 83.0 |

**Erfolgsquote:** 27/28 voll spezifikationskonform, 1/28 eingeschränkt, 0/28 Fehlschläge.

## Detailtabellen je Bauteil

### E1 Schraubstockkörper — Grundkörper 235×90×84, 3 Quader/1 Rohr gefügt, 7 Bohrungen in X-Richtung, 4 Montagebohrungen Z

Referenz: Volumen 361525.8 mm³, Bbox [235.0, 90.0, 84.0], Toleranz 1.00 %, 12 Punktproben.

| # | Tool | Build | wasserdicht | Proben | Vol.err % | Bbox mm | t s | RAM MB | LOC | Punkte | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | ✓ | 100% | 0.001 | 0.00 | 0.61 | 78 | 17 | **99.3** |  |
| 2 | SolidCraft | ✓ | ✓ | 100% | 0.021 | 0.00 | 0.61 | 149 | 17 | **96.9** |  |
| 3 | OpenSCAD | ✓ | ✓ | 100% | 0.003 | 0.00 | 2.44 | 76 | 15 | **92.5** |  |
| 4 | build123d | ✓ | ✓ | 100% | 0.000 | 0.00 | 1.83 | 320 | 15 | **89.5** |  |
| 5 | CadQuery | ✓ | ✓ | 100% | 0.000 | 0.00 | 2.05 | 466 | 16 | **88.5** |  |
| 6 | xyzcadrs | ✓ | ✓ | 100% | 0.001 | 0.00 | 2.03 | 299 | 31 | **86.7** |  |
| 7 | xyzcadrs+fuzzy | ✓ | ✓ | 100% | 0.001 | 0.00 | 2.03 | 299 | 32 | **86.6** |  |

### E2 Schrägzahnrad z17 — Schrägzahnrad m_n=2, β=15°, z=17, b=16, Evolvente, Backlash 0,08, Bohrung Ø10,2

Referenz: Volumen 13727.7 mm³, Bbox [39.19939013394282, 16.0, 39.19939013394282], Toleranz 0.60 %, 9 Punktproben.

| # | Tool | Build | wasserdicht | Proben | Vol.err % | Bbox mm | t s | RAM MB | LOC | Punkte | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | xyzcadrs | ✓ | ✓ | 100% | 0.025 | 0.03 | 1.01 | 169 | 30 | **91.4** |  |
| 2 | xyzcadrs+fuzzy | ✓ | ✓ | 100% | 0.025 | 0.03 | 1.01 | 172 | 31 | **91.3** |  |
| 3 | OpenSCAD | ✓ | ✓ | 100% | 0.043 | 0.01 | 4.46 | 242 | 6 | **88.7** |  |
| 4 | build123d | ✓ | ✓ | 100% | 0.007 | 0.20 | 2.94 | 405 | 14 | **85.8** |  |
| 5 | CadQuery | ✓ | ✓ | 100% | 0.002 | 0.20 | 2.62 | 542 | 13 | **85.7** |  |
| 6 | FreeCAD | ✓ | ✓ | 100% | 0.008 | 0.20 | 3.38 | 369 | 14 | **85.7** |  |
| 7 | SolidCraft | ✓ | ✓ | 56% | 1.847 | 23.20 | 0.61 | 154 | 5 | **53.9** | Stirnrad statt Schrägzahnrad (gear.insert ohne Helix-Option) |

### E3 Schienenprofil — Führungsschiene 300×25×8 mit 12 Rastlöchern Ø7 (Teilung 20 mm)

Referenz: Volumen 56305.5 mm³, Bbox [300.0, 25.0, 8.0], Toleranz 0.40 %, 10 Punktproben.

| # | Tool | Build | wasserdicht | Proben | Vol.err % | Bbox mm | t s | RAM MB | LOC | Punkte | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | ✓ | 100% | 0.001 | 0.00 | 0.41 | 80 | 6 | **98.3** |  |
| 2 | SolidCraft | ✓ | ✓ | 100% | 0.067 | 0.00 | 0.41 | 141 | 7 | **95.9** |  |
| 3 | OpenSCAD | ✓ | ✓ | 100% | 0.011 | 0.00 | 1.83 | 65 | 5 | **92.2** |  |
| 4 | build123d | ✓ | ✓ | 100% | 0.003 | 0.00 | 1.83 | 316 | 5 | **88.3** |  |
| 5 | xyzcadrs | ✓ | ✓ | 100% | 0.079 | 0.00 | 1.01 | 195 | 15 | **87.3** |  |
| 6 | xyzcadrs+fuzzy | ✓ | ✓ | 100% | 0.079 | 0.00 | 1.02 | 196 | 16 | **87.2** |  |
| 7 | CadQuery | ✓ | ✓ | 100% | 0.003 | 0.00 | 1.83 | 463 | 6 | **87.1** |  |

### E4 CVT-Kegelscheibe — Kegelscheibe Ø120, Scheibe 10, Nabe Ø44×10, Konus 60→32 (12,4°), Bohrung Ø16,4

Referenz: Volumen 164887.5 mm³, Bbox [120.0, 26.16, 120.0], Toleranz 1.00 %, 12 Punktproben.

| # | Tool | Build | wasserdicht | Proben | Vol.err % | Bbox mm | t s | RAM MB | LOC | Punkte | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | FreeCAD | ✓ | ✓ | 100% | 0.049 | 0.00 | 0.20 | 4 | 7 | **100.0** |  |
| 2 | SolidCraft | ✓ | ✓ | 100% | 0.033 | 0.00 | 0.41 | 151 | 8 | **89.5** |  |
| 3 | OpenSCAD | ✓ | ✓ | 100% | 0.009 | 0.00 | 1.01 | 56 | 9 | **86.2** |  |
| 4 | build123d | ✓ | ✓ | 100% | 0.006 | 0.04 | 1.82 | 305 | 7 | **86.2** |  |
| 5 | CadQuery | ✓ | ✓ | 100% | 0.000 | 0.04 | 1.82 | 457 | 7 | **86.2** |  |
| 6 | xyzcadrs | ✓ | ✓ | 100% | 0.045 | 0.00 | 1.42 | 242 | 20 | **83.3** |  |
| 7 | xyzcadrs+fuzzy | ✓ | ✓ | 100% | 0.045 | 0.00 | 1.62 | 247 | 21 | **83.0** |  |

## Zusammenfassung je Werkzeug

| Tool | Ø Punkte | voll konform | eingeschränkt | Fehler | Ø Zeit s | Ø LOC |
|---|---|---|---|---|---|---|
| OpenSCAD | 89.9 | 4 | 0 | 0 | 2.43 | 8.8 |
| CadQuery | 86.9 | 4 | 0 | 0 | 2.08 | 10.5 |
| build123d | 87.5 | 4 | 0 | 0 | 2.10 | 10.2 |
| FreeCAD | 95.8 | 4 | 0 | 0 | 1.15 | 11.0 |
| SolidCraft | 84.0 | 3 | 1 | 0 | 0.51 | 9.2 |
| xyzcadrs | 87.2 | 4 | 0 | 0 | 1.37 | 24.0 |
| xyzcadrs+fuzzy | 87.0 | 4 | 0 | 0 | 1.42 | 25.0 |

## Befunde

- **Alle 7 Tools bauten alle 4 Bauteile geometrisch erfolgreich** (28/28 Läufe exit 0, wasserdicht, 1 Körper). 27/28 erfüllen die volle Spezifikation (Proben 100 %, Bbox ≤ 1 mm, Volumen in Toleranz).
- **Einzige Einschränkung: SolidCraft beim Schrägzahnrad (◐).** Das native `gear.insert` erzeugt ein Stirnrad um die Z-Achse (keine Helix-Option, kein Achsparameter); das Bauteil ist damit geometrisch richtig als Evolventen-Stirnrad, aber nicht als Schrägzahnrad gebaut (Vol.err 1,85 %, Bbox-Abweichung 23,2 mm durch Achslage; Drehung müsste über eine separate Transformationsoperation erfolgen).
- **OpenSCAD** liefert auch das Schrägzahnrad exakt über `linear_extrude(twist=…)` — brauchte aber die korrekte Twist-Phasenkompensation (`rotate(-twist/2)`), T 4,5 s, 242 MB RAM. Alle CSG-Bauteile in 1,0–2,4 s.
- **FreeCAD** ist bei CSG-Bauteilen am schnellsten (0,20–0,61 s, 4–80 MB) und liegt beim Zahnrad (3,4 s) im Mittelfeld. - **xyzcadrs (+fuzzyometry)** stellte den Grundkörper, die Schiene und die Kegelscheibe als implizite Felder in 1,0–1,6 s und 168–247 MB dar (Vol.err ≤ 0,08 %), und auch das Evolventen-Schrägzahnrad als analytisches Feld in 1,0 s (Vol.err 0,025 %, Bbox 0,03 mm) — bemerkenswert für einen Feldrenderer, aber nur mit handgeschriebener Zahnflanken-Gleichung und ohne Baugruppen-/Parametrik-Komfort.
- **CadQuery/build123d** liefern die exakten B-Rep-Referenzen (Vol.err ≤ 0,007 %, Bbox ≤ 0,20 mm), brauchen aber mit 305–543 MB deutlich mehr RAM; die Laufzeiten liegen bei 1,4–3,0 s.
- **Lehre:** Die in E17 verwendete CadQuery-Geometrie ist in allen 7 Tools nachbaubar; der Unterschied liegt in der Werkzeugstärke (native Zahnrad-/Feature-Befehle, Speicher, Twist-Tricks) und in der Baugruppen-/Prüf-Ebene (vgl. docs/ASSEMBLY_TOOLS.md), nicht in der Grundgeometrie.
