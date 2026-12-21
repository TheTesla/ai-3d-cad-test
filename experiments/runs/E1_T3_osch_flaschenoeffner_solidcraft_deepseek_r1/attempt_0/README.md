# Flaschenöffner-Schlüsselanhänger (T3_osch_flaschenoeffner)

## Zweck
Open-Source-Hardware-Flaschenöffner als robuster Schlüsselanhänger. Der Körper ist eine
70 mm x 32 mm x 6 mm Platte mit gerundeten Ecken (R5), einer offenen Flaschenöffner-
Aussparung an der +X-Seite und einem Schlüsselringloch (Durchmesser 6 mm) bei x = -25 mm.

## Druckparameter (FDM, 0.4 mm Düse)
- Material: PETG (alternativ PLA)
- Düse: 0.4 mm
- Schichthöhe: 0.2 mm
- Füllung: 30–40 %
- Wände: 3 Perimeter
- Ober-/Unterschichten: 4
- Orientierung: flach auf der XY-Ebene, Z nach oben, Schlüsselringloch vertikal
- Stützen: nicht erforderlich
- Haftung: optional Brim, je nach Druckbett

## Build-Anleitung
Tool: SolidCraft 0.68.0 headless Python client.

Kommando im Projektverzeichnis:

```bash
.venv/bin/python part.py
```

Das Skript erzeugt `out.stl` im aktuellen Arbeitsverzeichnis. Die Geometrie ist
parametrisch am Dateianfang definiert.

## Lizenz
SPDX-License-Identifier: CERN-OHL-S-2.0

Dieses Design steht unter der CERN Open Hardware Licence Version 2 – Strongly Reciprocal
(CERN-OHL-S-2.0). Der vollständige Lizenztext ist unter
https://ohwr.org/cern_ohl_s_v2.txt verfügbar.

## Autor
Open-Source-Hardware-Projekt T3_osch_flaschenoeffner
