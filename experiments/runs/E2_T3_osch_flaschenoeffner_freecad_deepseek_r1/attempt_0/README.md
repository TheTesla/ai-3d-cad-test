# Open-Source Flaschenöffner-Schlüsselanhänger

## Zweck
Druckbarer Flaschenöffner-Schlüsselanhänger als Open-Source-Hardware-Teil.
Der Körper ist eine 70 x 32 x 6 mm Platte mit gerundeten Ecken (Radius 5 mm),
einem offenen Flaschenöffner-Ausschnitt an der +X-Seite und einem
Schlüsselringloch mit 6 mm Durchmesser.

## Druckparameter (FDM, 0,4 mm Düse)
- Material: PETG (alternativ PLA)
- Schichthöhe: 0,2 mm
- Düse: 0,4 mm
- Füllung: 25 %
- Wandlinien: 3
- Orientierung: flach auf dem Druckbett, Z nach oben
- Stützstrukturen: nicht erforderlich

## Build-Anleitung
Tool: FreeCAD 1.1.3 headless (`freecadcmd`)

Kommando im Projektverzeichnis:

```bash
freecadcmd part.py
```

Ergebnis: `out.stl` im aktuellen Arbeitsverzeichnis.

## Lizenz
CERN-OHL-S-2.0 (CERN Open Hardware Licence Version 2 - Strongly Reciprocal).
Siehe Datei `LICENSE`.

## Autor
Open Source Hardware Projekt / CAD Engineer
