# Flaschenöffner-Schlüsselanhänger (T3_osch_flaschenoeffner)

## Zweck
Open-Source-Hardware-Flaschenöffner als Schlüsselanhänger, hergestellt als
einteiliges 3D-gedrucktes Bauteil. Der Körper ist eine 70 mm x 32 mm x 6 mm
Platte mit gerundeten Außenecken (R5), einem offenen Flaschenöffner-Ausschnitt
auf der +X-Seite und einem 6-mm-Schlüsselringloch bei (-25, 0).

## Druckparameter (FDM, 0,4-mm-Düse)
- Material: PETG (alternativ PLA)
- Schichthöhe: 0,2 mm
- Düse: 0,4 mm
- Füllung: 40 %
- Wandlinien: 4
- Orientierung: flach auf dem Druckbett, große Fläche mit z = 0 unten, keine Stützen
- Druckbett: sauber und gut haftend; bei PETG ggf. Brim verwenden

## Build-Anleitung
Tool: xyzcadrs 0.4.1 + fuzzyometry 0.0.11 (Python-Umgebung `.venv`)

Kommando im Projektverzeichnis:

```bash
.venv/bin/python part.py
```

Ergebnis: `out.stl` wird im aktuellen Arbeitsverzeichnis erzeugt.

## Lizenz
CERN-OHL-S-2.0 (SPDX-License-Identifier: CERN-OHL-S-2.0).
Siehe Datei `LICENSE` für den Lizenzhinweis und Verweis auf den vollständigen Text.

## Autor
T3_osch_flaschenoeffner contributors / Open Source Hardware Community
