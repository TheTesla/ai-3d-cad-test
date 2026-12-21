# Open-Source Flaschenöffner-Schlüsselanhänger

## Zweck
Ein kompakter Flaschenöffner als Schlüsselanhänger, komplett 3D-druckbar (FDM).
Der rechteckige Ausschnitt an der +X-Seite greift unter den Kronenkorken, das
Durchgangsloch (Ø 6 mm) an der -X-Seite nimmt einen Schlüsselring auf.

## Abmessungen
- Körper: 70 x 32 x 6 mm (X x Y x Z), x in [-35,35], y in [-16,16], z in [0,6]
- Eckradius (XY): 5 mm an allen vier Außenecken
- Öffner-Ausschnitt: x in [19,35], y in [-8,8], durch die volle Dicke, offen zur +X-Seite
- Schlüsselringloch: Ø 6 mm, Zentrum (-25, 0), Durchgang entlang Z

## Druckparameter (FDM, 0.4 mm Düse)
- Material: PETG (alternativ PLA; PETG für höhere Zähigkeit am Öffner-Ausschnitt)
- Düse: 0.4 mm
- Schichthöhe: 0.2 mm
- Füllung (Infill): 100 % (für Steifigkeit am Öffner-Ausschnitt)
- Orientierung: flach liegend, z in [0,6] nach oben (Druckfläche = Unterseite der Platte)
- Perimeter/Wände: 3
- Top/Bottom Layers: 5
- Stützmaterial: nicht erforderlich
- Haft: Brim optional, erste Schicht 0.2 mm

## Build-Anleitung
Das Teil wird mit dem Tool `xyzcadrs` (Version 0.4.1) als implizites Feld gerendert
und als STL exportiert.

Voraussetzungen: Projekt-Virtualenv mit `numba` und `xyzcadrs` installiert.

Kommando im Projektverzeichnis (dort liegt `part.py`):

```
.venv/bin/python part.py
```

Das Skript erzeugt `out.stl` im aktuellen Arbeitsverzeichnis (Auflösung 0.4 mm).
Die STL kann direkt in einem Slicer (z. B. PrusaSlicer, Cura) geladen und gedruckt werden.

## Lizenz
CERN Open Hardware Licence Version 2 - Strongly Reciprocal (CERN-OHL-S-2.0).
Siehe Datei `LICENSE` (SPDX-License-Identifier: CERN-OHL-S-2.0).

## Autor
Open Source Hardware Projekt - T3_osch_flaschenoeffner
