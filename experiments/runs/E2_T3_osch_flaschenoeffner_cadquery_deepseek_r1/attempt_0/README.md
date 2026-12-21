# Flaschenöffner-Schlüsselanhänger (T3_osch_flaschenoeffner)

## Zweck
Druckbarer Open-Source-Flaschenöffner als Schlüsselanhänger. Der Körper besteht aus einer
Platte mit 70 x 32 x 6 mm, einem offenen rechteckigen Öffner-Ausschnitt zur +X-Seite und
einem Schlüsselringloch mit 6 mm Durchmesser.

## Druckparameter für FDM (0,4 mm Düse)
- Material: PETG oder PLA
- Schichthöhe: 0,2 mm
- Düse: 0,4 mm
- Füllung: 30 %
- Wände: 3 Perimeter
- Orientierung: flach auf der XY-Ebene, Z nach oben
- Stützstrukturen: nicht erforderlich

## Build-Anleitung
Tool: CadQuery 2.8.0 (headless Python)

Kommando:
```bash
.venv/bin/python part.py
```

Ergebnis: `out.stl` im aktuellen Verzeichnis.

## Lizenz
CERN-OHL-S-2.0 (CERN Open Hardware Licence Version 2 – Strongly Reciprocal).

## Autor
T3 Open Source Hardware Team
