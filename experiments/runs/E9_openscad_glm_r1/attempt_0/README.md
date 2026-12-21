# TriDock — Desk Cable Dock

SPDX-License-Identifier: CERN-OHL-S-2.0

## Zweck
TriDock ist ein Kabel-Dock für den Schreibtischrand: Eine Basisplatte mit
einer vertikalen Steg-Fin hält drei Ladekabel (USB-C, Lightning, Micro-USB)
griffbereit an definierten Positionen. Die Kabel werden von oben in
teardrop-förmige Schlitze eingehängt und rutschen nicht heraus, bleiben
aber mit einer Hand entnehmbar.

## Funktion
- Drei teardrop-Schlitze (Ø 9.5 / 7.5 / 8.5 mm) mit Öffnung nach oben:
  Kabel lassen sich von oben einsetzen, ohne Stecker abzuschrauben.
- 45°-Gussets an beiden Seiten der Fin sorgen für Steifigkeit.
- Angeschrägte Vorderkante der Basisplatte und Einlauf-Fasen an den
  Schlitzen erleichtern das Einfädeln.
- Vier versenkte Taschen (Ø 10 × 1.5 mm) an der Unterseite für optionale
  rutschfeste TPU-Pads oder Filzgleiter.
- Alle Wände ≥ 2 mm; keine Überhänge > 45°; stützenfreier FDM-Druck.

## Druckparameter (FDM, 0.4 mm Düse, PLA oder PETG)
| Parameter        | Wert                    |
|------------------|-------------------------|
| Schichthöhe      | 0.2 mm                  |
| Wandungen        | 3 Perimeter (≈ 1.2 mm)  |
| Infill           | 25 % Gyroid             |
| Ober-/Unterseiten| 4 Lagen                 |
| Stützen          | keine erforderlich      |
| Haftung          | Brim optional           |
| Druckzeit        | ca. 35–45 min           |
| Bauraum          | 90 × 40 × 32 mm (passt in 220×220×250) |

## Build-Anleitung
Voraussetzung: OpenSCAD 2021.01 (oder kompatibel).

```bash
openscad -o out.stl part.scad
```

Die erzeugte `out.stl` anschließend mit dem Slicer der Wahl (PrusaSlicer,
Cura, …) slicen und drucken. Alle Maße sind als Parameter am Anfang von
`part.scad` benannt und können angepasst werden (z. B. Schlitzdurchmesser
für Sonderkabel, Fin-Höhe, Basisgröße).

## Autor
CAD Engineer (R2), kontrolliertes Experiment — offener Auftrag
Open Source Hardware, Schreibtisch-Bauteil.

## Lizenz
CERN Open Hardware Licence Version 2 — Strongly Reciprocal
(CERN-OHL-S-2.0). Siehe LICENSE.
