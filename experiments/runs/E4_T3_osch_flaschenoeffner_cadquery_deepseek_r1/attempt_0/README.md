# Flaschenöffner-Schlüsselanhänger (Open Source Hardware)

## Zweck

Parametrisches Open-Source-Hardware-Design eines druckbaren Flaschenöffner-Schlüsselanhängers.
Der Körper ist eine 70 mm × 32 mm × 6 mm große Platte mit gerundeten vertikalen Außenecken
(Radius 5 mm), einer offenen rechteckigen Flaschenöffner-Aussparung an der +X-Seite und einem
durchgängigen Schlüsselringloch (Ø 6 mm) bei x = −25 mm, y = 0 mm.

## Technische Daten

- Außenmaße (Bounding-Box): 70 mm × 32 mm × 6 mm
- Eckradius der vier vertikalen Außenkanten: 5 mm
- Flaschenöffner-Aussparung: x = 19 … 35 mm, y = −8 … +8 mm, durchgängig über die volle Z-Dicke, offen zur +X-Seite
- Schlüsselringloch: Ø 6 mm, Zentrum (−25 mm, 0 mm), Durchgang entlang Z
- Einheiten: Millimeter, Z nach oben, Unterseite bei z = 0
- Ergebnis: ein zusammenhängender, geschlossener Volumenkörper

## Druckparameter (FDM, 0,4-mm-Düse)

- Material: PETG (alternativ PLA)
- Düsendurchmesser: 0,4 mm
- Schichthöhe: 0,2 mm
- Füllung (Infill): 30 %
- Wandlinien/Perimeter: 3
- Orientierung: flach auf der Unterseite z = 0 liegend, Z nach oben
- Stützen: nicht erforderlich (keine Überhänge > 45°)
- Betttemperatur: ca. 80 °C (PETG) bzw. 60 °C (PLA)
- Drucktemperatur: ca. 230–240 °C (PETG) bzw. 200–210 °C (PLA)

## Build-Anleitung

Tool: CadQuery 2.8.0 (headless Python).

Abhängigkeit installieren (falls nötig):

```bash
pip install cadquery==2.8.0
```

Modell erzeugen und als `out.stl` im aktuellen Verzeichnis exportieren:

```bash
.venv/bin/python part.py
```

Alternativ mit einer Python-Umgebung, in der CadQuery installiert ist:

```bash
python part.py
```

Das Skript prüft vor dem Export Gültigkeit, Bounding-Box (70 × 32 × 6 mm) und dass genau ein
zusammenhängender Volumenkörper vorliegt. Ausgabe: `out.stl`.

## Lizenz

CERN Open Hardware Licence Version 2 – Strongly Reciprocal (`CERN-OHL-S-2.0`).
Siehe Datei `LICENSE`.

## Autor

T3_osch_flaschenoeffner – Open-Source-Hardware-Projekt
