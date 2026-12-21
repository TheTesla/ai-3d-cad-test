# Open-Source Flaschenöffner-Schlüsselanhänger

**Projekt:** T3_osch_flaschenoeffner
**Lizenz:** CERN-OHL-S-2.0 (CERN Open Hardware Licence Version 2 – Strongly Reciprocal)
**Autor:** T3 Open Source Hardware Contributors

## Zweck

Der Flaschenöffner-Schlüsselanhänger ist ein parametrisches Open-Source-Hardware-Bauteil
für den FDM-3D-Druck. Die flache Platte (70 mm x 32 mm x 6 mm) besitzt an der +X-Seite
einen offenen rechteckigen Ausschnitt (x = 19..35 mm, y = -8..8 mm) als
Flaschenöffner-Kante sowie ein Durchgangsloch (Ø 6 mm) bei (x = -25 mm, y = 0) zur
Aufnahme eines Schlüsselrings. Alle vier vertikalen Außenecken sind mit Radius 5 mm
gerundet.

## Druckparameter (FDM, 0,4 mm Düse)

| Parameter        | Wert                          |
|------------------|-------------------------------|
| Material         | PETG (alternativ PLA)         |
| Düsendurchmesser | 0,4 mm                        |
| Schichthöhe      | 0,2 mm                        |
| Wandlinien       | 3 (≈ 1,2 mm Wandstärke)       |
| Füllung          | 25 % (Gyroid oder Grid)       |
| Stützstrukturen  | nicht erforderlich            |
| Orientierung     | flachliegend, große Fläche auf dem Druckbett (Z = Plattendicke 6 mm) |
| Betttemperatur   | 80 °C (PETG) / 60 °C (PLA)    |

Die Aussparung ist über die volle Dicke offen und benötigt keine Stützen.
Für hohe Belastung kann die Füllung auf 40–50 % erhöht werden.

## Build-Anleitung

Voraussetzung: OpenSCAD 2021.01 (headless/CLI).

```bash
openscad -o out.stl part.scad
```

Das Kommando erzeugt `out.stl` im aktuellen Arbeitsverzeichnis. Die Datei ist
wasserdicht und direkt slicbar.

## Lizenz

Dieses Design steht unter der **CERN Open Hardware Licence Version 2 – Strongly Reciprocal**
(SPDX: `CERN-OHL-S-2.0`). Der vollständige Lizenztext ist unter
<https://ohwr.org/cernohl> verfügbar; siehe auch die Datei `LICENSE`.
