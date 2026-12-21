# Desk Cable & Pen Dock

## Zweck
Ein kompakter Schreibtisch-Organizer, der drei Funktionen in einem einzigen FDM-druckbaren Bauteil vereint:

- **Stiftehalter / Kabelbecher** für Stifte, Marker oder aufgerollte Kabel.
- **Kabelkamm** mit drei offenen vertikalen Schlitzen zur geordneten Führung von Lade- und Datenkabeln.
- **Kleine Ablage** für Büroklammern, USB-Sticks oder Haftnotizen.

Das Bauteil ist als ein zusammenhängender Körper ausgelegt und kann ohne Stützen gedruckt werden.

## Funktion und Konstruktion
- Grundplatte: 150 × 80 × 6 mm, Ecken mit Radius 6 mm.
- Becher: Außendurchmesser 48 mm, Innendurchmesser 42 mm, Wandstärke 3 mm, Gesamthöhe 80 mm.
- Kabelkamm: 35 × 20 mm, 35 mm hoch über der Grundplatte, drei 4 mm breite vertikale Schlitze.
- Ablage: 30 × 30 mm, 15 mm hoch, 3 mm Wandstärke, 5 mm Boden über der Grundplatte.
- Alle Wände sind mindestens 3 mm stark; die Grundplatte ist 6 mm stark.
- Alle Flächen sind vertikal oder flach ausgeführt, sodass keine Überhänge > 45° entstehen.

## Druckparameter (Empfehlung)
- Verfahren: FDM
- Düse: 0.4 mm
- Schichthöhe: 0.2 mm
- Material: PLA oder PETG
- Wandlinien: 3
- Infill: 20 %
- Stützen: nicht erforderlich
- Druckbett: 60 °C (PLA) / 80 °C (PETG)
- Düsentemperatur: 210 °C (PLA) / 240 °C (PETG)
- Orientierung: wie modelliert, Grundplatte flach auf dem Druckbett (z = 0)
- Bauraum: 150 × 80 × 80 mm, passt in 220 × 220 × 250 mm

## Build-Anleitung
Voraussetzung: Python-Umgebung mit CadQuery 2.8.0 (Projekt-venv).

```bash
.venv/bin/python part.py
```

Das Skript erzeugt `out.stl` im aktuellen Arbeitsverzeichnis.

## Autor
CAD Engineer – Open Source Hardware Experiment
