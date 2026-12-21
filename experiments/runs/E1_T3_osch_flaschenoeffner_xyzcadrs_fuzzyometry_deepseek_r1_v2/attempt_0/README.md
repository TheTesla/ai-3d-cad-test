# Open-Source-Flaschenöffner-Schlüsselanhänger

## Zweck
Druckbarer Flaschenöffner-Schlüsselanhänger als Open-Source-Hardware. Der Körper ist eine Platte
mit 70 mm x 32 mm x 6 mm, gerundeten vertikalen Außenecken (R5), einem offenen
Flaschenöffner-Ausschnitt zur +X-Seite (19 mm bis 35 mm in X, ±8 mm in Y) und einem
Durchgangsloch für den Schlüsselring (Ø 6 mm bei X = -25 mm, Y = 0 mm). Alle Maße in Millimetern,
Z nach oben.

## Druckparameter (FDM)
- Material: PETG (alternativ PLA)
- Düse: 0,4 mm
- Schichthöhe: 0,2 mm
- Füllung: 20–30 %
- Wände/Perimeters: 3
- Orientierung: flach auf der XY-Ebene liegend, Z nach oben; keine Stützen erforderlich
- Druckbett-Haftung: optional Brim, je nach Drucker

## Build-Anleitung
Tool: `xyzcadrs` 0.4.1 mit `fuzzyometry` 0.0.11 (Python/Numba SDF-Renderer).

Kommando im Projektverzeichnis:
```bash
.venv/bin/python part.py
```
Das Skript erzeugt `out.stl` im aktuellen Arbeitsverzeichnis. Alternativ kann die passende
Python-Umgebung mit installierten Paketen verwendet werden:
```bash
python part.py
```
Anschließend `out.stl` im Slicer mit den oben genannten Parametern slicen und drucken.

## Lizenz
CERN Open Hardware Licence Version 2 – Strongly Reciprocal (CERN-OHL-S-2.0).
SPDX-License-Identifier: CERN-OHL-S-2.0

## Autor
Open-Source-Hardware-Projekt / CAD Engineer
