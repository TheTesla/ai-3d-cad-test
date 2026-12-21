# Open-Source-Flaschenöffner-Schlüsselanhänger (T3_osch_flaschenoeffner)

## Zweck
Parametrischer, druckbarer Flaschenöffner-Schlüsselanhänger als Open-Source-Hardware.
Der Körper besteht aus einer 70 × 32 × 6 mm Platte mit gerundeten Außenecken (R5),
einer offenen Flaschenöffner-Aussparung zur +X-Seite und einem Schlüsselringloch
(Durchmesser 6 mm) bei x = −25 mm.

## Druckparameter (FDM, 0.4 mm Düse)
- Material: PETG (alternativ PLA)
- Düse: 0.4 mm
- Schichthöhe: 0.20 mm
- Füllung: 30 %
- Wände: 3 Perimeter
- Stützstrukturen: nicht erforderlich
- Orientierung: flach auf der XY-Ebene, Z = 0 unten; Außenkontur in der Druckebene
- Empfohlene Betthaftung: optional Brim, je nach Drucker

## Build-Anleitung (CAD → STL)
Tool: build123d 0.15.0 (headless Python)

Kommando im Projektverzeichnis:
```bash
.venv/bin/python part.py
```

Ergebnis: `out.stl` im aktuellen Arbeitsverzeichnis.
Das Modell ist ein zusammenhängender, wasserdichter Körper mit den Maßen
70 × 32 × 6 mm.

## Lizenz
CERN Open Hardware Licence Version 2 – Strongly Reciprocal (CERN-OHL-S-2.0).
Siehe Datei `LICENSE` und https://ohwr.org/cern_ohl_s_v2.txt

## Autor
CAD Engineer / Open-Source-Hardware-Projekt „T3_osch_flaschenoeffner“
