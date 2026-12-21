# E12 Sprachmodelle auf komplexen Werkstücken (alle 7 Tools)

**[EIGENE ERKENNTNIS]** Brücke zwischen E1 (einfache LLM-Aufgaben) und E11 (von mir implementierte komplexe Referenzen): Beide Modelle lösten die komplexen Werkstücke in **allen sieben** Tools je einmal (Single-Shot, T=0,2, max_tokens 32768, Rollen-Prompt `cad_engineer` + verifiziertes Cheatsheet, kein Repair). Validierung identisch zu E11: Exit 0 + STL, wasserdicht, 1 Körper, Bbox ±1,5 mm, Volumen ±5 % (±6 % Organik), 14 Solid/Void-Probes.

## D1 Lagerbock (Mechanik / Präzision)

Aufgabe: Grundplatte 80×40×8, Lagerblock 30×36×32 mit Querbohrung Ø20, zwei Rippen, zwei Montagebohrungen Ø7. n = 14 Zellen (7 Tools × 2 Modelle).

| Tool | GLM-5.3-Flash | DeepSeek-V4.1-Flash |
|---|---|---|
| OpenSCAD | **ok** (1.00 Probes, Vol 0.0%) | ✗ spec_volume (0.71 Probes, Vol 23.1%) |
| CadQuery | **ok** (1.00 Probes, Vol 0.8%) | **ok** (1.00 Probes, Vol 0.0%) |
| build123d | **ok** (1.00 Probes, Vol 0.0%) | **ok** (1.00 Probes, Vol 0.0%) |
| FreeCAD | **ok** (1.00 Probes, Vol 0.0%) | **ok** (1.00 Probes, Vol 0.0%) |
| SolidCraft | **ok** (1.00 Probes, Vol 0.0%) | **ok** (1.00 Probes, Vol 0.0%) |
| xyzcadrs | **ok** (1.00 Probes, Vol 0.1%) | **ok** (1.00 Probes, Vol 0.0%) |
| xyzcadrs+fuzzy | **ok** (1.00 Probes, Vol 0.9%) | **ok** (1.00 Probes, Vol 0.0%) |

| Modell | n | spec_ok | Fehlerklassen | Median Tokens | Median Latenz s |
|---|---|---|---|---|---|
| GLM-5.3-Flash | 7 | 7/7 | ok=7 | 2170 | 2.4 |
| DeepSeek-V4.1-Flash | 7 | 6/7 | ok=6, spec_volume=1 | 6483 | 17.3 |

| Tool | n | spec_ok (beide Modelle) | Fehlerklassen (GLM, DeepSeek) |
|---|---|---|---|
| OpenSCAD | 2 | 1/2 | spec_volume, ok |
| CadQuery | 2 | 2/2 | ok, ok |
| build123d | 2 | 2/2 | ok, ok |
| FreeCAD | 2 | 2/2 | ok, ok |
| SolidCraft | 2 | 2/2 | ok, ok |
| xyzcadrs | 2 | 2/2 | ok, ok |
| xyzcadrs+fuzzy | 2 | 2/2 | ok, ok |

## D3 Organischer Griff (Organik / Freiform)

Aufgabe: Basisscheibe Ø40×6, Stiel aus 5 Kugeln r7, Bogen aus 13 Kugeln r5,5 auf R12 (SDF-/Kugel-Blends). n = 14 Zellen (7 Tools × 2 Modelle).

| Tool | GLM-5.3-Flash | DeepSeek-V4.1-Flash |
|---|---|---|
| OpenSCAD | ✗ syntax (keine Metriken) | **ok** (1.00 Probes, Vol 0.2%) |
| CadQuery | **ok** (1.00 Probes, Vol 0.1%) | ✗ mesh (0.93 Probes, Vol 11.9%) |
| build123d | **ok** (1.00 Probes, Vol 0.1%) | **ok** (1.00 Probes, Vol 0.1%) |
| FreeCAD | **ok** (1.00 Probes, Vol 0.0%) | **ok** (1.00 Probes, Vol 0.0%) |
| SolidCraft | **ok** (1.00 Probes, Vol 0.1%) | **ok** (1.00 Probes, Vol 0.1%) |
| xyzcadrs | **ok** (1.00 Probes, Vol 0.1%) | **ok** (1.00 Probes, Vol 0.0%) |
| xyzcadrs+fuzzy | ✗ runtime (keine Metriken) | **ok** (1.00 Probes, Vol 0.0%) |

| Modell | n | spec_ok | Fehlerklassen | Median Tokens | Median Latenz s |
|---|---|---|---|---|---|
| GLM-5.3-Flash | 7 | 5/7 | ok=5, syntax=1, runtime=1 | 1838 | 1.6 |
| DeepSeek-V4.1-Flash | 7 | 6/7 | ok=6, mesh=1 | 4491 | 7.8 |

| Tool | n | spec_ok (beide Modelle) | Fehlerklassen (GLM, DeepSeek) |
|---|---|---|---|
| OpenSCAD | 2 | 1/2 | ok, syntax |
| CadQuery | 2 | 1/2 | mesh, ok |
| build123d | 2 | 2/2 | ok, ok |
| FreeCAD | 2 | 2/2 | ok, ok |
| SolidCraft | 2 | 2/2 | ok, ok |
| xyzcadrs | 2 | 2/2 | ok, ok |
| xyzcadrs+fuzzy | 2 | 1/2 | ok, runtime |

## Gesamt über alle Werkstücke

| Modell | n | spec_ok | Fehlerklassen | Median Tokens | Median Latenz s |
|---|---|---|---|---|---|
| GLM-5.3-Flash | 14 | 12/14 | ok=12, syntax=1, runtime=1 | 2024 | 2.2 |
| DeepSeek-V4.1-Flash | 14 | 12/14 | ok=12, spec_volume=1, mesh=1 | 5736 | 16.1 |

## Einordnung

**[EIGENE ERKENNTNIS]** In E11 bestehen alle 7 Tools alle drei Referenzwerkstücke (100 %). In E12 scheitern die LLMs je nach Werkstück und Tool an einem Teil der Zellen: Die Tool-Wahl ist nicht der einzige Engpass – fehlerfreie Code-Generierung komplexer Mehrfach-Features bzw. mehrteiliger Kugelketten ist es. Fehlerklassen und Probes unterscheiden Syntax-/API-Fehler von semantischen Geometriefehlern. Die Zellzahlen sind klein (n=7 je Modell und Werkstück, je Tool n=2) und erlauben keine Signifikanzaussagen.

