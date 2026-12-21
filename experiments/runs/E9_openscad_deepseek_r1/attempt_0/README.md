# DeskMate – Schreibtisch-Handyhalter mit Stiftablage und Kabelkanal

**Version:** 1.0
**Autor:** CAD Engineer (R2) – Open-Source-Hardware-Experiment
**Lizenz:** CERN-OHL-S-2.0 (siehe `LICENSE`)
**Tool:** OpenSCAD 2021.01, parametrisch, headless

## 1. Zweck

DeskMate ist ein einteiliger, stützenfrei druckbarer Schreibtisch-Organizer. Er hält ein
Smartphone (oder kleines Tablet) schräg im Blickwinkel, bietet davor eine flache Ablage für
Stifte, Kopfhörer, Schlüssel oder Kabel und führt das Ladekabel geordnet vom Handy weg.
Das Bauteil besteht aus einem einzigen geschlossenen Körper, ist vollparametrisch und passt
in jeden 220 × 220 × 250 mm Bauraum.

## 2. Funktion und Aufbau

| Bereich | Geometrie | Funktion |
|---|---|---|
| Basisplatte | 150 × 90 × 9 mm, Eckenradius 12 mm | Standfläche, verwindungssteif |
| Vorderblock | Y = 0 … 38 mm, Höhe 11 mm über Basis | vordere Wand + seitliche Wände der Ablage |
| Ablagemulde | 144 × 23 × 11 mm, 3 mm Wandstärke, Eckenradius 9 mm | Stifte, Kabel, Kleinteile |
| Handy-Lippe | 12 mm dick, 11 mm hoch (Rückwand der Mulde) | verhindert Herausrutschen des Handys |
| Schräge (Ramp) | 20° aus der Senkrechten, Fuß bei Y = 50 mm, oben Y ≈ 77,7 mm | Lehne; Handy liegt mit ca. 20° Neigung an |
| Hohlraum der Lehne | 3,5 mm Wandstärke, oben offen | Materialersparnis, kein Support nötig |
| Kabelkanal | 22 mm breit, 3 mm tief in der Basis, durchbricht die Lippe | Ladekabel vom Handy nach vorn |

**Handy-Passung:** Der Spalt zwischen Lippe (Y = 38 mm) und Ramp-Fuß (Y = 50 mm) ist 12 mm
breit. Handys mit Hülle bis ca. 12 mm Dicke stehen direkt am Boden; dickere Geräte lehnen
an der Lippe und der Schräge. Die Lippe dient als Anschlag, der Kabelkanal liegt mittig
unter der Handy-Unterkante.

**Stützenfreiheit:** Alle Flächen sind entweder lotrecht oder neigen sich nach innen
(Ramp 20° aus der Senkrechten, Hohlraum-Innenwand ebenfalls 20°). Es gibt keine Überhänge
über 45°, keine Brücken und keine losen Teile. Der Hohlraum der Lehne ist nach oben offen,
sodass kein Deckel gedruckt werden muss.

## 3. Druckparameter (FDM, 0,4 mm Düse)

| Parameter | Empfehlung |
|---|---|
| Material | PLA oder PETG (1,75 mm) |
| Schichthöhe | 0,20 mm (erste Schicht 0,25 mm) |
| Wandlinien | 3 (≈ 1,2 mm) |
| Infill | 15 – 20 %, Gyroid |
| Stützen | **kein** |
| Brim / Raft | optional 3 mm Brim, kein Raft |
| Drucktemperatur | PLA 205 °C / Bett 60 °C; PETG 240 °C / Bett 80 °C |
| Orientierung | wie konstruiert, Z nach oben, Basis auf Z = 0 |
| Bauraum | 150 × 90 × 85 mm |
| Geschätzte Masse | ca. 100 – 130 g |
| Geschätzte Druckzeit | ca. 8 – 12 h |

Die Kühlung sollte ab Schicht 3 auf 100 % laufen (PLA), damit die 20°-Schräge und die
3,5-mm-Hohlraumwand sauber werden.

## 4. Build-Anleitung

Voraussetzung: OpenSCAD 2021.01 (CLI). Alle Maße in `part.scad` stehen als benannte
Parameter am Dateianfang.

```bash
# im Projektverzeichnis:
openscad -o out.stl part.scad

# bzw. mit dem extrahierten AppImage des Harness:
tools/squashfs-root/AppRun -o out.stl part.scad
```

Ergebnis: `out.stl` im aktuellen Arbeitsverzeichnis (1 zusammenhängender, wasserdichter
Körper). Danach im Slicer laden, Parameter aus Abschnitt 3 setzen, slicen und drucken.

### Parametrisierung (Auswahl)

| Variable | Bedeutung | Standard |
|---|---|---|
| `W`, `D`, `H` | Außenmaße X / Y / Z | 150 / 90 / 85 mm |
| `base_h` | Basisdicke | 9 mm |
| `corner_r` | Eckenradius außen | 12 mm |
| `tray_depth`, `tray_h`, `tray_wall`, `lip_t` | Mulde und Lippe | 38 / 11 / 3 / 12 mm |
| `stand_front_y` | Y-Position des Ramp-Fußes | 50 mm |
| `stand_tilt` | Neigung der Lehne aus der Senkrechten | 20° |
| `shell_t` | Wandstärke der Hohllehne | 3,5 mm |
| `cable_w`, `cable_depth` | Breite / Tiefe des Kabelkanals | 22 / 3 mm |

## 5. Lizenz

Dieses Design ist Open Source Hardware, lizenziert unter **CERN-OHL-S-2.0**
(SPDX-License-Identifier: `CERN-OHL-S-2.0`). Siehe `LICENSE`.
