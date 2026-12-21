# Open-Source-Flaschenöffner-Schlüsselanhänger (T3_osch_flaschenoeffner)

## Zweck

Parametrisch erzeugter, 3D-druckbarer Flaschenöffner-Schlüsselanhänger als
Open-Source-Hardware-Bauteil. Der Körper ist eine Platte mit 70 mm x 32 mm x
6 mm, gerundeten Ecken (R = 5 mm), einem zur +X-Seite offenen
Flaschenöffner-Ausschnitt (x = 19..35 mm, y = -8..8 mm) und einem
Schlüsselring-Durchgangsloch (D = 6 mm, Zentrum x = -25 mm, y = 0 mm).
Alle Maße sind in Millimetern, Z zeigt nach oben.

## Druckparameter (FDM, 0,4-mm-Düse)

- Material: PETG (alternativ PLA)
- Schichthöhe: 0,2 mm
- Düsendurchmesser: 0,4 mm
- Wandlinien: 3 (ca. 1,2 mm)
- Füllung: 25 % (Grid/Cubic)
- Orientierung: flach auf Z = 0, Z nach oben
- Stützstrukturen: nicht erforderlich
- Drucktemperatur (PETG): 230–245 °C Düse, 70–80 °C Bett

## Build-Anleitung

Tool: xyzcadrs 0.4.1 (Rust-Renderer für implizite Felder mit numba-Feld).

Kommando im Projektverzeichnis:

```bash
.venv/bin/python part.py
```

Ergebnis: `out.stl` im aktuellen Verzeichnis. Die Auflösung ist über
`RES_MM = 0.4` in `part.py` parametrisiert. Anschließend die STL-Datei im
Slicer laden und mit den oben genannten Parametern drucken.

## Lizenz

CERN Open Hardware Licence Version 2 – Strongly Reciprocal
(SPDX-License-Identifier: CERN-OHL-S-2.0). Siehe `LICENSE`.

## Autor

OSHW-Projekt / CAD Engineer – Open-Source-Hardware-Beitrag.
