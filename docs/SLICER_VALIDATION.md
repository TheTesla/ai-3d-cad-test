# N1 — Schichtweise Druckbarkeitsanalyse (virtueller Slicer)

**[EIGENE ERKENNTNIS]** Deterministische Schichtanalyse der E16-STL-Dateien (Basisgeometrie, erster Lauf, alle 7 Tools): horizontale Schnitte alle dz = 0,2 mm, Raster 0,25 mm. Gemessen werden Auflagefläche der ersten Schicht, nicht gestützte Fläche je Schicht (Material weiter als dz von der Schicht darunter entfernt → >45°-Überhang), unterteilt in Brücken (Gestaltradius <5 mm) und echte Überhänge, sowie dünne Bereiche (morphologisches Öffnen mit 1,0-mm-Scheibe). Das ist ein **Proxy** — kein G-Code, kein realer Slicer, keine Stützstruktur-Berechnung; die Druckbarkeitsdeutung bleibt `[ANNAHME]`.

Reproduktion: `.venv/bin/python experiments/slice_analysis.py` (GPU-Session `gpu run -g 0`), Auswertung `experiments/analyze_slice.py`.

## Ergebnisse je Bauteil (Mittel über die 7 Tools)

| Bauteil | Werkzeug-Mittel Vol mm³ | Spannweite Vol % | 1. Schicht mm² | nicht gestützt mm² (%) | davon Überhang | davon Brücke | Oberflächen-Überhang mm² | dünn <1 mm ‰ | Islands max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D4 Zahnrad | 17 324 | 0.11 | 1 200 | 1 (0.00 %) | 0 | 1 | 1 206 | 6.9 | 1 |
| D5 Laufrad | 22 330 | 0.11 | 3 661 | 1 (0.00 %) | 0 | 1 | 3 664 | 1.3 | 1 |
| D6 Filter | 36 671 | 0.08 | 2 148 | 1 282 (0.70 %) | 0 | 1 282 | 3 658 | 6.0 | 1 |
| D7 Kettenrad | 23 801 | 0.06 | 1 762 | 0 (0.00 %) | 0 | 0 | 1 762 | 3.5 | 1 |
| D8 Wärmetauscher | 43 929 | 0.15 | 2 826 | 2 518 (1.15 %) | 2 517 | 1 | 5 382 | 1.5 | 7 |
| D9 Kupplung | 30 379 | 0.81 | 1 787 | 1 455 (0.96 %) | 1 402 | 52 | 3 270 | 0.7 | 1 |
| D10 Lagerbock | 34 449 | 0.06 | 2 003 | 504 (0.29 %) | 0 | 504 | 2 860 | 1.7 | 3 |
| D11 Evolventenrad | 19 238 | 0.11 | 1 333 | 0 (0.00 %) | 0 | 0 | 1 336 | 4.9 | 6 |
| D12 Klemmplatte | 23 878 | 0.05 | 1 448 | 73 (0.06 %) | 0 | 73 | 1 744 | 0.1 | 1 |

## Bewertung

**[EIGENE ERKENNTNIS]** Die Schichtanalyse ergänzt die binäre `printable`-Proxy-Metrik um konkrete Druckgeometrie und trennt drei Fälle:

- **Ohne Stützen druckbar (keine echten Überhänge):** D4 Stufenzahnrad, D5 Pumpenlaufrad, D7 Kettenrad, D11 Evolventenzahnrad (Überhangfläche 0–0,4 mm², nur Rasterartefakte) sowie D12 Klemmplatte (58–103 mm² flacher Fasen-/Verrundungsauslauf, als Brücke eingestuft). Die großen Auflageflächen (1 150–3 680 mm²) sichern die Haftung.
- **Brücken statt Stützen:** D6 Faltenfilter (ca. 1 320 mm² an der oberen Endkappe über den Falten, Gestaltradius <5 mm → brückenfähig bei 2 mm Randbreite) und D10 Stehlager (500–505 mm² Unterseite des Gehäusezylinders, Spannweite ≤26 mm → klassische Brücke, ggf. Stützen sinnvoll).
- **Echte Überhänge → Stützen oder Umorientierung nötig:** **D8 Wärmetauscher** (2 516–2 524 mm²: die obere Rohrplatte Ø60 liegt frei über dem Rohrbündel) und **D9 Flanschkupplung** (1 374–1 419 mm²: der obere Flansch Ø50 kragt über dem Hub aus) sind im Liegendruck NICHT stützenfrei; das war weder aus `spec_ok` noch aus dem bisherigen Proxy ableitbar. Konstruktiv sauber wäre D8 liegend auf einer Rohrplatte zu drucken (dann ist die obere Platte eine Brücke) und D9 mit der Achse senkrecht (dann sind beide Flansche Ringe ohne Überhang) — beides wurde hier noch nicht geslicet.

**[EIGENE ERKENNTNIS]** Werkzeugvergleich bei identischer Sollgeometrie: Die geslicten Volumina stimmen über alle 7 Tools bis auf 0,05–0,8 % überein (B-Rep und implizite Felder); größere Abweichungen zeigen sich in der **Auflagefläche der ersten Schicht** (implizite Tools xyzcadrs/fuzzy bis zu ~5 % kleiner, weil Marching Cubes bei 0,5 mm Außenkanten abrundet) und bei D6 im nicht gestützten Bereich (implizit 1 176 vs. ~1 325 mm², ~11 % weniger — glattere Faltenkanten). Für Druckbarkeitsaussagen ist die Auflösung impliziter Felder also ein messbarer Faktor, für die Werkzeugwahl aber nicht entscheidend.

## Einordnung und Grenzen
- dz = 0,2 mm ist eine typische Schichthöhe, aber kein G-Code: Dünnwand-/Brückenschwellen sind Heuristiken (1,0 mm bzw. 5 mm Radius), keine FEA/Slicer-Regeln (`[ANNAHME]`).
- Die Überhang-Schwelle entspricht 45° (Lateraldistanz dz pro Schicht); ein Pixel Dilatation entspricht 0,25 mm statt 0,20 mm — leichte Überschätzung der Stützbarkeit.
- Nur Basisgeometrie, nicht die Varianten; die Werte je Tool variieren um ±0,2 % (Mittelwerttabelle in `experiments/results/n1_slice.json`, 63 Datensätze).
- Nächster Schritt wäre ein echter Slicer-Lauf (CuraEngine/PrusaSlicer fehlen in der Umgebung) mit Stützstruktur-Volumen und Druckzeit.
