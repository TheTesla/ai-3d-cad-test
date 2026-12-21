# Open-Source-Flaschenöffner-Schlüsselanhänger

## Zweck
Ein kompakter Flaschenöffner als Schlüsselanhänger, komplett 3D-druckbar (FDM).
Der rechteckige Ausschnitt an der +X-Seite greift unter den Kronenkorken, das
Durchgangsloch (Ø 6 mm) an der -X-Seite nimmt einen Standard-Schlüsselring auf.

## Abmessungen
- Körper: 70 x 32 x 6 mm (X x Y x Z), Eckenradius 5 mm
- Öffner-Ausschnitt: x in [19, 35], y in [-8, 8], durch die volle Dicke, offen zur +X-Seite
- Schlüsselringloch: Ø 6 mm, Zentrum (-25, 0), Durchgang entlang Z

## Druckparameter (FDM, 0.4 mm Düse)
- Material: PETG (alternativ PLA)
- Düse: 0.4 mm
- Schichthöhe: 0.2 mm
- Füllung: 40 % (Gyroid oder Grid)
- Wandungen: 3 Perimeter
- Orientierung: flach liegend (Z-Achse des Modells = Druckrichtung nach oben)
- Stützen: nicht erforderlich
- Infill-Top/Bottom-Layers: 4

## Build-Anleitung
Das Teil wird mit `xyzcadrs` (0.4.1) und `fuzzyometry` (0.0.11) als SDF gerendert
und als STL exportiert.

Voraussetzungen: Python-Projekt mit aktivem venv, in dem `xyzcadrs`,
`fuzzyometry` und `numba` installiert sind.

Build (im Projektverzeichnis, in dem `part.py` liegt):

```bash
.venv/bin/python part.py
```

Das Skript erzeugt `out.stl` im aktuellen Verzeichnis. Die STL kann direkt in
einen Slicer (z. B. PrusaSlicer, Cura) geladen werden.

## Lizenz
CERN Open Hardware Licence Version 2 - Strongly Reciprocal
SPDX-License-Identifier: CERN-OHL-S-2.0
Siehe Datei `LICENSE`.

## Autor
Open Source Hardware Projekt - T3_osch_flaschenoeffner
