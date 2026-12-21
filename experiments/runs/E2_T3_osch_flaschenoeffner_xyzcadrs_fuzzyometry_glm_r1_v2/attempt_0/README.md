# Open-Source Flaschenöffner-Schlüsselanhänger

## Zweck
Ein kompakter 3D-gedruckter Flaschenöffner mit integriertem Schlüsselring-Loch.
Der Flaschenöffner-Ausschnitt ist an der +X-Seite offen und ermöglicht das Abheben
von Kronkorken. Das Schlüsselringloch (Durchmesser 6 mm) dient zur Befestigung
am Schlüsselbund.

## Abmessungen
- Körper: 70 mm (X) × 32 mm (Y) × 6 mm (Z)
- Eckradius: 5 mm (alle vier vertikalen Ecken)
- Flaschenöffner-Ausschnitt: x ∈ [19, 35], y ∈ [-8, 8], durch die volle Dicke
- Schlüsselringloch: Ø 6 mm, Zentrum bei (x=-25, y=0)

## Druckparameter (FDM, 0.4 mm Düse)
- **Material:** PETG (alternativ PLA für Prototypen)
- **Düse:** 0.4 mm
- **Schichthöhe:** 0.2 mm
- **Füllung (Infill):** 40 %, Gyroid oder Grid
- **Wandungen (Perimeter):** 3
- **Orientierung:** Flach auf dem Druckbett (Z=0 unten), keine Stützen erforderlich
- **Unterstützungen:** keine
- **Haftung:** Brim empfohlen bei kleinen Druckbetten

## Build-Anleitung
### Voraussetzungen
- Python 3.10+ mit venv
- Pakete: `xyzcadrs` (0.4.1), `fuzzyometry` (0.0.11), `numba`

### Schritte
1. Repository klonen oder Dateien in ein Projektverzeichnis kopieren.
2. Virtuelle Umgebung aktivieren:
   ```bash
   source .venv/bin/activate
   ```
3. STL erzeugen:
   ```bash
   .venv/bin/python part.py
   ```
   Die Datei `out.stl` wird im aktuellen Verzeichnis erzeugt.
4. STL in den Slicer laden (z. B. PrusaSlicer, Cura) und mit obigen Parametern slicen.

## Lizenz
CERN Open Hardware Licence Version 2 - Strongly Reciprocal (CERN-OHL-S-2.0).
Siehe Datei `LICENSE`.

## Autor
Open Source Hardware Community
