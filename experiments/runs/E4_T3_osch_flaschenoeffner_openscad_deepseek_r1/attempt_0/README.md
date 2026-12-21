# Open-Source Flaschenöffner-Schlüsselanhänger

**Zweck:** Druckbarer Flaschenöffner im Schlüsselanhänger-Format als Open-Source-Hardware.
Der Körper ist eine 70 × 32 × 6 mm Platte mit gerundeten Ecken (R5), einem
offenen Flaschenöffner-Ausschnitt (16 × 16 mm, ab x = 19 mm nach +X offen)
und einem Ringloch (Ø 6 mm) für den Schlüsselring.

## Technische Daten
- Maße (Bounding-Box): 70 × 32 × 6 mm
- Außeneckenradius: 5 mm (vier vertikale Ecken in der XY-Ebene)
- Öffner-Aussparung: x ∈ [19, 35] mm, y ∈ [−8, 8] mm, durchgehend in Z
- Ringloch: Ø 6 mm, Zentrum (−25, 0) mm, durchgehend in Z
- Einheiten: mm, Z nach oben

## Druckparameter (FDM)
- Material: PLA (alternativ PETG)
- Schichthöhe: 0,2 mm
- Düse: 0,4 mm
- Füllung: 40 % (Gyroid oder Grid)
- Wände: 3 Perimeter
- Orientierung: flach auf dem Druckbett liegend (Z nach oben, wie konstruiert)
- Stützen: nicht erforderlich (flache Platte, Durchgänge senkrecht)
- Haftung: Brim optional bei PLA

## Build-Anleitung
Tool: OpenSCAD 2021.01 (headless)

Kommando im Projektverzeichnis:
```
openscad -o out.stl part.scad
```
Ergebnis: `out.stl` im aktuellen Arbeitsverzeichnis.

## Lizenz
CERN Open Hardware Licence Version 2 – Strongly Reciprocal (CERN-OHL-S-2.0).
Siehe beiliegende Datei `LICENSE`.

## Autor
Open-Source-Hardware-Projekt T3_osch_flaschenoeffner
(Beiträge willkommen unter den Bedingungen der CERN-OHL-S-2.0).
