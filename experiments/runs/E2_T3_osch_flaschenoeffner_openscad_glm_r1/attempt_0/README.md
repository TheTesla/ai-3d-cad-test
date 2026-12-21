# Open-Source-Flaschenöffner-Schlüsselanhänger

**SPDX-License-Identifier: CERN-OHL-S-2.0**

## Zweck
Ein kompakter Flaschenöffner als Schlüsselanhänger, vollständig parametrisch in
OpenSCAD modelliert und für FDM-3D-Druck optimiert. Der Hebel-Ausschnitt an der
+X-Seite dient zum Öffnen von Kronkorken-Flaschen, das Durchgangsloch (Ø 6 mm)
an der -X-Seite nimmt einen Standard-Schlüsselring auf.

## Abmessungen
- Körper: 70 mm (X) × 32 mm (Y) × 6 mm (Z), Eckenradius 5 mm
- Öffner-Ausschnitt: x ∈ [19, 35], y ∈ [-8, 8], durch die volle Dicke, offen zur +X-Seite
- Schlüsselringloch: Ø 6 mm, Zentrum (x = -25, y = 0), Durchgang entlang Z

## Druckparameter (FDM, 0.4 mm Düse)
| Parameter | Wert |
|---|---|
| Material | PETG (alternativ PLA) |
| Düse | 0.4 mm |
| Schichthöhe | 0.2 mm |
| Füllung (Infill) | 40 %, Gyroid oder Grid |
| Orientierung | flach liegend, Z=0 auf der Druckplatte (keine Stützen nötig) |
| Perimeter/Wände | 3 |
| Top/Bottom Layers | 4 |
| Druckspeed | 40–60 mm/s |

Hinweis: Das Teil liegt flach auf der Platte; alle Kanten sind druckbar,
Überhänge und Stützen sind nicht erforderlich.

## Build-Anleitung
Voraussetzung: OpenSCAD 2021.01 (oder kompatibel), headless-fähig.

```bash
openscad -o out.stl part.scad
```

Die Datei `out.stl` wird im aktuellen Arbeitsverzeichnis erzeugt und kann
direkt in den Slicer (z. B. PrusaSlicer, Cura) importiert werden.

## Lizenz
Dieses Projekt ist unter der **CERN Open Hardware Licence Version 2 - Strongly
Reciprocal (CERN-OHL-S-2.0)** lizenziert. Die vollständige Lizenztext-Version ist
verfügbar unter: https://ohwr.org/cern_ohl_s_v2.txt
Siehe auch die Datei `LICENSE` in diesem Repository.

## Autor
CAD Engineer (R2) — Open-Source-Hardware-Proband, kontrolliertes Experiment T3_osch_flaschenoeffner.
